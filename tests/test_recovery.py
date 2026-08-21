import hashlib
import tempfile
import unittest
from pathlib import Path

from keplrseed.recovery import (
    RecoveryError,
    build_wordlist,
    find_missing_words,
    load_wordlist,
    normalize_phrase,
    repair_checksum,
    validate_phrase,
)


def _synthetic_wordlist():
    """Deterministic 2048-word list built from short stems, no embedded table."""
    stems = ["alpha", "bravo", "cobalt", "delta", "ember", "flint", "gamma", "harbor"]
    words = []
    for stem in stems:
        for n in range(256):
            words.append("%s%03d" % (stem, n))
    return words


