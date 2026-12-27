"""Offline regression tests. No Workshop identity, CLI or connection required."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import frame
import partcad_workshop as w

ROOT = Path(__file__).resolve().parent


class TestAdapter(unittest.TestCase):
    def setUp(self):
        self.raw = w.read(ROOT / "mount.json")
        self.bom = w.parse(self.raw)
        self.mapping = w.read(ROOT / "mount-map.json")
        self.links = w.resolve([self.bom], self.mapping)
        self.stock = w.read(ROOT / "mount-stock.json")
        self.req = w.request(self.bom, self.links, 2)

    def plan(self, req=None):
        req = req or self.req
        return w.summarize(self.bom, self.links, req, w.offline(req, self.stock))

    def test_frame(self):
        with patch.object(sys, "argv", ["frame.py"]):
            result = frame.demo()["byReservedScrews"]
        for n in ("0", "1"):
            self.assertEqual(result[n]["buy"], [dict(sku="BRACKET-KIT", packs=1, pieces=1, spare=0)])
        self.assertEqual(result["0"]["build"][0]["packs"], 1)
        self.assertEqual(result["1"]["build"][0]["spare"], 4)

    def test_shared_kit(self):
        before = copy.deepcopy(self.stock)
        result = self.plan()
        self.assertEqual([g["packs"] for g in result["shopping"]], [1])
        self.assertEqual(result["lines"][2]["recoveryCandidates"][0]["quantity"], 2)
        self.assertEqual(self.stock, before)

    def test_larger_batch(self):
        result = self.plan(w.request(self.bom, self.links, 3))
        self.assertEqual([(g["vendor"], g["packs"]) for g in result["shopping"]],
                         [("Maker", 2), ("Other", 1)])
        self.assertEqual(result["shopping"][0]["contents"][1]["spare"], 2)

    def test_reserved_for_this_job(self):
        result = self.plan(dict(self.req, project="Other"))
        self.assertEqual([r["purchaseNeeded"] for r in result["lines"]], [3, 0, 5])
        with self.assertRaises(w.InputError):
            self.plan(dict(self.req, project="Missing"))

    def test_tools(self):
        self.stock["items"][1]["kind"] = "tool"
        self.assertEqual(self.plan()["lines"][1]["required"], 1)

    def test_unknown(self):
        self.stock["items"].pop(1)
        result = self.plan()
        self.assertEqual(result["unknown"], ["PIN"])
        self.assertIsNone(result["shopping"])
        self.assertIsNone(result["canBuild"])

    def test_do_not_guess(self):
        for mapping in (None, self.mapping[1:], self.mapping + self.mapping):
            with self.assertRaises(w.InputError):
                w.resolve([self.bom], mapping)
        self.mapping[0]["workshop"] = "PIN"
        with self.assertRaises(w.InputError):
            w.resolve([self.bom], self.mapping)

    def test_different_vendors(self):
        for r in self.raw["items"]:
            r.update(item_in_sku=None, count_per_sku=1)
        with self.assertRaises(w.InputError):
            w.resolve([w.parse(self.raw)], None)

    def test_invalid_export(self):
        for value in (False, 1.5, 0, -4):
            self.raw["items"][0]["count_per_sku"] = value
            with self.assertRaises(w.InputError):
                w.parse(self.raw)

    def test_duplicates(self):
        self.raw["items"].append(self.raw["items"][0].copy())
        self.raw["total"] += 4
        self.assertEqual(w.request(w.parse(self.raw), self.links)["lines"][0]["units"], 8)
        self.raw["items"][-1]["count_per_sku"] = 2
        with self.assertRaises(w.InputError):
            w.parse(self.raw)

    def test_software(self):
        self.raw["items"].append(dict(kind="software", count=1))
        self.raw["totalSoftware"] = 1
        self.assertEqual(w.parse(self.raw)[2], 1)
        self.raw["total"] += 1
        with self.assertRaises(w.InputError):
            w.parse(self.raw)

    def test_filtered_stock(self):
        self.stock["orders"].clear()
        with self.assertRaises(w.InputError):
            self.plan()

    def test_bad_reply(self):
        reply = w.offline(self.req, self.stock)
        reply["lines"][0]["purchaseNeeded"] = 0
        with self.assertRaises(w.InputError):
            w.summarize(self.bom, self.links, self.req, reply)

    def test_version_change(self):
        args = ["adapter", str(ROOT / "mount.json"), str(ROOT / "mount.json"),
                "--map", str(ROOT / "mount-map.json"), "--workshop", "demo", "--copies", "2"]
        r = w.offline(self.req, self.stock)
        with patch.object(sys, "argv", args), patch.object(w, "online", side_effect=[r, dict(r, version=2)]):
            with self.assertRaisesRegex(w.InputError, "version changed"):
                w.run()


if __name__ == "__main__":
    unittest.main()
