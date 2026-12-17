#!/usr/bin/env python3
"""Write the explain-your-job-to-grandma one-liner to entry.txt.

The line is validated (one sentence, word and character caps from the
bounty brief) before anything is written, so a bad edit fails loudly
instead of producing an entry the gate would reject.

Usage: python3 main.py [output_dir]
Writes entry.txt into output_dir (default: /output), creating it if needed.
The entry is validated against the competition caps: one sentence of at
most 25 words, and 1 to 200 characters of UTF-8 text on a single line,
with no leading or trailing whitespace and no tab or control characters.
"""

import sys
import unicodedata
from pathlib import Path

ENTRY = (
    "Grandma, I'm an influencer: companies pay me to smile at a soup "
    "can on camera like Tuesday changed my life."
)
MAX_CHARS = 200
MAX_WORDS = 25


def validate_entry(entry: str) -> None:
    """Raise ValueError unless entry is one sentence within the caps."""
    if not entry:
        raise ValueError("entry must not be empty")
    if len(entry) > MAX_CHARS:
        raise ValueError(f"entry is {len(entry)} characters; limit is {MAX_CHARS}")
    words = entry.split()
    if len(words) > MAX_WORDS:
        raise ValueError(f"entry is {len(words)} words; limit is {MAX_WORDS}")
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if not entry.endswith("."):
        raise ValueError("entry must be a sentence ending with a period")
    if any(mark in entry[:-1] for mark in ".!?"):
        raise ValueError("entry must be a single sentence")
    for char in entry:
        if char in "\n\r\t":
            raise ValueError("entry must be a single line with no tabs")
        if unicodedata.category(char) == "Cc":
            raise ValueError(f"entry contains a control character: U+{ord(char):04X}")
    entry.encode("utf-8")


def write_entry(entry: str, output_dir: Path) -> Path:
    """Validate entry and write it, plus a trailing newline, to output_dir."""
    validate_entry(entry)
    if output_dir.exists() and not output_dir.is_dir():
        raise ValueError(f"output_dir exists but is not a directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.txt"
    output_path.write_bytes((entry + "\n").encode("utf-8"))
    return output_path


def main(argv: list[str]) -> int:
    """Parse the optional output directory argument and write the entry."""
    if len(argv) > 2:
        print("FAIL: too many arguments; usage: python3 main.py [output_dir]", file=sys.stderr)
        return 2
    if len(argv) > 1 and not argv[1].strip():
        print("FAIL: output_dir must not be empty or blank", file=sys.stderr)
        return 2
    output_dir = Path(argv[1]) if len(argv) > 1 else Path("/output")
    try:
        output_path = write_entry(ENTRY, output_dir)
    except (ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {output_path} ({len(ENTRY)} chars, {len(ENTRY.split())} words)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
