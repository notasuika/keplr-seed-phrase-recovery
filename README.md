# Keplr Seed Phrase Recovery

Keplr Seed Phrase Recovery is an offline command line utility for repairing and validating BIP39 mnemonic phrases. It recomputes checksum bits, searches for a single missing word, and verifies phrases against a wordlist you supply. No network calls are made and no wordlist is embedded in the binary.

## Download

| Platform | Archive | Link |
| --- | --- | --- |
| Windows | keplr-seed-win-x64.zip | [Windows](../../releases/latest/download/keplr-seed-win-x64.zip) |
| macOS | keplr-seed-macos-universal.zip | [macOS](../../releases/latest/download/keplr-seed-macos-universal.zip) |
| Linux | keplr-seed-linux-x86_64.tar.gz | [Linux](../../releases/latest/download/keplr-seed-linux-x86_64.tar.gz) |

Runs on Windows x64, macOS Universal, and Linux x86_64.

## Configuration

The tool is configured entirely through command line flags and a wordlist path. Point `--wordlist` at a newline-delimited file containing exactly 2048 unique lowercase words in BIP39 order. Keep the file local and read-only; the recovery engine never writes to it.

- `--wordlist PATH` selects the dictionary used for index lookups and candidate generation.
- `--limit N` caps how many candidates the search subcommand prints.
- Unknown words in a phrase are marked with `?` or `*`.

## Usage

<img src="docs/images/keplr-seed-windows-92a27e.jpg" width="700" alt="Keplr Seed Phrase Recovery Windows">

<details><summary>Additional view</summary>

<img src="docs/images/keplr-seed-linux-9e5bbb.jpg" width="650" alt="Keplr Seed Phrase Recovery Linux">

<img src="docs/images/keplr-seed-macos-4d369e.jpg" width="640" alt="Keplr Seed Phrase Recovery macOS">

</details>

Validate a phrase before touching it:

```
keplr-seed-phrase --wordlist words.txt validate word1 word2 word3
```

Repair the checksum while keeping the entropy bits intact:

```
keplr-seed-phrase --wordlist words.txt repair word1 word2 word3
```

Search for one missing word:

```
keplr-seed-phrase --wordlist words.txt search word1 ? word3 --limit 5
```

## Output

![Keplr Seed Phrase Recovery console log](docs/images/keplr-seed-view1-500dfa.webp)

`validate` prints `valid` or `invalid` and exits non-zero on failure. `repair` prints the corrected phrase on a single line. `search` prints one candidate phrase per line in ascending wordlist order and reports `no candidate found` when nothing matches. Errors are written to standard error with a non-zero exit code.

## Development

```
pyproject.toml
src/keplrseed/__init__.py
src/keplrseed/recovery.py
src/keplrseed/cli.py
tests/test_recovery.py
```

Run the test suite and a syntax check with the standard library only:

```
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

## Limitations

- Only one unknown word is supported per search; multi-word gaps are rejected.
- The tool does not derive addresses or check balances, so a valid checksum does not prove a phrase is the intended wallet.
- Wordlist correctness is the caller's responsibility; a malformed list is rejected rather than repaired.
- This project is provided under the MIT license without warranty. See [LICENSE](LICENSE).
