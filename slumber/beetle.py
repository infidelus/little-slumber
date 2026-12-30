"""A beetle drive, at the village hall.

Everybody throws dice, and draws a beetle a piece at a time, and whoever finishes first shouts. There are four to a
table, and three rounds. The dice are thrown on the page (see web/beetle.js). All that is kept here is how you got on,
and whoever was at the table remembers that you came.
"""

import random

from . import resident

DAY = 1440
TABLE, ROUNDS, WHOLE = 4, 3, 13             # how many can sit down, how many beetles each, and what a finished one is worth
PRIZES = ["a tin of peaches", "a box of handkerchiefs", "some bath salts", "a tea towel with Whitby on it", "half a dozen eggs", "a candle that smells of beetroot", "a packet of seeds, but nobody knows what",
          "a jar of piccalilli", "a very small torch"]


def _book(village):
    return {"played": 0, "won": 0, "best": 0, "told": -1, **(village.beetle or {})}


def tally(village):
    book = _book(village)
    return book["won"], book["played"]


def _prize(village):
    return random.Random(f"beetle prize {village.seed} {village.minute // DAY}").choice(PRIZES)


def here(village):
    """Who would come: anybody who is up, and old enough to hold a pencil."""
    today = village.today()
    able = sorted((p for p in village.living() if not (p.you or p.guest or p.visiting) and p.age(today) >= 5 and p.activity != "asleep"), key=lambda p: int(p.id[1:]))
    random.Random(f"beetle {village.seed} {village.minute // DAY}").shuffle(able)
    return able[:TABLE - 1]


def page(village):
    book, today = _book(village), village.today()
    return dict(played=book["played"], won=book["won"], best=book["best"], prize=_prize(village), rounds=ROUNDS, whole=WHOLE,
                here=[dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(today), way=p.traits[0]) for p in here(village)])


def finish(village, people, who, scores):
    """How it went. The people come first, then whoever else was at the table, and the scores are in the same order."""
    if type(people) is not int or not 1 <= people <= TABLE or not isinstance(who, list) or not isinstance(scores, list) or len(scores) != people + len(who) or not 2 <= len(scores) <= TABLE:
        raise ValueError("that does not add up")
    if any(type(n) is not int or not 0 <= n <= ROUNDS * WHOLE for n in scores) or len(set(map(str, who))) != len(who) or not all(isinstance(i, str) and i in village.people for i in who):
        raise ValueError("that does not add up")
    book, best = _book(village), max(scores)
    first = scores.index(best)
    joint = scores.count(best) > 1
    winner = village.people[who[first - people]] if first >= people else None
    day = village.minute // DAY
    if winner and not joint:
        winner.mood += 6
    for i in who:
        resident.noticed(village, village.people[i], 3, "{me} drew a beetle, and it was the best part of the evening")
    told = book["told"]
    if told != day and who:
        me = resident.you(village)
        name = winner.name if winner else me.name if me and people == 1 else "somebody who’d only come to watch"
        village.tell(f"There was a beetle drive at the hall. {'Two people had the same score, and shared' if joint else name + ' won, and took home'} {_prize(village)}.", "village", 4, [village.people[i] for i in who])
        told = day
    village.beetle = dict(played=book["played"] + 1, won=book["won"] + (first < people and not joint), best=max(book["best"], *scores[:people]), told=told)
    if joint:
        return f"It’s a draw. You’ll have to share {_prize(village)}."
    return f"{winner.first} has won, and gets {_prize(village)}." if winner else f"You’ve won {_prize(village)}." if people == 1 else f"Somebody’s won {_prize(village)}, and it’s one of you."
