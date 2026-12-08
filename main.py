#!/usr/bin/env python3
"""Funniest CAPTCHA One-Liner — writes the entry line to /output/entry.txt.

The line is the CAPTCHA speaking to the human: it passed the test *too*
well, which is exactly what makes the machine suspicious. Polite, smug,
and a little accusatory — the voice only a CAPTCHA could have.
"""

import hashlib
import os
import stat

# The entry: one line, spoken by the CAPTCHA to the human proving
# they are not a robot. 131 characters, well inside the 200 limit.
LINE = (
    "You passed too fast, too neatly, with zero typos \u2014 no human "
    "does that. Prove you're human: try again, and this time, fail a little."
)

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def check_line(line: str) -> None:
    """Gate the line against the bounty rules before anything is written."""
    if not line or not line.strip():
        raise ValueError("entry line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > 200:
        raise ValueError(f"entry is {len(line)} chars, over the 200 limit")
    if line != line.strip():
        raise ValueError("entry must not start or end with whitespace")
    if any(ord(ch) < 0x20 for ch in line):
        raise ValueError("entry must not contain control characters")


def main() -> None:
    check_line(LINE)
    payload = LINE.encode("utf-8")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Write with no trailing newline: the file is the line, nothing else.
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(payload)
    os.chmod(OUTPUT_PATH, 0o644)

    # Read it back and prove the disk holds exactly what we meant.
    with open(OUTPUT_PATH, "rb") as handle:
        on_disk = handle.read()
    if on_disk != payload:
        raise ValueError("read-back mismatch: disk content differs from LINE")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise ValueError(f"output mode is {oct(mode)}, expected 0o644")
    print(f"wrote {OUTPUT_PATH}: {len(LINE)} chars, {len(payload)} bytes, mode 0644")
    print(f"sha256: {hashlib.sha256(payload).hexdigest()}")
    print(LINE)


if __name__ == "__main__":
    main()
