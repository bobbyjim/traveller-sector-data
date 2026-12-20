#!/usr/bin/env python3
"""
Fetch the list of available TravellerMap milieux.

Outputs:
   reference/milieux.json
"""

import gzip
import json
import ssl
from pathlib import Path
from urllib.request import Request, urlopen

API_URL = "https://travellermap.com/api/milieux"
TIMEOUT = 30

ROOT = Path(__file__).resolve().parent.parent

def write_atomic(path: Path, content: bytes) -> None:
   """Write a file atomically, creating its parent directory."""
   path.parent.mkdir(parents=True, exist_ok=True)

   temporary = path.with_suffix(path.suffix + ".tmp")
   temporary.write_bytes(content)
   temporary.replace(path)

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
   milieux = json.loads(raw_data)

   if not isinstance(milieux, list):
      raise ValueError("Expected a JSON array of milieux")

   for milieu in milieux:
      if not isinstance(milieu, dict):
         raise ValueError("Unexpected milieu record")

      if "Code" not in milieu or "IsDefault" not in milieu:
         raise ValueError(f"Invalid milieu record: {milieu}")

   # Archive the original response.
   raw_path = ROOT / "data_raw" / "milieux.json.gz"
   write_atomic(raw_path, gzip.compress(raw_data, mtime=0))

   # Save a readable JSON reference file.
   reference_path = ROOT / "reference" / "milieux.json"
   formatted = json.dumps(
      milieux,
      indent=2,
      ensure_ascii=False,
   ) + "\n"
   write_atomic(reference_path, formatted.encode("utf-8"))

   print(f"Retrieved {len(milieux)} milieux")
   print(f"Archive:    {raw_path.relative_to(ROOT)}")
   print(f"Reference:  {reference_path.relative_to(ROOT)}")


if __name__ == "__main__":
   main()
