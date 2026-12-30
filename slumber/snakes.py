"""Snakes and ladders, on a board that's made out of what has been going on.

Every ladder is something good that happened here in the last few weeks, and every snake is something that wasn't. There
is a different board each day. The dice are thrown on the page (see web/snakes.js), and nothing is kept, so all that
happens here is that the board gets drawn up, and somebody is asked whether they'd like a game.
"""

import random
import re

from . import gossip, words

SIDE, SQUARES, EACH = 8, 64, 6           # eight rows of eight, and how many there are of ladders and of snakes
LONGEST = 105                            # anything that takes more letters than this to say is left out
# For a village where hardly anything has happened yet. They're about nobody in particular.
GOOD = ["Somebody found a biscuit in a coat pocket", "The bus was on time", "It stopped raining just before the washing went out", "There was one bun left, and it was a good one", "Somebody remembered whose casserole dish it was", "The lost glove was on the wall, where anybody could see it"]
BAD = ["Somebody trod on a snail, and it was a friend’s", "The bus was early, and nobody was ready", "It rained on the washing", "The last bun went to somebody else", "Somebody sat on the crossword", "The milk had turned"]


def _first(text):
    """The first sentence of something, without the full stop. If it's too long to say, there isn't one."""
    said = re.split(r"(?<=[^ .])[.!?](?=\s|$)", text, maxsplit=1)[0]
    return said if len(said) <= LONGEST and said.count("“") == said.count("”") else ""


def happenings(village):
    """What has gone well lately, and what hasn't, with whoever it happened to. The latest is first."""
    good, bad, mood = [], [], {i["key"]: i["mood"] for i in words.INCIDENTS}
    ours = village.names["village"]
    for story in village.stories:
        real = story["versions"][0]                                  # what really happened, and not what people are saying
        if real["who"] in village.people and mood[real["key"]]:
            (good if mood[real["key"]] > 0 else bad).append((story["t"], gossip.wording(village.people, real), real["who"]))
    for line in village.chronicle:
        text, who = line["text"], (line["who"] or [""])[0]
        if line["kind"] in ("friendship", "nature", "romance", "arrival", "birth"):
            good.append((line["t"], _first(text), who))
        elif line["kind"] == "feud":
            bad.append((line["t"], _first(text), who))
        elif line["kind"] == "sport" and f"{ours} won" in text:
            good.append((line["t"], f"{ours} won at {'the football' if 'goal' in text or 'penalt' in text else 'the cricket' if 'runs' in text or 'wicket' in text else 'last'}", ""))
    return [_different(village, some) for some in (good, bad)]


def _different(village, some):
    """No two the same, and as many different people as there can be."""
    out, seen, said = [], set(), set()
    for again in (False, True):
        for t, text, who in sorted(some, key=lambda one: (-one[0], one[1])):
            if text and text not in said and (again or not who or who not in seen):
                seen.add(who)
                said.add(text)
                out.append(dict(text=text, who=who if who in village.people else ""))
    return out


def _spot(n):
    """Where a square is: across from the left, and up from the bottom. The rows go backwards and forwards."""
    row, along = divmod(n - 1, SIDE)
    return (SIDE - 1 - along if row % 2 else along), row


def _crosses(a, b):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    (p, q), (r, s) = [tuple(_spot(n) for n in pair) for pair in (a, b)]
    return side(p, q, r) * side(p, q, s) <= 0 and side(r, s, p) * side(r, s, q) <= 0


def layout(dice):
    """Where the ladders and the snakes go, as pairs of squares with the lower one first. The best of a few tries is the one with the fewest tangles."""
    best = None
    for _ in range(60):
        used, pairs = {1, SQUARES}, []
        for n in range(EACH * 2):
            ladder = n < EACH
            while True:
                low, high = dice.randint(2, SQUARES - SIDE), dice.randint(SIDE + 2, SQUARES - 1)
                (x, y), (p, q) = _spot(low), _spot(high)
                if low not in used and high not in used and high - low >= 5 and 1 <= q - y <= (5 if n % EACH == 0 else 3) and abs(p - x) <= 3 and (n % EACH or q - y >= 4):
                    break
            used |= {low, high}
            pairs.append((low, high))
        # A long row of snakes with no way through wouldn't be any fun, and neither would two things on top of each other.
        heads = [high for _, high in pairs[EACH:]]
        tangles = sum(_crosses(a, b) for i, a in enumerate(pairs) for b in pairs[i + 1:]) + 3 * sum(abs(a - b) < 2 for i, a in enumerate(heads) for b in heads[i + 1:])
        if best is None or tangles < best[0]:
            best = tangles, pairs
    return sorted(best[1][:EACH]), sorted(best[1][EACH:])


def here(village):
    """Who would like a game: anybody who's up, and old enough to count."""
    today = village.today()
    able = sorted((p for p in village.living() if not (p.you or p.guest or p.visiting) and p.age(today) >= 5 and p.activity != "asleep"), key=lambda p: int(p.id[1:]))
    random.Random(f"snakes players {village.seed} {village.minute // 1440}").shuffle(able)
    return able[:3]


def page(village):
    dice, today = random.Random(f"snakes {village.seed} {village.minute // 1440}"), village.today()
    ladders, snakes = layout(dice)
    good, bad = happenings(village)
    spare = lambda some: [dict(text=text, who="") for text in some]
    good, bad = (good + spare(GOOD))[:EACH], (bad + spare(BAD))[:EACH]
    dice.shuffle(good)
    dice.shuffle(bad)
    return dict(side=SIDE, squares=SQUARES, ladders=[dict(low=low, high=high, **what) for (low, high), what in zip(ladders, good)], snakes=[dict(low=low, high=high, **what) for (low, high), what in zip(snakes, bad)],
                here=[dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today), way=p.traits[0]) for p in here(village)])
