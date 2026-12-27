"""Reproduce the original four frame decisions with fictional, offline stock."""
from pathlib import Path
import sys
import partcad_workshop as adapter

ROOT = Path(__file__).resolve().parent
SCREW = "SCREW-M3X12-5"


def demo():
    paths = sys.argv[1:] or [ROOT / "buy.json", ROOT / "build.json"]
    adapter.check(len(paths) == 2, "Usage: python3 frame.py [buy.json build.json]")
    boms = [adapter.parse(adapter.read(path)) for path in paths]
    baseline = [adapter.parse(adapter.read(ROOT / file)) for file in ("buy.json", "build.json")]
    adapter.check(boms == baseline, "Use partcad_workshop.py for custom BOMs.")
    links = adapter.resolve(boms, None)
    stock = adapter.read(ROOT / "shelf.json")
    shelf = {r["sku"]: r["quantity"] for r in stock["items"]}
    scenarios = {}
    for n in (0, 1):
        if n:
            stock["reservations"] = [{"project": "Other", "lines": [{"sku": SCREW, "required": n}]}]
            screw = next(i for i in stock["items"] if i["sku"] == SCREW)
            screw.update(reserved=n, available=screw["quantity"] - n)
        scenarios[str(n)] = {}
        for mode, bom in zip(("buy", "build"), boms):
            req = adapter.request(bom, links)
            plan = adapter.summarize(bom, links, req, adapter.offline(req, stock))
            scenarios[str(n)][mode] = [
                dict(sku=g["sku"], pieces=g["contents"][0]["pieces"], packs=g["packs"],
                     spare=g["contents"][0]["spare"]) for g in plan["shopping"]]
    return dict(demo=True, shelfInPieces=shelf, byReservedScrews=scenarios)


if __name__ == "__main__":
    sys.exit(adapter.main(demo))
