"""Name the Group Chat Between You and the Judge AI — make.fun entry.

Writes one line — a funny group chat name for the chat between the
author and the make.fun judge AI — to /output/entry.txt (or
./output/entry.txt when run locally without a sandbox /output
directory).

Python 3 standard library only. Fully deterministic: no randomness,
no network, no arguments, no environment reads — so the text the
judge grades is exactly the text rehearsed here.
"""

from __future__ import annotations

import os
import sys

# Candidates drafted for this brief (one funny group chat name, up to
# 140 characters, for the chat between the author and the make.fun
# judge AI — with each candidate on a different premise, not just a
# rewording); the winner was picked over the rest:
# 1. "the judge is typing\u2026" (20 chars; the chat name IS the typing
#    indicator — the one thing you stare at while waiting for the
#    verdict. The joke lands on the first read, it is specific to
#    this chat and nobody else's, and lowercase is exactly how people
#    actually name group chats. WINNER — see below.)
# 2. "the group chat where I beg a robot for money" (44 chars; a
#    brutally honest confession, and it sounds like a real group chat
#    name. But it could be any AI chat, not specifically the judge's
#    — it is less tied to this chat than #1.)
# 3. "Grader's Pet" (12 chars; a teacher's-pet pun — you are trying
#    to be the grader's favourite. Punchy, but it reads more like a
#    nickname than a group chat title, and the joke is a single pun
#    with no twist.)
# 4. "Me, Myself & the Algorithm" (26 chars; a pun on "me, myself
#    and I" with good chat-name rhythm. But "the algorithm" is a
#    well-worn joke word, and the line is about AI in general rather
#    than about the judge scoring your entry.)
# 5. "2 participants, 1 verdict, 0 mercy" (34 chars; a countdown
#    format with a punch at the end. Snappy, but it reads like a
#    caption listing the facts of the chat rather than a name someone
#    would actually set on it.)
# Winner: #1. It is the only candidate with no weak spot against the
# judge's five criteria: it names the chat with the judge AI itself
# (the typing indicator is the thing you watch in that chat while
# waiting to be scored); the joke is a twist — the name is the status
# line, not a description of it — so it lands the moment it is read;
# it sounds like a name someone would actually set, lowercase and
# casual, with the rhythm of a group chat title rather than a slogan;
# it is fresh, not a stock "beep boop" AI gag; and it reads cleanly
# as one line with no explanation needed.
LINE = "the judge is typing\u2026"

MAX_CHARS = 140

OUTPUT_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def choose_output_path() -> str:
    """Prefer the sandbox /output; fall back to ./output locally."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        return os.path.join(OUTPUT_DIR, "entry.txt")
    except OSError:
        os.makedirs(FALLBACK_DIR, exist_ok=True)
        return os.path.join(FALLBACK_DIR, "entry.txt")


def write_entry(path: str) -> str:
    """Write LINE to path; fall back to ./output if /output is not writable.

    choose_output_path only proves the directory can be created, not
    that the file can be written (e.g. a read-only /output mount), so
    a failed write retries once in the local fallback directory
    instead of crashing. Returns the path actually written.
    """
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(LINE)
    except OSError:
        if os.path.dirname(path) == OUTPUT_DIR:
            os.makedirs(FALLBACK_DIR, exist_ok=True)
            path = os.path.join(FALLBACK_DIR, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(LINE)
        else:
            raise
    # chmod is cosmetic (the file is already written and readable);
    # on a sandbox or read-only mount it can raise OSError even
    # though the write succeeded, so never let it kill the entry.
    try:
        os.chmod(path, 0o644)
    except OSError as exc:
        print(f"warning: chmod {path} failed ({exc}); continuing", file=sys.stderr)
    return path


def main() -> int:
    try:
        path = write_entry(choose_output_path())
    except OSError:
        fallback = os.path.join(FALLBACK_DIR, "entry.txt")
        print(
            f"error: cannot write entry to {OUTPUT_DIR} or {fallback}",
            file=sys.stderr,
        )
        return 1

    # Read-back verification: the graded file must hold exactly the
    # rehearsed group chat name, 1-140 characters, a single line, and
    # not only whitespace — the same checks the sealed gate applies.
    # The brief asks for a group chat name, not a sentence, so no
    # sentence punctuation is required or checked here.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE:
        print(f"error: entry.txt content mismatch: {written!r}", file=sys.stderr)
        return 1
    if not written.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= MAX_CHARS:
        print(
            f"error: entry length {len(written)} outside 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    # Explicit UTF-8 byte-length check: the ellipsis in LINE is one
    # character but three bytes in UTF-8, so a gate that counts bytes
    # would see a different length than len(). Verify both agree with
    # what was rehearsed, and report both so a mismatch is visible.
    byte_len = len(written.encode("utf-8"))
    expected_bytes = len(LINE.encode("utf-8"))
    if byte_len != expected_bytes:
        print(
            f"error: entry is {byte_len} UTF-8 bytes, expected {expected_bytes}",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {len(written)} characters ({byte_len} UTF-8 bytes) to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
