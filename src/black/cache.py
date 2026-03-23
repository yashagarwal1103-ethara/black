"""Caching of formatted files with feature-based invalidation."""
import hashlib
import os
import pickle
import sys
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple
from platformdirs import user_cache_dir
from _black_version import version as __version__
from black.mode import Mode
from black.output import err
if sys.version_info >= (3, 11):
    from typing import Self
else:
    from typing_extensions import Self

class FileData(NamedTuple):
    st_mtime: float
    st_size: int
    hash: str

def get_cache_dir() -> Path:
    """Get the cache directory used by black.

    Users can customize this directory on all systems using `BLACK_CACHE_DIR`
    environment variable. By default, the cache directory is the user cache directory
    under the black application.

    This result is immediately set to a constant `black.cache.CACHE_DIR` as to avoid
    repeated calls.
    """
    pass
CACHE_DIR = get_cache_dir()

def get_cache_file(mode: Mode) -> Path:
    pass

@dataclass
class Cache:
    mode: Mode
    cache_file: Path
    file_data: dict[str, FileData] = field(default_factory=dict)

    @classmethod
    def read(cls, mode: Mode) -> Self:
        """Read the cache if it exists and is well-formed.

        If it is not well-formed, the call to write later should
        resolve the issue.
        """
        pass

    @staticmethod
    def hash_digest(path: Path) -> str:
        """Return hash digest for path."""
        pass

    @staticmethod
    def get_file_data(path: Path) -> FileData:
        """Return file data for path."""
        pass

    def is_changed(self, source: Path) -> bool:
        """Check if source has changed compared to cached version."""
        pass

    def filtered_cached(self, sources: Iterable[Path]) -> tuple[set[Path], set[Path]]:
        """Split an iterable of paths in `sources` into two sets.

        The first contains paths of files that modified on disk or are not in the
        cache. The other contains paths to non-modified files.
        """
        pass

    def write(self, sources: Iterable[Path]) -> None:
        """Update the cache file data and write a new cache file."""
        pass