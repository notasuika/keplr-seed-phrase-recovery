"""Command line interface for offline seed phrase recovery."""

import argparse
import sys
from typing import List, Optional

from .recovery import (
    RecoveryError,
    find_missing_words,
    load_wordlist,
    normalize_phrase,
    repair_checksum,
    validate_phrase,
)

