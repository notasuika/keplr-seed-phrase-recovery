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
    parser.add_argument("--wordlist", required=True, help="path to a 2048-word newline-delimited list")
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="check vocabulary and checksum of a phrase")
    validate.add_argument("phrase", nargs="+", help="words of the phrase")

    repair = sub.add_parser("repair", help="recompute checksum bits for a phrase")
    repair.add_argument("phrase", nargs="+", help="words of the phrase")

    search = sub.add_parser("search", help="fill one unknown word marked with ? or *")
    search.add_argument("phrase", nargs="+", help="words of the phrase with one marker")
    search.add_argument("--limit", type=int, default=0, help="stop after N candidates (0 = all)")
    return parser


def _emit(lines: List[str]) -> None:
    for line in lines:
        sys.stdout.write(line + "\n")


def run(argv: Optional[List[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        wordlist = load_wordlist(args.wordlist)
        words = normalize_phrase(" ".join(args.phrase))
        if args.command == "validate":
            ok = validate_phrase(words, wordlist)
            _emit(["valid" if ok else "invalid"])
            return 0 if ok else 1
        if args.command == "repair":
            fixed = repair_checksum(words, wordlist)
            _emit([" ".join(fixed)])
            return 0
        if args.command == "search":
            limit = args.limit if args.limit and args.limit > 0 else None
            found = 0
            for candidate in find_missing_words(words, wordlist, limit=limit):
                _emit([" ".join(candidate)])
                found += 1
            if found == 0:
                _emit(["no candidate found"])
                return 1
            return 0
    except RecoveryError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    return 2


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
