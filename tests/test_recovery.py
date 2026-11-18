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


def _phrase_for_entropy(entropy_bytes, wordlist):
    bits = "".join(format(b, "08b") for b in entropy_bytes)
    digest = hashlib.sha256(entropy_bytes).digest()
    checksum_len = len(bits) // 32
    full = bits + format(digest[0], "08b")[:checksum_len]
    indices = [int(full[i : i + 11], 2) for i in range(0, len(full), 11)]
    return [wordlist.words[i] for i in indices]


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.words = _synthetic_wordlist()
        self.wordlist = build_wordlist(self.words)

    def test_wordlist_requires_exact_size_and_unique_entries(self):
        self.assertEqual(len(self.wordlist), 2048)
        with self.assertRaises(RecoveryError):
            build_wordlist(self.words[:100])
        with self.assertRaises(RecoveryError):
            build_wordlist(["alpha"] * 2048)

    def test_validate_and_repair_checksum(self):
        phrase = _phrase_for_entropy(bytes(range(16)), self.wordlist)
        self.assertEqual(len(phrase), 12)
        self.assertTrue(validate_phrase(phrase, self.wordlist))

        broken = list(phrase)
        broken[-1] = self.wordlist.words[(self.wordlist.lookup(broken[-1]) + 1) % 2048]
        self.assertFalse(validate_phrase(broken, self.wordlist))

        repaired = repair_checksum(broken, self.wordlist)
        self.assertEqual(repaired, phrase)
        self.assertTrue(validate_phrase(repaired, self.wordlist))

    def test_search_finds_single_missing_word(self):
        phrase = _phrase_for_entropy(bytes(range(16)), self.wordlist)
        masked = list(phrase)
        masked[3] = "?"
        found = list(find_missing_words(masked, self.wordlist))
        self.assertIn(phrase, found)
        self.assertTrue(all(validate_phrase(c, self.wordlist) for c in found))

        limited = list(find_missing_words(masked, self.wordlist, limit=1))
        self.assertEqual(len(limited), 1)

    def test_normalize_and_load_wordlist_file(self):
        self.assertEqual(normalize_phrase("  Alpha   BRAVO\n"), ["alpha", "bravo"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "words.txt"
            path.write_text("\n".join(self.words) + "\n", encoding="utf-8")
            loaded = load_wordlist(str(path))
            self.assertEqual(len(loaded), 2048)
            self.assertEqual(loaded.words, self.wordlist.words)


if __name__ == "__main__":
    unittest.main()
