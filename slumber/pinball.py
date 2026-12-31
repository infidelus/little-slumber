"""Quiet Please: the pinball table in the village hall.

It's three in the morning, and five people who live here are trying to get some sleep. They really do live here, and it's a different five each day.
Everything that the ball does is worked out in the browser (see web/pinball.js). This is who's in bed, what they say when they've been woken up,
and the scores that are written on the wall above it.
"""
import random

from . import resident

BEDS = 5
MOST = 9_999_990
ON_THE_WALL = 7
# What somebody says when they've been hit by a ball bearing at three in the morning.
SAYS = {"chatty": "While you’re here,", "nosy": "Who’s that? Who’s with you?", "kind": "Are you all right, love? Mind the step.", "grumpy": "I know where you live.", "shy": "Sorry. Was I snoring?", "proud": "Nobody’s to see me in this hat.",
        "dreamy": "Is it the ducks again?", "tidy": "Wipe your feet. Wipe your ball.", "daring": "Is it a burglar? Can I come?", "honest": "I wasn’t asleep. I was, really.", "early": "Is it five already? Lovely.", "nightowl": "I was up. I’ll put the kettle on."}
BEATEN = {"chatty": "{first} has told everybody, including how it was done.", "nosy": "{first} wants to know whether anybody was watching.", "kind": "{first} is very pleased for you.", "grumpy": "{first} says that the table leans.", "shy": "{first} hopes that you didn’t mind there being a score to beat.",
          "proud": "{first} has gone to get some change.", "dreamy": "{first} hadn’t noticed.", "tidy": "{first} has rubbed out the old one, and written the new one in straighter.", "daring": "{first} says to do it with one hand.", "honest": "{first} says that it was a lucky score to begin with.",
          "early": "{first} will be here when they open the hall.", "nightowl": "{first} will have it back by midnight."}


def _book(village):
    return dict(dict(best=0, games=0, last=0, lanes=0), **(village.pinball or {}))


def in_bed(village):
    """Whose turn it is not to get any sleep."""
    today = village.today()
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.you or p.guest or p.visiting or p.dog) and p.age(today) > 5]
    return random.Random(f"in bed {village.seed} {today}").sample(folk, min(BEDS, len(folk)))


def wall(village):
    """Everybody's best, and yours among them. Whoever is young, daring or up all night has had more practice."""
    today, rows = village.today(), []
    for p in village.living():
        if p.you or p.guest or p.visiting or p.dog or not 8 <= p.age(today) <= 85:
            continue
        dice = random.Random(f"pinball {village.seed} {p.id}")
        knack = 1 + .7 * ("daring" in p.traits) + .8 * ("nightowl" in p.traits) + .5 * ("early" in p.traits) - .3 * ("dreamy" in p.traits) + .5 * (p.age(today) < 30)
        rows.append(dict(id=p.id, name=p.name, you=False, score=int(knack * 3000 * 2.2 ** dice.uniform(-1, 1.6)) * 10, way=p.traits[0] if p.traits else "kind"))
    rows.sort(key=lambda r: (-r["score"], int(r["id"][1:])))
    return rows[:ON_THE_WALL]


def play(village, points, lanes):
    """A game is over, and this is what you got."""
    if not (isinstance(points, int) and not isinstance(points, bool) and 0 <= points <= MOST and points % 10 == 0):
        raise ValueError("nobody could read the score")
    if not (isinstance(lanes, int) and not isinstance(lanes, bool) and 0 <= lanes <= 99):
        raise ValueError("nobody could read the score")
    book, others = _book(village), wall(village)
    past = [r for r in others if book["best"] < r["score"] <= points]
    said = "That’s your first go. It’s on the wall." if not book["games"] else f"That’s your best. It was {book['best']:,} before." if points > book["best"] else ""
    if past:
        top = past[0]
        said = f"You’ve beaten {top['name']}. " + BEATEN[top["way"]].format(first=top["name"].split()[0])
        if top is others[0]:
            said = f"You’re top of the wall. {top['name']} was, until just now. " + BEATEN[top["way"]].format(first=top["name"].split()[0])
    top_already = bool(others) and book["best"] >= others[0]["score"]
    book.update(best=max(book["best"], points), games=book["games"] + 1, last=points, lanes=book["lanes"] + lanes)
    village.pinball = book
    if others and points >= others[0]["score"] and not top_already and village.you:
        me = resident.you(village)
        village.tell(f"{me.name} has got {points:,} on the pinball table in the hall, and it’s been written on the wall. {others[0]['name']} used to be at the top.", "village", 3, [me, village.people[others[0]["id"]]])
    return said


def page(village):
    book, others = _book(village), wall(village)
    rows = [{k: r[k] for k in ("id", "name", "you", "score")} for r in others]
    if book["games"]:
        rows.append(dict(id=resident.you(village).id if village.you else "", name="You", you=True, score=book["best"]))
        rows.sort(key=lambda r: (-r["score"], not r["you"]))
    return dict(beds=[dict(id=p.id, name=p.name, first=p.first, says=SAYS[p.traits[0]] if p.traits else SAYS["kind"]) for p in in_bed(village)], wall=rows, best=book["best"], games=book["games"], star=tally(village)[1])


def tally(village):
    book, others = _book(village), wall(village)
    return book["best"], bool(book["games"] and others and book["best"] >= others[0]["score"])
