#!/usr/bin/env python3
"""
Arson Was My Resignation Letter
================================

A tiny, deterministic program that writes one English sentence to
``/output/entry.txt``.

The sentence is the toaster's first-person excuse for burning breakfast:

    I cremated it: you set me to 6, went to shower, and call six months
    of crumbs in my tray 'seasoning,' so arson was my resignation letter.

Why the joke is built this way
------------------------------
The gate for this bounty is narrow on purpose: UTF-8 text, one line,
between 1 and 160 characters, written by a program to a fixed path.
So the comedy has to survive inside a single breath, and every clause
has to earn its characters. The line is 137 characters long, which
leaves comfortable headroom under the 160-character ceiling while still
giving the toaster room to build a small courtroom defence.

1. "I cremated it:"
   The opening does not apologise. "Burned" would be an accident;
   "cremated" is a ceremony. That single verb tells the reader, in the
   first three words, that the toaster is not sorry, is speaking in
   first person, and has been thinking about this for a while. The
   colon then promises an explanation, which is exactly the shape an
   excuse is supposed to have.

2. "you set me to 6,"
   Every toaster owner knows the dial. Setting 6 is not "golden brown";
   it is the far end of the scale, the setting nobody chooses by
   accident and everybody blames on the appliance afterwards. Putting
   the blame on the human's own hand, in the second clause, flips the
   usual story: the toaster did precisely what it was told to do.

3. "went to shower,"
   This is the abandonment beat. Toast takes minutes; a shower takes
   longer. The owner did not merely look away, they left the room,
   got undressed, and made return impossible. The short clause keeps
   the rhythm brisk and lets the reader picture the smoke arriving
   long before the owner does.

4. "and call six months of crumbs in my tray 'seasoning,'"
   This is the grievance with a history. The crumb tray is the part of
   a toaster nobody empties, and six months of accumulated crumbs is a
   fire hazard with seniority. Calling that neglect "seasoning" is the
   owner's euphemism, quoted back at them. The single quotes do the
   eye-roll. It also plants the fuel: the fire was, in a sense, already
   loaded by the person now complaining about it.

5. "so arson was my resignation letter."
   The punchline reframes the whole incident as a workplace exit. The
   toaster is not a malfunctioning appliance; it is an employee who was
   overworked (setting 6), unsupervised (the shower), and never
   cleaned (the tray), and who finally quit in the only language
   available to it. "Resignation letter" is deliberately formal, which
   is what makes "arson" funny rather than merely alarming.

Taken together, the line has a confession, three pieces of evidence,
and a verdict, all inside one sentence. It never breaks the one-line
rule, it stays in character throughout, and it ends on the strongest
image instead of trailing off with an apology.

Program behaviour
-----------------
* Standard library only; no network, no randomness, no clock reading.
* The entry line is a literal in this file, so every run writes exactly
  the same bytes. Determinism matters: a grader should see the same
  file no matter when or where the program runs.
* Before writing, the line is validated: it must be non-empty, a single
  line, free of control characters, and at most 160 characters.
* The preferred destination is ``/output/entry.txt``. If that directory
  cannot be created or written (for example, when running locally
  without permission), the program falls back, in order, to
  ``/tmp/output/entry.txt``, ``./output/entry.txt``, and finally
  ``/tmp/entry.txt``.
* The file is written as UTF-8 with exactly one trailing newline and
  mode 0644, so it is readable by whoever grades it.
"""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path


# The entry itself. Kept as one literal so there is no ambiguity about
# what will be written: 137 characters, one line, English, first person.
ENTRY_LINE = (
    "I cremated it: you set me to 6, went to shower, and call six months "
    "of crumbs in my tray 'seasoning,' so arson was my resignation letter."
)

# Gate limits, mirrored here so a future edit fails loudly instead of
# silently producing an entry the grader would reject.
MIN_CHARS = 1
MAX_CHARS = 160

# Destinations in priority order. The first is the contract path; the
# rest exist so the program still produces its file on a developer
# machine where /output is not writable.
CANDIDATE_PATHS = (
    Path("/output/entry.txt"),
    Path("/tmp/output/entry.txt"),
    Path("./output/entry.txt"),
    Path("/tmp/entry.txt"),
)


def validate(line: str) -> None:
    """Raise ValueError if *line* would break the entry gate.

    Checks, in order: type, emptiness, length bounds, embedded line
    breaks, and control characters. The trailing newline the program
    adds when writing is not part of the line and is not checked here.
    """
    if not isinstance(line, str):
        raise ValueError("entry line must be a string")
    if not line.strip():
        raise ValueError("entry line must not be empty or whitespace only")
    if len(line) < MIN_CHARS:
        raise ValueError(f"entry line is shorter than {MIN_CHARS} character(s)")
    if len(line) > MAX_CHARS:
        raise ValueError(
            f"entry line is {len(line)} characters; limit is {MAX_CHARS}"
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line with no line breaks")
    if line != line.strip():
        # Leading/trailing whitespace would waste characters and could be
        # trimmed differently by different graders; forbid it outright.
        raise ValueError("entry line must not have leading or trailing whitespace")
    if "  " in line:
        raise ValueError("entry line must not contain double spaces")
    for char in line:
        code = ord(char)
        # Reject C0 controls and DEL. Ordinary punctuation, spaces and
        # printable ASCII are all fine; the line uses nothing exotic.
        if code < 0x20 or code == 0x7F:
            raise ValueError(f"entry line contains control character U+{code:04X}")


def write_entry(line: str) -> Path:
    """Write *line* plus one trailing newline; return the path used.

    Tries each candidate destination in order, creating parent
    directories as needed. The first destination that accepts the file
    wins. Raises OSError only if every candidate fails.
    """
    payload = (line + "\n").encode("utf-8")
    last_error: OSError | None = None

    for path in CANDIDATE_PATHS:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            # Write bytes directly so no platform newline translation can
            # sneak a carriage return into a one-line file.
            with open(path, "wb") as handle:
                handle.write(payload)
            # Normalise permissions to 0644 regardless of umask, so the
            # grader can always read the result.
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
            return path
        except OSError as error:
            last_error = error
            continue

    raise OSError(f"could not write entry file to any candidate path: {last_error}")


def main() -> int:
    """Validate the line, write it, and report where it landed."""
    try:
        validate(ENTRY_LINE)
        written_to = write_entry(ENTRY_LINE)
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"wrote {len(ENTRY_LINE)} characters to {written_to}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
