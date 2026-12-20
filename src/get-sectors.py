
#!/usr/bin/env python3
"""
Fetch the list of available TravellerMap sectors.

Outputs:
   data_raw/universe.json.gz
   reference/sectors.json
"""

import gzip
import json
import ssl
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

API_URL = "https://travellermap.com/api/universe"
TIMEOUT = 30

ROOT = Path(__file__).resolve().parent.parent


def write_atomic(path: Path, content: bytes) -> None:
   """Write a file atomically, creating its parent directory."""
   path.parent.mkdir(parents=True, exist_ok=True)

   temporary = path.with_suffix(path.suffix + ".tmp")
   temporary.write_bytes(content)
   temporary.replace(path)


def validate_response(universe: dict) -> list:
   """Validate the universe response and return its sectors."""

   if not isinstance(universe, dict):
      raise ValueError("Expected a JSON object")

   sectors = universe.get("Sectors")

   if not isinstance(sectors, list):
      raise ValueError("Expected a Sectors array")

   required_fields = {
      "X", "Y", "Milieu", "Names"
   }

   for sector in sectors:
      if not isinstance(sector, dict):
         raise ValueError("Unexpected sector record")

      missing = required_fields - sector.keys()

      if missing:
         raise ValueError(
            f"Sector missing required fields: {missing}"
         )

      if type(sector["X"]) is not int or type(sector["Y"]) is not int:
         raise ValueError(f"Invalid sector coordinates: {sector}")

      if not isinstance(sector["Milieu"], str):
         raise ValueError(f"Invalid milieu: {sector}")

      if "Abbreviation" in sector and not isinstance(sector["Abbreviation"], str):
         raise ValueError(f"Invalid abbreviation: {sector}")

      if not isinstance(sector["Names"], list):
         raise ValueError(f"Invalid sector names: {sector}")

      for name in sector["Names"]:
         if not isinstance(name, dict) or not isinstance(name.get("Text"), str):
            raise ValueError(f"Invalid sector name: {sector}")

   return sectors


def main() -> None:
   request = Request(
      API_URL,
      headers={"User-Agent": "TravellerDataPipeline/1.0"},
   )

   print(f"Fetching {API_URL}")

   try:
      import certifi
      ssl_context = ssl.create_default_context(cafile=certifi.where())
   except ImportError:
      ssl_context = ssl.create_default_context()

   with urlopen(request, timeout=TIMEOUT, context=ssl_context) as response:
      raw_data = response.read()

   # Validate the response before writing anything.
   universe = json.loads(raw_data)
   sectors = validate_response(universe)

   # Archive the original response.
   raw_path = ROOT / "data_raw" / "universe.json.gz"
   write_atomic(raw_path, gzip.compress(raw_data, mtime=0))

   # Save a readable sector reference file.
   reference_path = ROOT / "reference" / "sectors.json"
   formatted = json.dumps(
      sectors,
      indent=2,
      ensure_ascii=False,
   ) + "\n"

   write_atomic(reference_path, formatted.encode("utf-8"))

   # Summarize the inventory by milieu.
   milieu_counts = Counter(
      sector["Milieu"] for sector in sectors
   )

   print(f"Retrieved {len(sectors)} sectors")

   for milieu, count in sorted(milieu_counts.items()):
      print(f"   {milieu}: {count}")

   print(f"Archive:    {raw_path.relative_to(ROOT)}")
   print(f"Reference:  {reference_path.relative_to(ROOT)}")


if __name__ == "__main__":
   main()
