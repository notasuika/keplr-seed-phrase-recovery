"""BIP39 checksum repair, missing-word search and wordlist validation.

All operations are deterministic and offline. Wordlists are supplied by the
caller as a path to a newline-delimited file, so no dictionary is embedded.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple
