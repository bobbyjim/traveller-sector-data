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
import ssl
import time
from urllib.parse import quote
from urllib.request import urlopen

API_URL = "https://travellermap.com/data"
# TravellerMap accepts either a sector abbreviation or its full name in:
# https://travellermap.com/data/{identifier}/tab?milieu={milieu}

TIMEOUT = 30
DELAY_BETWEEN_REQUESTS = 1  # seconds

ROOT = Path(__file__).resolve().parent.parent

def build_filename(x: int, y: int, abbr: str, milieu: str) -> Path:
	"""Build the temporary, uncompressed output path for one sector."""
	return ROOT / Path("data_fetched") / milieu / f"X{x:+04}.Y{y:+04}.{abbr}.tmp"

def archive_file(filename: Path) -> Path:
	"""Compress a completed download and remove its temporary file."""
	gz_filename = filename.with_suffix(".tsv.gz")
	with open(filename, "rb") as f_in:
		# A fixed mtime makes repeated downloads of identical data reproducible.
		with gzip.GzipFile(mtime=0, filename=gz_filename, mode="wb", compresslevel=9) as f_out:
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
		name_compressed = name.replace(" ", "")
		short_name = name_compressed[:4] if len(name_compressed) > 3 else name_compressed
		# Some API records, especially generated sectors, have no abbreviation.
		abbr = sector.get("Abbreviation") or name
		milieu = sector.get("Milieu", "default")
		url = build_url(abbr, milieu)
		filename = build_filename(x, y, short_name, milieu)

		if args.limit is not None and i >= args.limit:
			break
		
		timestamp = datetime.now().strftime("%H:%M:%S")
		display_filename = filename.relative_to(ROOT).with_suffix(".tsv.gz")

		# Existing archives are reused unless the caller explicitly requests a
		# refresh. The temporary .tmp name is only created during a new download.
		if filename.with_suffix(".tsv.gz").exists():
			if args.refresh:
				print(f"{timestamp}  [{remaining}] O {display_filename} (overwrite)")
			else:
				print(f"{timestamp}  [{remaining}] S {display_filename} (skip / exists)")
				remaining -=1 if args.limit is None else 0
				continue

		print(f"{timestamp}  [{remaining}]   {display_filename}")
		remaining -= 1

		with urlopen(url, timeout=TIMEOUT, context=ssl_context) as response:
			data = response.read()
			filename.parent.mkdir(parents=True, exist_ok=True)
			with open(filename, "wb") as f:
				f.write(data)
			
		# Delay after successful requests to avoid overwhelming TravellerMap.
		archive_file(filename)
		time.sleep(DELAY_BETWEEN_REQUESTS)

if __name__ == "__main__":
    main()
