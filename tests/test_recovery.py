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


