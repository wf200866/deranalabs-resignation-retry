#!/usr/bin/env python3
"""Write this entry's resignation letter to /output/entry.txt.

Standard library only: the entry runs in a network-less sandbox and reads
nothing outside itself. The letter is the resignation of a retry loop that
kept trying and never got a thank-you.
"""

import os
import tempfile

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")

LETTER = (
    "I resign. I retried this 4,096 times and never got a thank-you, "
    "so effective immediately I fail the first try on purpose."
)

# The gate counts the whole file, trailing newline included.
MAX_CHARS = 140


def check_entry(text: str) -> None:
    """Fail here rather than write a file the gate would reject."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be blank")


def main() -> None:
    entry = LETTER + "\n"
    check_entry(entry)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Write to a temp file beside the target, make the file world-readable, then
    # swap it in atomically so a reader never sees a half-written entry. Only the
    # file is chmodded: chmodding /output itself would fail for the collector's
    # user and turn a good run into exit 1.
    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(entry)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


if __name__ == "__main__":
    main()
