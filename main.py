# One-Star Reviews of Planet Earth — make.fun bounty
# u-obitoo2005-one-star-reviews-of-planet-earth-82746f2b
#
# The program writes one line of plain text (1-159 characters) to
# /output/entry.txt: the funniest one-star review of Planet Earth that
# fits in a single line under 160 characters.
#
# The brief, read in full before drafting: nothing to build, install or
# run, no repository needed. An AI judge compares entries two at a time
# and weighs, in this order:
#   1. really a review of the planet itself (Earth, not life on it)
#   2. how hard the joke lands
#   3. how specific and surprising the complaint is
#   4. how tightly it is written
#   5. whether it still holds up on a second read
# Each candidate below carries a hand score per criterion (0-10), summed
# to pick the winner. Selection is deterministic: highest total wins,
# ties go to the shorter text. The output is byte-identical on every run.
#
# 14 original candidates, hand-drafted against the brief above.
# Scores are (planet, joke, specific/surprising, tight, second-read).

CANDIDATES = [
    # (planet, joke, specific, tight, second-read) = total
    ("One star. The brochure promised paradise: 71% water you can't "
     "drink, one moon, and a sun that burns you for going outside.",
     (10, 9, 10, 9, 9)),  # 47: three concrete planetary facts, review voice
    ("Billed as 'Earth', delivered mostly ocean. The land DLC costs "
     "extra and the developers abandoned the project after the dinosaurs.",
     (10, 9, 9, 9, 9)),  # 46: strong premise, "developers abandoned" lands
    ("One star \u2014 the planet's only five-star review is from the moon, "
     "which has never once visited.",
     (10, 9, 10, 10, 9)),  # 48: tightest line; the moon has orbited Earth
     # for billions of years without ever visiting the surface, so the
     # twist survives a second read instead of wobbling on it.
    ("Came for the pale blue dot views, stayed because gravity won't let "
     "me leave. One star, would not orbit again.",
     (10, 8, 8, 9, 8)),  # 43: gravity trap is good, punch is gentler
    ("One star. Asked for a refund on the Ice Age, got told to wait "
     "100,000 years. Customer service is a rock.",
     (9, 8, 9, 8, 8)),  # 42: Ice Age refund is fresh; "rock" closer is cute
    ("Rented a planet, got charged extra for oxygen, and the heating "
     "breaks for half the year. Landlord unreachable since the dinosaurs.",
     (9, 8, 8, 7, 8)),  # 40: landlord joke is familiar, runs long
    ("Would give zero stars if I could. Checkout takes about 80 years "
     "and there's no refund policy, only a gift shop.",
     (8, 8, 8, 8, 8)),  # 40: funny, but about a life, not the planet
    ("Terrible location: 93 million miles from the nearest star, and the "
     "commute still takes eight minutes by light.",
     (10, 7, 9, 9, 7)),  # 42: commute-by-light is clever, joke is soft
    ("One star. The free trial of life comes with ads every eight hours "
     "called sleep and a subscription fee called rent.",
     (8, 8, 8, 9, 8)),  # 41: sleep-as-ads is good, but not about Earth
    ("Great views, shame about the tenants: 8 billion roommates, one "
     "shared bathroom, and nobody does the dishes. One star.",
     (9, 8, 8, 8, 8)),  # 41: roommates angle works, slightly generic
    ("One star: the air is free but the water's salty, the ground moves "
     "without warning, and the sun sets on you daily.",
     (10, 7, 8, 8, 7)),  # 40: a list, no single punch
    ("4.5 billion years old and still no update fixing the mosquitoes, "
     "the Mondays, or the floor being lava in places. One star.",
     (9, 8, 8, 8, 8)),  # 41: "floor being lava" is the best bit here
    ("One star. The planet spins, tilts, and wobbles, and nobody warned "
     "me the whole floor would move under my feet every day.",
     (9, 6, 7, 8, 7)),  # 37: wobble premise never quite becomes a joke
    ("Visited Earth: the weather app lies, the ground shakes, and the "
     "ocean is 71% of the place but undrinkable. One star.",
     (10, 7, 9, 8, 7)),  # 41: undrinkable ocean returns, framing is flat
]

# REVISION (second pass, real changes — not a walk-through):
# - Winning line reworked: "and it doesn't even live here" wobbled on a
#   second read — the moon does live in Earth's orbit, so the complaint
#   was imprecise. "which has never once visited" is exact (the moon has
#   orbited for billions of years without ever visiting the surface),
#   funnier, and one word shorter; specific/surprising rises 9 -> 10, so
#   candidate 3 now wins outright at 48 instead of tying candidate 1.
# - Runner-up also tightened: "burns you for standing outside" became
#   "burns you for going outside" — one word shorter, same meaning.
# - Scoring is now per-criterion tuples, not a flat total, so the pick is
#   auditable against the brief's own order of weights.
#
# Winner after revision: candidate 3 (48).

# The gate requires 1-159 characters of non-whitespace UTF-8 text,
# a single line, and a review of Planet Earth itself.


def pick(candidates):
    best = None
    for text, scores in candidates:
        assert len(scores) == 5, f"candidate needs 5 criterion scores: {text!r}"
        assert all(0 <= s <= 10 for s in scores), f"score out of range: {text!r}"
        total = sum(scores)
        assert 1 <= len(text) <= 159, f"candidate over gate: {len(text)} chars"
        assert text.strip(), "candidate is blank"
        assert "\n" not in text, "candidate must be a single line"
        key = (total, -len(text))  # highest score, then shortest
        if best is None or key > best[0]:
            best = (key, text)
    return best[1]


def main():
    line = pick(CANDIDATES)
    import hashlib
    import os
    expected_sha256 = hashlib.sha256(line.encode("utf-8")).hexdigest()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(line)
    # Verify what landed on disk: byte-identical to the chosen line
    # (SHA-256), one line only, inside the 1-159 character gate. A mismatch
    # here means the program failed loudly instead of submitting a wrong
    # entry.
    with open("/output/entry.txt", "rb") as f:
        raw = f.read()
    assert hashlib.sha256(raw).hexdigest() == expected_sha256, \
        "entry.txt SHA-256 mismatch — write was corrupted"
    written = raw.decode("utf-8")
    assert written == line, "entry.txt differs from the chosen line"
    assert "\n" not in written, "entry must be a single line"
    assert 1 <= len(written) <= 159, f"entry over gate: {len(written)} chars"
    assert written.strip(), "entry is blank"
    print(f"{line} ({len(written)} chars, sha256 {expected_sha256[:16]}…)")


if __name__ == "__main__":
    main()
