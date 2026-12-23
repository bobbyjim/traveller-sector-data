#!/usr/bin/env python3
#
#  This script removes all the sector files previously fetched from TravellerMap.
#
#  Usage:
#      python clean-reset-unfetch.py
#
#  This will delete all files in the data_fetched directory, effectively resetting the local cache of sector data.
#

import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FETCHED_DIR = ROOT / "data_fetched"

if DATA_FETCHED_DIR.exists():
	shutil.rmtree(DATA_FETCHED_DIR)
print(f"Removed all files in {DATA_FETCHED_DIR}")

time.sleep(2)

DATA_FETCHED_DIR.mkdir(parents=True, exist_ok=True)
print(f"Re-created empty directory {DATA_FETCHED_DIR}")
