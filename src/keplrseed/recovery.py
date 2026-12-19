"""BIP39 checksum repair, missing-word search and wordlist validation.

All operations are deterministic and offline. Wordlists are supplied by the
caller as a path to a newline-delimited file, so no dictionary is embedded.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple

VALID_LENGTHS = (12, 15, 18, 21, 24)
CHECKSUM_BITS = {12: 4, 15: 5, 18: 6, 21: 7, 24: 8}
WORD_COUNT = 2048


class RecoveryError(ValueError):
    """Raised when a wordlist or phrase cannot be processed."""


@dataclass(frozen=True)
class Wordlist:
    """A BIP39-style wordlist with deterministic index lookups."""

    words: Tuple[str, ...]
    index: dict

    def __len__(self) -> int:
        return len(self.words)

    def lookup(self, word: str) -> int:
        try:
            return self.index[word]
        except KeyError as exc:
            raise RecoveryError("word not in wordlist: %s" % word) from exc


def load_wordlist(path: str) -> Wordlist:
    """Load and validate a newline-delimited wordlist from ``path``."""
    source = Path(path)
    if not source.is_file():
        raise RecoveryError("wordlist file not found: %s" % path)
    raw = source.read_text(encoding="utf-8")
    words: List[str] = []
    for line in raw.splitlines():
        cleaned = line.strip().lower()
        if cleaned:
            words.append(cleaned)
    return build_wordlist(words)


def build_wordlist(words: Iterable[str]) -> Wordlist:
    """Build a wordlist from an iterable of words, enforcing BIP39 rules."""
    items = [word.strip().lower() for word in words if word.strip()]
    if len(items) != WORD_COUNT:
        raise RecoveryError(
            "wordlist must contain exactly %d words, found %d" % (WORD_COUNT, len(items))
        )
    if len(set(items)) != WORD_COUNT:
        raise RecoveryError("wordlist contains duplicate entries")
    for word in items:
        if any(ch.isspace() for ch in word):
            raise RecoveryError("wordlist entry contains whitespace: %r" % word)
    ordered = tuple(sorted(items))
    return Wordlist(words=ordered, index={w: i for i, w in enumerate(ordered)})


def normalize_phrase(text: str) -> List[str]:
    """Split a phrase into lowercase words, collapsing arbitrary whitespace."""
    return [part for part in text.lower().split() if part]


def _indices_to_bits(indices: Sequence[int]) -> str:
    return "".join(format(i, "011b") for i in indices)


def _bits_to_indices(bits: str) -> List[int]:
    return [int(bits[i : i + 11], 2) for i in range(0, len(bits), 11)]


def _split_entropy(bits: str, word_count: int) -> Tuple[str, str]:
    checksum_len = CHECKSUM_BITS[word_count]
    entropy_len = len(bits) - checksum_len
    return bits[:entropy_len], bits[entropy_len:]


def _checksum_for(entropy_bits: str) -> str:
    entropy = int(entropy_bits, 2).to_bytes(len(entropy_bits) // 8, "big")
    digest = hashlib.sha256(entropy).digest()
    return format(digest[0], "08b")


def _phrase_bits(words: Sequence[str], wordlist: Wordlist) -> str:
    return _indices_to_bits([wordlist.lookup(word) for word in words])


def validate_phrase(words: Sequence[str], wordlist: Wordlist) -> bool:
    """Return True when ``words`` has a valid length, vocabulary and checksum."""
    if len(words) not in VALID_LENGTHS:
        return False
    try:
        bits = _phrase_bits(words, wordlist)
    except RecoveryError:
        return False
    entropy_bits, checksum_bits = _split_entropy(bits, len(words))
    expected = _checksum_for(entropy_bits)[: len(checksum_bits)]
    return checksum_bits == expected


def repair_checksum(words: Sequence[str], wordlist: Wordlist) -> List[str]:
    """Return a copy of ``words`` with the checksum bits recomputed.

    The entropy bits are preserved; only the trailing checksum bits change.
    """
    if len(words) not in VALID_LENGTHS:
        raise RecoveryError(
            "phrase must have one of %s words, found %d"
            % (", ".join(str(n) for n in VALID_LENGTHS), len(words))
        )
    bits = _phrase_bits(words, wordlist)
    entropy_bits, checksum_bits = _split_entropy(bits, len(words))
    fixed = entropy_bits + _checksum_for(entropy_bits)[: len(checksum_bits)]
    return [wordlist.words[i] for i in _bits_to_indices(fixed)]


def find_missing_words(
    words: Sequence[str],
    wordlist: Wordlist,
    limit: Optional[int] = None,
) -> Iterator[List[str]]:
    """Yield candidate phrases that fill a single unknown word.

    The unknown word may be marked with ``?`` or ``*``. Only candidates whose
    checksum validates are produced, in ascending wordlist order.
    """
    if len(words) not in VALID_LENGTHS:
        raise RecoveryError(
            "phrase must have one of %s words, found %d"
            % (", ".join(str(n) for n in VALID_LENGTHS), len(words))
        )
    markers = [i for i, w in enumerate(words) if w in ("?", "*")]
    if len(markers) != 1:
        raise RecoveryError("exactly one unknown word marker is required")
    slot = markers[0]
    known = list(words)
    produced = 0
    for candidate in wordlist.words:
        known[slot] = candidate
        if validate_phrase(known, wordlist):
            yield list(known)
            produced += 1
            if limit is not None and produced >= limit:
                return


def describe_phrase(words: Sequence[str], wordlist: Wordlist) -> dict:
    """Summarize a phrase without exposing its full contents."""
    unknown = [w for w in words if w in ("?", "*")]
    known = [w for w in words if w not in ("?", "*")]
    return {
        "word_count": len(words),
        "length_valid": len(words) in VALID_LENGTHS,
        "unknown_slots": len(unknown),
        "checksum_valid": bool(known) and len(unknown) == 0 and validate_phrase(words, wordlist),
    }
