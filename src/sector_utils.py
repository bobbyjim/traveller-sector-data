
""" Common sector utilities for Traveller sector data. """

from pathlib import Path

SECTOR_SUFFIX = "tsv"
SECTOR_ARCHIVE_SUFFIX = SECTOR_SUFFIX +".gz"

def _short_name(name, abbreviation):
    return abbreviation or name.replace(" ", "")[:4]

def build_archive_filename(x, y, name, abbreviation, milieu) -> Path:
    short_name = _short_name(name, abbreviation)
    return Path("data_fetched") / milieu / f"X{x:+04}.Y{y:+04}.{short_name}.{SECTOR_ARCHIVE_SUFFIX}"

def build_tsv_filename(x, y, name, abbreviation, milieu) -> Path:
    short_name = _short_name(name, abbreviation)
    return Path("data_fetched") / milieu / f"X{x:+04}.Y{y:+04}.{short_name}.{SECTOR_SUFFIX}"
