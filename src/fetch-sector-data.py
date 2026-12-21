#!/usr/bin/env python3
"""
Fetch sector file data from TravellerMap.

Reads reference/sectors.json, builds a query for each sector, and writes
the resulting T5SS tab-separated data to:

    data_fetched/<milieu>/X<X>.Y<Y>.<name>.tsv.gz

X and Y are signed, zero-padded sector coordinates. The name is derived
from the first four characters of the sector name with spaces removed.
"""


import argparse
from datetime import datetime
import gzip
import json
from pathlib import Path
import random
from sector_utils import build_tsv_filename, build_archive_filename
import ssl
import time
from urllib.parse import quote
from urllib.request import urlopen

API_URL = "https://travellermap.com/data"
# TravellerMap accepts either a sector abbreviation or its full name in:
# https://travellermap.com/data/{identifier}/tab?milieu={milieu}

TIMEOUT = 30
DELAY_BETWEEN_REQUESTS = 1  # seconds
GREEN_CHECK_MARK = "\u2705"  # ✅ or "\033[32m✓\033[0m"

ROOT = Path(__file__).resolve().parent.parent

def archive_file(filename: Path, gz_filename: Path) -> Path:
	"""Compress a completed download and remove its temporary file."""
	with open(filename, "rb") as f_in:
		# A fixed mtime makes repeated downloads of identical data reproducible.
		with gzip.GzipFile(mtime=0, filename=gz_filename, mode="wb", compresslevel=6) as f_out:
			while chunk := f_in.read(65536):
				f_out.write(chunk)
	filename.unlink()  # remove the original TSV file after gzipping
	return gz_filename

def build_url(abbr_or_name: str, milieu: str) -> str:
	"""Build a TravellerMap tab-data URL for a sector."""
	return f"{API_URL}/{quote(abbr_or_name)}/tab?milieu={milieu}"

def read_args():
	"""Parse command-line options controlling refresh and run size."""
	parser = argparse.ArgumentParser(description="Fetch sector data from TravellerMap.")
	parser.add_argument(
	    "--refresh",
	    action="store_true",
	    help="Re-fetch sectors even when a local TSV file already exists."
	)
	parser.add_argument(
		"--limit",
	    type=int,
	    default=None,
	    help="The maximum number of sectors to fetch."
	)
	args = parser.parse_args()
	if args.refresh:
		print("*******************************************")
		print("**    Refreshing existing sector files.  **")
		print("*******************************************")

	return args

def get_ssl_context() -> ssl.SSLContext:
	"""Use certifi's CA bundle when available for reliable HTTPS validation."""
	try:
		import certifi
		return ssl.create_default_context(cafile=certifi.where())
	except ImportError:
		return ssl.create_default_context()

def main() -> None:
	args = read_args()
	ssl_context = get_ssl_context()

	with open(ROOT / "reference" / "sectors.json") as f:
		sectors = json.load(f)

	# Randomizing spreads partial runs across the inventory and avoids repeatedly
	# stopping on the same sectors when a fetch uses --limit.
	random.shuffle(sectors)
	remaining = args.limit if args.limit is not None else len(sectors)
	for i, sector in enumerate(sectors):
		x = sector["X"]
		y = sector["Y"]
		name = sector["Names"][0]["Text"]
		abbr = sector.get("Abbreviation")
		milieu = sector.get("Milieu", "default")
		archive_filename = ROOT / build_archive_filename(x, y, name, abbr, milieu)
		filename = ROOT / build_tsv_filename(x, y, name, abbr, milieu)

		if args.limit is not None and i >= args.limit:
			break
		
		display_filename = archive_filename.relative_to( ROOT / "data_fetched")
		display_abbr = abbr if abbr else "----"

		# Existing archives are reused unless the caller explicitly requests a
		# refresh. The temporary .tmp name is only created during a new download.
		if archive_filename.exists():
			if args.refresh:
				print(f"[{remaining}]  O  {milieu} ({display_abbr}) {display_filename} ")
			else:
				print(f"[{remaining}]  {GREEN_CHECK_MARK}  {milieu} ({display_abbr}) {display_filename} ")
				remaining -=1 if args.limit is None else 0
				continue

		delay = 0.1 + remaining / len(sectors)
		time.sleep(delay)

		print(f"[{remaining}]      {milieu} ({display_abbr}) {display_filename} --> {delay:.2f}s")
		remaining -= 1

		identifier = abbr or name
		url = build_url(identifier, milieu)

		with urlopen(url, timeout=TIMEOUT, context=ssl_context) as response:
			data = response.read()
			filename.parent.mkdir(parents=True, exist_ok=True)
			with open(filename, "wb") as f:
				f.write(data)
			
		# Delay after successful requests to avoid overwhelming TravellerMap.
		archive_file(filename, archive_filename)

if __name__ == "__main__":
    main()
