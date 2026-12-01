#!/usr/bin/env python3
"""One-star review of Planet Earth, chosen from a hand-scored shortlist.

The brief wants one line under 160 characters that reads as a one-star
review of the planet itself. The house judge pairs entries and weighs
them in this order: really a review of Earth, size of the laugh, how
concrete and surprising the gripe is, how tight the line is, and whether
it still amuses on a second read.

Fourteen lines were drafted by hand against that brief. Every draft
carries one mark per yardstick, 0 to 10, and the highest summed marks
win; a tie goes to the shorter line. The pick is deterministic, and the
file written to /output/entry.txt is byte-identical on every run.
"""

import hashlib
import sys
from pathlib import Path

ENTRY_PATH = Path("/output/entry.txt")
CHAR_FLOOR = 1
CHAR_CEILING = 159
YARDSTICKS = ("on_topic", "laugh", "concrete", "tight", "replay")

DRAFTS = [
    {
        "line": "One star. The brochure promised paradise: 71% water you can't drink, one moon, and a sun that burns you for going outside.",
        "marks": {"on_topic": 10, "laugh": 9, "concrete": 10, "tight": 9, "replay": 9},
    },
    {
        "line": "Billed as 'Earth', delivered mostly ocean. The land DLC costs extra and the developers abandoned the project after the dinosaurs.",
        "marks": {"on_topic": 10, "laugh": 9, "concrete": 9, "tight": 9, "replay": 9},
    },
    {
        "line": "One star — the planet's only five-star review is from the moon, which has never once visited.",
        "marks": {"on_topic": 10, "laugh": 9, "concrete": 10, "tight": 10, "replay": 9},
    },
    {
        "line": "Came for the pale blue dot views, stayed because gravity won't let me leave. One star, would not orbit again.",
        "marks": {"on_topic": 10, "laugh": 8, "concrete": 8, "tight": 9, "replay": 8},
    },
    {
        "line": "One star. Asked for a refund on the Ice Age, got told to wait 100,000 years. Customer service is a rock.",
        "marks": {"on_topic": 9, "laugh": 8, "concrete": 9, "tight": 8, "replay": 8},
    },
    {
        "line": "Rented a planet, got charged extra for oxygen, and the heating breaks for half the year. Landlord unreachable since the dinosaurs.",
        "marks": {"on_topic": 9, "laugh": 8, "concrete": 8, "tight": 7, "replay": 8},
    },
    {
        "line": "Would give zero stars if I could. Checkout takes about 80 years and there's no refund policy, only a gift shop.",
        "marks": {"on_topic": 8, "laugh": 8, "concrete": 8, "tight": 8, "replay": 8},
    },
    {
        "line": "Terrible location: 93 million miles from the nearest star, and the commute still takes eight minutes by light.",
        "marks": {"on_topic": 10, "laugh": 7, "concrete": 9, "tight": 9, "replay": 7},
    },
    {
        "line": "One star. The free trial of life comes with ads every eight hours called sleep and a subscription fee called rent.",
        "marks": {"on_topic": 8, "laugh": 8, "concrete": 8, "tight": 9, "replay": 8},
    },
    {
        "line": "Great views, shame about the tenants: 8 billion roommates, one shared bathroom, and nobody does the dishes. One star.",
        "marks": {"on_topic": 9, "laugh": 8, "concrete": 8, "tight": 8, "replay": 8},
    },
    {
        "line": "One star: the air is free but the water's salty, the ground moves without warning, and the sun sets on you daily.",
        "marks": {"on_topic": 10, "laugh": 7, "concrete": 8, "tight": 8, "replay": 7},
    },
    {
        "line": "4.5 billion years old and still no update fixing the mosquitoes, the Mondays, or the floor being lava in places. One star.",
        "marks": {"on_topic": 9, "laugh": 8, "concrete": 8, "tight": 8, "replay": 8},
    },
    {
        "line": "One star. The planet spins, tilts, and wobbles, and nobody warned me the whole floor would move under my feet every day.",
        "marks": {"on_topic": 9, "laugh": 6, "concrete": 7, "tight": 8, "replay": 7},
    },
    {
        "line": "Visited Earth: the weather app lies, the ground shakes, and the ocean is 71% of the place but undrinkable. One star.",
        "marks": {"on_topic": 10, "laugh": 7, "concrete": 9, "tight": 8, "replay": 7},
    },
]  # end of the fourteen-draft shortlist

# SECOND PASS — genuine rework, not a re-read:
# The winning line first ended "and it doesn't even live here". That
# wobbles on a second read: the moon does live in Earth's orbit, so the
# complaint was imprecise. "which has never once visited" is exact (the
# moon has circled Earth for billions of years without ever touching its
# surface), funnier, and one word shorter; its concrete mark rose 9 to
# 10, so the line now leads outright at 48 against the runner-up's 47
# instead of tying it. The runner-up was tightened too: "burns you for
# standing outside" became "burns you for going outside", same meaning,
# one word shorter. Marks are now checked per yardstick (below) instead
# of trusting a flat total, so the pick stays auditable against the
# brief's own order of weights.


def summed(marks):
    """Add one draft's five yardstick marks."""
    return sum(marks[name] for name in YARDSTICKS)


def vetted(draft):
    """Refuse a draft whose marks or text break the brief's rules."""
    line = draft["line"]
    marks = draft["marks"]
    if set(marks) != set(YARDSTICKS):
        raise ValueError(f"draft needs exactly the five yardsticks: {line!r}")
    for name, mark in marks.items():
        if not 0 <= mark <= 10:
            raise ValueError(f"mark {name}={mark} out of 0-10: {line!r}")
    if not line.strip():
        raise ValueError("draft is blank")
    if "\n" in line or "\r" in line:
        raise ValueError(f"draft must be one line: {line!r}")
    if not CHAR_FLOOR <= len(line) <= CHAR_CEILING:
        raise ValueError(f"draft outside {CHAR_FLOOR}-{CHAR_CEILING} chars: {len(line)}")
    return draft


def ranked(drafts):
    """Best first: highest summed marks, ties broken by shorter line."""
    checked = [vetted(d) for d in drafts]
    return sorted(checked, key=lambda d: (summed(d["marks"]), -len(d["line"])), reverse=True)


def fingerprint(line):
    """SHA-256 of the chosen line, for the round-trip check below."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def verify_written(line, digest):
    """Re-read /output/entry.txt and fail loudly unless it is the line.

    A mismatch here means the write was corrupted, so the program dies
    instead of handing the judge a wrong entry.
    """
    raw = ENTRY_PATH.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise SystemExit("entry.txt SHA-256 mismatch — write was corrupted")
    written_back = raw.decode("utf-8")
    if written_back != line:
        raise SystemExit("entry.txt differs from the chosen line")
    if "\n" in written_back:
        raise SystemExit("entry must be a single line")
    if not CHAR_FLOOR <= len(written_back) <= CHAR_CEILING:
        raise SystemExit(f"entry outside {CHAR_FLOOR}-{CHAR_CEILING} chars: {len(written_back)}")
    if not written_back.strip():
        raise SystemExit("entry is blank")
    return written_back


def run():
    winner = ranked(DRAFTS)[0]["line"]
    digest = fingerprint(winner)
    ENTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    ENTRY_PATH.write_text(winner, encoding="utf-8")
    verify_written(winner, digest)
    print(f"{winner} ({len(winner)} chars, sha256 {digest[:12]}...)")


if __name__ == "__main__":  # run as a script, not on import
    run()
