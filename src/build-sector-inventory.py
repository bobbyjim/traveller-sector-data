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

import gzip
from pathlib import Path
import json
from sector_utils import build_archive_filename, UNKNOWN_MILIEU_NAME
import statistics


ROOT = Path(__file__).resolve().parent.parent

def get_sectors() -> list[dict]:
	with open(ROOT / "reference" / "sectors.json") as f:
		return json.load(f)

def main() -> None:
	sectors = get_sectors()

	empty = 0
	header_only = 0
	populated_sectors = 0
	total_lines = 0
	histogram = {}
	populated_line_counts = [] 

	for sector in sectors:
		name = sector.get('Names')[0].get("Text", "Unnamed")
		milieu = sector.get('Milieu', UNKNOWN_MILIEU_NAME)
		X = sector.get('X', 'Unknown')
		Y = sector.get('Y', 'Unknown')

		## Filename uses a Path, where the milieu is a subdirectory
		filename = build_archive_filename(X, Y, name, sector.get('Abbreviation'), milieu)
		
		with gzip.open(filename, "rt") as f:
			line_count = sum(1 for line in f)

		system_count = max(line_count - 1, 0 ) # header doesn't count

		total_lines += system_count
		if system_count == 0:
			empty += 1
		elif system_count == 1:
			header_only += 1
		else:
			populated_sectors += 1
			populated_line_counts.append( (system_count, f"{X} {Y} {milieu}/{name}" ) )
		
		if system_count == 0:
			histogram_index = 0
		else:
			histogram_index = 1 + int(system_count / 100)

		histogram[histogram_index] = histogram.get(histogram_index, 0) + 1

	print(f"Total lines: {total_lines}")
	print(f"Empty sectors: {empty}")
	print(f"Header only sectors: {header_only}")
	print(f"Populated sectors: {populated_sectors}")

	median = statistics.median([x[0] for x in populated_line_counts]) if populated_line_counts else 0
	average_of_populated_sectors = statistics.mean([x[0] for x in populated_line_counts]) if populated_line_counts else 0

	print(f"Average lines per populated sector: {average_of_populated_sectors}")
	print(f"Median lines per sector: {median}")
	print("Histogram of line counts:")
	for index in range(max(histogram) + 1):
		count = histogram.get(index, 0)
		print(f"  up to {index*100} lines: {count} sectors")

	if populated_line_counts:
		max_system_count, max_systems = max(populated_line_counts, key=lambda x: x[0])
		min_system_count, min_systems = min(populated_line_counts, key=lambda x: x[0])
		print(f"Max systems: {max_systems} ({max_system_count} lines)")
		print(f"Min systems: {min_systems} ({min_system_count} lines)")


if __name__ == "__main__":
	main()
