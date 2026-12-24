"""
The bell tower: six bells, five villagers, and a rope for you.

English bells are not rung in tunes, but in rows. Each row rings every bell once, and
in the next row neighbouring bells change places. The browser keeps the time and
listens to how closely you follow. All this has to do is find five people to ring
the others, and tell you what they thought of it.

The tower uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
OPEN, SHUT = 9 * 60, 21 * 60   # there have been letters
BELLS = 6
WORST = 600                    # thousandths of a second, on average: after that it is just a noise
PIECES = ("rounds", "hunt")


def _why_not(village):
    now = village.minute % DAY
    if not OPEN <= now < SHUT:
        return "the tower is locked until nine in the morning. There have been letters"
    if any(e["place"] == "church" and e["start"] - 20 <= now < e["end"] for e in village.events):
        return "there is something on in the church, and they would hear you"
    return ""


def band(village):
    """Five people for the other ropes: the ones who like it, and then anybody who can be persuaded."""
    dice = random.Random(f"ringers {village.seed} {village.minute // DAY}")
    able = [p for p in village.living() if 12 <= p.age(village.today()) <= 80 and not p.guest and not p.you and not p.visiting]
    dice.shuffle(able)
    able.sort(key=lambda p: p.hobby != "bell-ringing")
    return able[:BELLS - 1]


def _steadiness(person):
    """How far out they usually are, in thousandths of a second, and which way."""
    keen = person.hobby == "bell-ringing"
    lean = sum(words.BELL_LEAN.get(t, 0) for t in person.traits)
    return dict(lean=round(lean * (0.3 if keen else 1)), wobble=9 if keen else 24)


def page(village):
    record = village.bells or {}
    return dict(why=_why_not(village), best=record.get("best", {}), times=record.get("times", 0),
                band=[dict(id=p.id, name=p.name, first=p.first, keen=p.hobby == "bell-ringing", **_steadiness(p)) for p in band(village)])


def rung(village, piece, off):
    """Somebody has finished. `off` is how far out they were on average, in thousandths of a second."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    if piece not in PIECES or type(off) not in (int, float) or not 0 <= off <= WORST:
        raise ValueError("nobody could tell what that was meant to be")
    if not village.bells:
        village.bells = dict(best={}, times=0, told=-1)
    record, off = village.bells, round(off)
    before = record["best"].get(piece)
    record["times"] += 1
    record["best"][piece] = off if before is None else min(before, off)
    level = next(i for i, limit in enumerate(words.BELL_LEVELS) if off <= limit)
    dice = random.Random(f"after {village.seed} {record['times']}")
    ringers = band(village)
    speaker = dice.choice(ringers) if ringers else None
    if piece == "hunt" and level <= 1 and record["told"] != village.minute // DAY:
        record["told"] = village.minute // DAY
        village.tell(dice.choice(words.BELL_NEWS), "village", 4)
    elif level == len(words.BELL_LEVELS) - 1 and record["told"] != village.minute // DAY:
        record["told"] = village.minute // DAY
        village.tell(dice.choice(words.BELL_COMPLAINTS), "village", 4)
    return dict(off=off, best=before is None or off < before, said=words.BELL_SAID[level], speaker=dict(id=speaker.id, name=speaker.name) if speaker else None,
                quote=dice.choice(words.BELL_QUOTES[level]))
