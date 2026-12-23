
""" Common sector utilities for Traveller sector data. """

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

UNKNOWN_MILIEU_NAME = "unknown"
SECTOR_SUFFIX = "tsv"
SECTOR_ARCHIVE_SUFFIX = SECTOR_SUFFIX +".gz"

def _short_name(name, abbreviation):
    actual_abbreviation = abbreviation[:4] if abbreviation else None
    return actual_abbreviation or name.replace(" ", "")[:4]

def build_archive_filename(x, y, name, abbreviation, milieu) -> Path:
    short_name = _short_name(name, abbreviation)
    return ROOT / Path("data_fetched") / milieu / f"X{x:+04}.Y{y:+04}.{short_name}.{SECTOR_ARCHIVE_SUFFIX}"

def build_tsv_filename(x, y, name, abbreviation, milieu) -> Path:
    short_name = _short_name(name, abbreviation)
    return ROOT / Path("data_fetched") / milieu / f"X{x:+04}.Y{y:+04}.{short_name}.{SECTOR_SUFFIX}"
