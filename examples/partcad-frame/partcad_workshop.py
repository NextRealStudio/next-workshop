"""PartCAD BOM -> Next Workshop plan -> supplier packs. Python 3.9+."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from collections import defaultdict


class InputError(ValueError):
    pass


def check(ok, message="Invalid or inconsistent input."):
    if not ok:
        raise InputError(message)


def number(n, low=0, high=10**10):
    check(type(n) is int and low <= n <= high, "Invalid integer count or limit exceeded.")
    return n


def label(s, limit=200):
    check(isinstance(s, str) and 0 < len(s) <= limit and s.isprintable() and s == s.strip(),
          "Missing or invalid label. Check vendor, SKU, project and item_in_sku.")
    return s


def code(s):
    check(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,62}", label(s)),
          "Expected a Workshop SKU. Supply a reviewed --map.")
    return s


def unique(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "Duplicate JSON key.")
    return result


def read(path):
    if str(path) == "-":
        stream = sys.stdin.buffer
        data = stream.read(4194305)
    else:
        path = Path(path)
        check(path.is_file() and not path.is_symlink(), "Use a regular JSON file.")
        with path.open("rb") as stream:
            data = stream.read(4194305)
    check(len(data) <= 4194304, "JSON exceeds 4 MiB.")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def identity(row):
    item = row.get("item_in_sku")
    return label(row["vendor"]), label(row["sku"]), None if item is None else label(item)


def parse(doc):
    label(doc["assembly"], 1024)
    check(isinstance(doc["items"], list) and doc["items"], "Empty BOM.")
    counts, packs, software = defaultdict(int), {}, 0
    for i, row in enumerate(doc["items"], 1):
        count = number(row["count"], 1, 100000)
        kind = row.get("kind", "part")
        if kind == "software":
            software += count
            continue
        check(kind in ("part", "assembly"), f"Unsupported hardware type in row {i}.")
        check(row.get("vendor") and row.get("sku"), f"Row {i} needs vendor and SKU in PartCAD.")
        key = identity(row)
        size = number(row["count_per_sku"], 1)
        check(packs.setdefault(key, size) == size, f"Conflicting pack sizes in row {i}.")
        counts[key] = number(counts[key] + count, 1, 100000)
    check(number(doc["total"]) == sum(counts.values()) and
          number(doc.get("totalSoftware", 0)) == software, "BOM totals do not match.")
    check(1 <= len(counts) <= 100, "Expected 1 to 100 distinct hardware lines.")
    return counts, packs, software


def template(packs):
    return [{"vendor": v, "sku": s, "item_in_sku": k, "workshop": None} for v, s, k in packs]


def resolve(boms, mapping):
    sizes, by_product = {}, defaultdict(set)
    for _, packs, _ in boms:
        for key, size in packs.items():
            check(sizes.setdefault(key, size) == size, "Pack size changed between variants.")
            by_product[key[:2]].add(key[2])
    check(all(None not in kinds or len(kinds) == 1 for kinds in by_product.values()),
          "Do not mix labelled and unlabelled contents of one pack.")
    if mapping is None:
        check(all(key[2] is None for key in sizes), "Mixed kits require --map.")
        links = {key: code(key[1]) for key in sizes}
    else:
        check(isinstance(mapping, list), "Expected an array of SKU mappings.")
        links = {}
        for row in mapping:
            key = identity(row)
            check(key not in links, "Duplicate mapping.")
            links[key] = code(row["workshop"])
        check(sizes.keys() <= links.keys(), "Incomplete mapping. Use --inspect on all variants.")
    check(len(set(links.values())) == len(links), "Use distinct Workshop codes for different supplier items.")
    return links


def request(bom, links, copies=1, project=None):
    result = {"copies": number(copies, 1, 100000),
              "lines": [{"sku": links[k], "units": n} for k, n in bom[0].items()]}
    if project is not None:
        result["project"] = label(project, 100)
    return result


def online(req, profile):
    args = ["next-workshop", "plan", json.dumps(req, separators=(",", ":"))]
    if profile == "demo":
        args.append("--demo")
    try:
        job = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    except FileNotFoundError:
        raise InputError("Install the trusted next-workshop CLI or use --request with plan_build.")
    if job.returncode:
        try:
            reason = json.loads(job.stderr)["code"]
        except (ValueError, KeyError, TypeError):
            reason = None
        if reason not in ("UNKNOWN_RESERVATION", "DENIED", "NOT_REGISTERED", "PROFILE_MISMATCH",
                          "AGENT_PAUSED", "RATE_LIMITED", "SERVICE_ERROR"):
            reason = "PLAN_FAILED"
        raise InputError(reason + ". Check the existing Workshop profile and connection.")
    reply = json.loads(job.stdout, object_pairs_hook=unique)
    check(reply["demo"] is (profile == "demo"), "Wrong Workshop profile.")
    return reply


def offline(req, state):
    """Plan a full read export, checking all derived shelf totals against the ledger."""
    project = req.get("project")
    items, seen, projects = {}, set(), set()
    for field in ("items", "orders", "installed", "reservations"):
        check(isinstance(state[field], list), "Use a full, unfiltered Workshop export.")
    for row in state["items"]:
        sku = code(row["sku"])
        check(sku not in items and row["kind"] in ("part", "tool"), "Duplicate or invalid stock.")
        items[sku] = row
    reserved, own, incoming, free, assigned, installed = (defaultdict(int) for _ in range(6))
    donors = defaultdict(list)

    def verify(group, name, line):
        sku = line["sku"]
        key = (group, name, sku)
        check(sku in items and key not in seen, "Unknown or duplicate ledger entry.")
        seen.add(key)
        return sku

    for r in state["reservations"]:
        name = label(r["project"], 100)
        check(name not in projects and isinstance(r["lines"], list) and r["lines"])
        projects.add(name)
        for line in r["lines"]:
            sku = verify("reserve", name, line)
            check(line.get("kind", items[sku]["kind"]) == items[sku]["kind"])
            n = number(line["required"], 1)
            reserved[sku] += n
            if name == project:
                own[sku] += n
    for row in state["orders"]:
        sku = verify("order", label(row["orderId"], 100), row)
        n = number(row["quantity"], 1)
        allocated = number(row["allocated"], 0, n)
        check(number(row.get("free", n-allocated)) == n-allocated)
        incoming[sku] += n
        free[sku] += n-allocated
        if allocated:
            if label(row["project"], 100) == project:
                assigned[sku] += allocated
        else:
            check("project" not in row)
    check(not project or own or assigned, "No reservation or assigned delivery for this project.")
    for row in state["installed"]:
        name = label(row["project"], 100)
        sku = verify("install", name, row)
        check(items[sku]["kind"] == "part")
        n = number(row["quantity"], 1)
        installed[sku] += n
        if name != project:
            donors[sku].append({"project": name, "quantity": n})
    for sku, item in items.items():
        expected = [reserved[sku], number(item["quantity"], 0, 10**8) - reserved[sku],
                    incoming[sku], free[sku], installed[sku]]
        fields = ["reserved", "available", "incoming", "incomingFree", "installed"]
        check([number(item[k]) for k in fields] == expected, "Inconsistent or filtered stock export.")
    lines = []
    for line in req["lines"]:
        sku = line["sku"]
        if sku not in items:
            lines.append({"sku": sku, "kind": "unknown"})
            continue
        item = items[sku]
        required = line["units"] * (req["copies"] if item["kind"] == "part" else 1)
        available = item["available"] + own[sku]
        missing = max(0, required-available)
        lines.append(dict(sku=sku, kind=item["kind"], required=required, available=available,
                          missing=missing, incomingFree=free[sku], incomingForProject=assigned[sku],
                          purchaseNeeded=max(0, missing-assigned[sku]-free[sku]),
                          recoveryCandidates=donors[sku] if missing else []))
    return dict(lines=lines, version=state["version"], demo=state["demo"], project=project)


def summarize(bom, links, req, reply):
    """Validate Workshop quantities before converting missing pieces into supplier packs."""
    if "structuredContent" in reply:
        check(not reply.get("isError"))
        reply = reply["structuredContent"]
    check(isinstance(reply["demo"], bool) and req.get("project") == reply.get("project"),
          "Wrong project or response format.")
    version = number(reply["version"])
    rows = {r["sku"]: r for r in reply["lines"]}
    check(len(rows) == len(reply["lines"]) and set(rows) == {r["sku"] for r in req["lines"]},
          "Response SKUs do not match request.")
    counts, packs, software = bom
    limits, lines, unknown, groups = [], [], [], {}
    for key, units in counts.items():
        vendor, product, part = key
        sku = links[key]
        row = rows[sku]
        if row["kind"] == "unknown":
            unknown.append(sku)
            continue
        check(row["kind"] in ("part", "tool"))
        tool = row["kind"] == "tool"
        needed = units if tool else units * req["copies"]
        available = number(row["available"])
        gap = max(0, needed - available)
        inbound = number(row["incomingForProject"])
        free = number(row["incomingFree"])
        check(req.get("project") or not inbound)
        buy = max(0, gap-inbound-free)
        check((number(row["required"]), number(row["missing"]), number(row["purchaseNeeded"])) ==
              (needed, gap, buy), "Plan does not match quantities or incoming supply.")
        if not tool:
            limits.append(available // units)
        elif gap:
            limits.append(0)
        recovery = [{"project": label(d["project"], 100), "quantity": number(d["quantity"], 1)}
                    for d in row["recoveryCandidates"]]
        check(not recovery or (not tool and gap and all(d["project"] != req.get("project") for d in recovery)))
        lines.append(dict(sku=sku, kind=row["kind"], required=needed, available=available,
                          missing=gap, incomingForProject=inbound, incomingFree=free,
                          purchaseNeeded=buy, recoveryCandidates=recovery))
        group = groups.setdefault((vendor, product), dict(vendor=vendor, sku=product, packs=0, contents=[]))
        size = packs[key]
        group["packs"] = max(group["packs"], (buy + size - 1) // size)
        group["contents"].append(dict(workshop=sku, item_in_sku=part, pieces=buy, perPack=size))
    shopping = []
    for group in groups.values():
        if group["packs"]:
            for item in group["contents"]:
                item["spare"] = group["packs"] * item["perPack"] - item["pieces"]
            shopping.append(group)
    ready = not any(line["missing"] for line in lines)
    status = "verify_skus" if unknown else ("ready" if ready else "source" if shopping else "await_delivery")
    if not unknown and "canBuild" in reply:
        check(reply["canBuild"] is ready and reply["maxCopies"] == (min(limits) if limits else None),
              "Workshop capacity differs from line totals.")
    return dict(status=status, demo=reply["demo"], version=version, copies=req["copies"],
                canBuild=None if unknown else ready, maxCopies=None if unknown or not limits else min(limits),
                unknown=unknown, softwareExcluded=software, lines=lines, shopping=None if unknown else shopping)


def run():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("bom", nargs="+", help="One PartCAD JSON file or two alternatives. Use - for stdin.")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inspect", action="store_true", help="Generate an editable SKU map locally.")
    mode.add_argument("--request", action="store_true", help="Print one plan_build request locally.")
    mode.add_argument("--result", help="Read one saved Workshop plan response locally.")
    mode.add_argument("--stock", help="Plan offline using a full Workshop read export.")
    mode.add_argument("--workshop", choices=("demo", "live"), help="Send plan only via installed next-workshop.")
    match = cli.add_mutually_exclusive_group()
    match.add_argument("--map", help="Reviewed vendor/part to Workshop map.")
    match.add_argument("--same-sku", action="store_true", help="Confirm identical unambiguous Workshop codes.")
    cli.add_argument("--copies", type=int, default=1)
    cli.add_argument("--project", help="Exact existing reservation or delivery project.")
    flags = [v.split("=")[0] for v in sys.argv[1:] if v.startswith("--")]
    check(len(set(flags)) == len(flags), "Do not repeat flags.")
    a = cli.parse_args()
    check(len(a.bom) <= 2 and (len(a.bom) == 1 or a.stock or a.workshop or a.inspect),
          "Supply one BOM for --request or --result, at most two for comparison.")
    check([*a.bom, a.stock, a.result, a.map].count("-") <= 1, "Use stdin once.")
    docs = [read(f) for f in a.bom]
    boms = [parse(doc) for doc in docs]
    if a.inspect:
        check(not (a.map or a.same_sku or a.project or a.copies != 1), "Inspect before mapping.")
        return template(dict.fromkeys(k for _, sizes, _ in boms for k in sizes))
    check(a.map or a.same_sku, "Review --inspect first, then use --map or --same-sku.")
    links = resolve(boms, read(a.map) if a.map else None)
    requests = [request(b, links, a.copies, a.project) for b in boms]
    if a.request:
        return requests[0]
    state = read(a.stock) if a.stock else None
    results = []
    for doc, bom, req in zip(docs, boms, requests):
        if a.workshop:
            reply = online(req, a.workshop)
        elif a.result:
            reply = read(a.result)
        else:
            reply = offline(req, state)
        results.append(dict(assembly=doc["assembly"], **summarize(bom, links, req, reply)))
    check(len({(r["demo"], r["version"]) for r in results}) == 1,
          "Workshop version changed. Repeat both plans against the same stock.")
    return dict(source="workshop" if a.workshop else "saved-plan" if a.result else "snapshot",
                inventoryChanged=False, orderAuthorized=False, alternatives=results)


def main(action):
    try:
        result = action()
        print(json.dumps(result, indent=2, allow_nan=False))
        if isinstance(result, dict) and any(r["unknown"] for r in result.get("alternatives", [])):
            return 3
        return 0
    except (ValueError, KeyError, TypeError, AttributeError, OSError, subprocess.SubprocessError,
            RecursionError, OverflowError) as err:
        message = str(err) if isinstance(err, InputError) else ""
        if not message:
            message = "Check file format, required fields and client availability."
        print(json.dumps({"status": "error", "error": message, "orderAuthorized": False}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(run))
