"""Before a reviewed video posts: are its deals still at the prices it shows?
Usage: python3 tools/viral/check_prices.py deals.json SHOWN.json     (SHOWN.json: [{"name", "now", "was", "store"}, ...])
Exit code 1 if a price changed or a deal has left the list; open those product pages before posting.
"""
import json, pathlib, sys

data, shown = (json.loads(pathlib.Path(p).read_text()) for p in sys.argv[1:3])
listed = {(d["name"], d["store"]): d for v in data["lists"].values() for d in v}
bad = 0
for d in shown:
    n = listed.get((d["name"], d["store"]))
    ok = bool(n) and n["now"] == d["now"] and n["was"] == d["was"]
    bad += not ok
    print("OK     " if ok else "MISSING" if not n else "CHANGED", d["name"], d["now"], "" if ok or not n else f'-> {n["now"]} (was {n["was"]})')
print("list date", data["date"])
sys.exit(bad > 0)
