#!/usr/bin/env python3
"""
build-sector-inventory.py

Iterates over
   reference/sectors.json
and builds an inventory of sectors.

The inventory is a JSON file containing the compiled sector information.
One of the attributes is a little "randomArt"-style map that visually 
represents the content of the sector:

One point is awarded for each distinct feature represented in the map:
- UWP is present.
- UWP is complete.
- Name is present.
- Star data is present.
- Extended data is present (Ix, Ex, Cx, Nobility, RU).

We also actually record the number of each feature present in the sector.
This is rolled up to an average for all systems in each subsector, providing a quick visual summary of the completeness and richness of the sector data:

	<space> 0 points average (an empty or completely un-represented subsector)
	"."     1 point average
	"+"     2 points average
	"*"     3 points average
	"#"     4 points average
	"@"     5 points average

	An example sector map, where D, G, J, and L subsectors are the most complete:

	+ * # @
	* # @ .
	# @ . +
	@ . + *

"""

from pathlib import Path
import json
from sector_utils import build_archive_filename

ROOT = Path(__file__).resolve().parent.parent

def get_sectors() -> list[dict]:
	with open(ROOT / "reference" / "sectors.json") as f:
		return json.load(f)

def main() -> None:
	sectors = get_sectors()
	for i, sector in enumerate(sectors):
		name = sector.get('Names')[0].get("Text", "Unnamed")
		name_without_spaces = name.replace(" ", "")
		milieu = sector.get('Milieu', 'Unknown')
		X = sector.get('X', 'Unknown')
		Y = sector.get('Y', 'Unknown')
#		print(f"[{i + 1}/{len(sectors)}] : {milieu} : {name} ")

		## Filename uses a Path, where the milieu is a subdirectory
		filename = build_archive_filename(X, Y, name, sector.get('Abbreviation'), milieu)
		print(f"Input filename for analysis: {filename}")


if __name__ == "__main__":
    main()
