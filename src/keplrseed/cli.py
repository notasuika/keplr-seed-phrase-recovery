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


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="keplr-seed-phrase",
        description="Offline BIP39 checksum repair, missing-word search and wordlist validation.",
    )
