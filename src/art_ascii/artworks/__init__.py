"""Finds the artworks. Each folder here defines an ARTWORK, named after the folder."""

from importlib import import_module
from pkgutil import iter_modules

from art_ascii.engine.artwork import Artwork

FOLDERS = [module.name for module in iter_modules(__path__) if module.ispkg]


def load_artwork(folder: str) -> Artwork:
    return import_module(f"{__name__}.{folder}").ARTWORK


ARTWORKS = {folder.replace("_", "-"): load_artwork(folder) for folder in FOLDERS}
