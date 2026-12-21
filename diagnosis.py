
import json
from pathlib import Path
import sys
sys.path.insert(0, "src")
from sector_utils import build_archive_filename

with open("reference/sectors.json") as f:
    sectors = json.load(f)

expected = set()
for s in sectors:
    name = s["Names"][0]["Text"]
    expected.add(str(build_archive_filename(
        s["X"], s["Y"], name,
        s.get("Abbreviation"),
        s.get("Milieu", "default")
    )))

actual = {str(p) for p in Path("data_fetched").rglob("*.tsv.gz")}

print("Expected:", len(expected))
print("Actual:", len(actual))
print("Missing:", len(expected - actual))
print("Unexpected:", len(actual - expected))

print("\nMissing archives:")
for p in sorted(expected - actual):
    print(p)

print("\nUnexpected archives:")
for p in sorted(actual - expected):
    print(p)
