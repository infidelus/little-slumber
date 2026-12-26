"""
Autumn leaves.

They come down in October and November, most of them in the first week of November. The gardener sweeps
them into heaps on weekdays, the children jump in the heaps, and on a windy day it all has to be done again.

You can have a go with the broom. The sweeping is done in the browser. This looks after the record, and
what is in the heap when you have finished, which now and then is a hedgehog.
"""
import random
from datetime import date

DAY = 1440
FIRST, PEAK, LAST = (10, 4), (11, 4), (12, 8)
WINDY = ("wind", "storm")
JUMPING = "jumping in the leaves"
GOOD = 95                      # out of a hundred

SWEPT = [(95, ["Not one left, to speak of. The gardener has gone very quiet.", "That is the tidiest that it has been since the trees were planted."]), (75, ["That’s most of them. The rest are thinking about it.", "Very nearly. A few have gone next door."]),
         (45, ["About half. The other half has a good view of it.", "It is certainly a heap. There are also some leaves."]), (0, ["The wind has done more than you have.", "It’s about the same as before, but in a different order."])]
HEDGEHOG = ["There is a hedgehog in it, fast asleep. It wakes up, sighs, and goes to find a heap with a door.", "Two eyes, a nose, and a lot of prickles. It gives you a look, and walks off to find a heap with a better class of person.",
            "There was one. It has gone under the shed, with some of the leaves, and it isn’t giving them back."]
NOBODY = ["You have a good look. There is nobody in there except leaves.", "No hedgehogs. There is half a biscuit, and the other glove.", "There is nobody at home. You can jump in it with a clear conscience."]
JUMPED = ["Leaves everywhere. It was worth it.", "It is much deeper than it looks. You’ll be finding leaves until March.", "That will all have to be swept up again. Somebody ought to do something about it."]
SHARED = ["There was a hedgehog in there already. Neither of you was hurt, and only one of you said anything.", "“Ow,” says the heap. A hedgehog comes out of the far side of it, looking for the manager."]
NEWS = ["{you} swept the green so well that people have been out to look at it.", "{you} has swept up all of the leaves on the green. The trees have been asked not to do it again."]


def season(village):
    """How much is on the ground and coming down: from 0 to 1, or 0 for the rest of the year."""
    today = village.today()
    first, peak, last = (date(today.year, *d) for d in (FIRST, PEAK, LAST))
    if not first <= today <= last:
        return 0
    if today <= peak:
        return round(.15 + .85 * (today - first).days / (peak - first).days, 2)
    return round(.1 + .9 * (last - today).days / (last - peak).days, 2)


def _swept(village):
    """How big the heaps are. They are made on weekdays, between nine and three, and the wind has them."""
    today, now = village.today(), village.minute % DAY
    if not season(village) or village.sky() in WINDY or village.weather["am"] in WINDY or village.weather["snow"]:
        return 0
    done = max(0, min(1, (now - 9 * 60) / 360))
    if today.weekday() == 0:                                         # nobody has touched it since Friday
        return max(.35 if now < 9 * 60 else 0, done)
    return max(done, .7) if today.weekday() < 5 else .7


def _spots(village):
    """Where the heaps go: three places on the green, out of the way of the pond."""
    rows, green, pond = village.map.rows(), village.map.places["green"], village.map.places["pond"]
    dice, reachable = random.Random(f"heaps {village.seed}"), village.map.directions_to(village.map.places["pub"]["door"])
    grass = [(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile == "g" and (x, y) in reachable and abs(x - green["x"]) + abs(y - green["y"]) < 11 and abs(x - pond["x"]) + abs(y - pond["y"]) > 5]
    dice.shuffle(grass)
    found = []
    for spot in grass:
        if len(found) < 3 and all(abs(spot[0] - x) + abs(spot[1] - y) > 5 for x, y in found):
            found.append(spot)
    return found


def on_the_map(village):
    much = season(village)
    if not much:
        return None
    size = round(_swept(village) * (.55 + .45 * much), 2)
    return dict(much=much, heaps=[[x, y, size] for x, y in _spots(village)] if size > .1 else [], windy=village.sky() in WINDY)


def tempting(village, p):
    """There is a heap of leaves, and nobody is looking."""
    age = p.age(village.today())
    if not 4 <= age < 100 or village.is_dark() or _swept(village) < .5 or village.sky() not in ("clear", "cloud"):
        return []
    return [(10 if age < 12 else 3 if age < 16 else .8 if set(p.traits) & {"daring", "dreamy"} else 0, "green", JUMPING)]


def join(village, p, doing):
    if doing != JUMPING:
        return
    spots, busy = _spots(village), [tuple(q.spot) for q in village.living() if q is not p and q.activity == JUMPING]
    if not spots:
        return
    if p.place == "green":
        p.place, p.going = "", "green"
    p.spot = list(min(spots, key=lambda s: (busy.count(s), s)))
    p.until = min(p.until, village.minute + 30)


# -- your go with the broom -------------------------------------------------------------------
def _book(village):
    return dict(village.broom or dict(goes=0, best=0, looked=0, met=0, star=False, heap=None, told=-99))


def page(village):
    book = _book(village)
    heap = book["heap"]
    return dict(open=bool(season(village)), goes=book["goes"], best=book["best"], met=book["met"], star=book["star"], good=GOOD,
                heap=dict(swept=heap["swept"], looked=heap["looked"]) if heap else None, windy=village.sky() in WINDY)


def finish(village, swept):
    """The light has gone, and this much of it is in the heap."""
    if not season(village):
        raise ValueError("there aren’t any leaves on the ground")
    if type(swept) is not int or not 0 <= swept <= 100:
        raise ValueError("somebody has lost count of the leaves")
    book, day = _book(village), village.minute // DAY
    dice = random.Random(f"broom {village.seed} {book['goes']}")
    record = swept > book["best"] and book["goes"] > 0
    book.update(goes=book["goes"] + 1, best=max(book["best"], swept), heap=dict(swept=swept, looked=False, hog=dice.random() < .4) if swept >= 30 else None)
    if swept >= GOOD and day - book["told"] >= 5:
        book["told"] = day
        you = village.people[village.you["id"]] if village.you else None
        village.tell(dice.choice(NEWS).format(you=you.name if you else "Somebody"), "village", 4, [you] if you else [])
    village.broom = book
    return dict(page(village), said=dice.choice(next(lines for least, lines in SWEPT if swept >= least)), record=record)


def heap(village, what):
    """Look in it, or jump in it. It is better to do them in that order."""
    book = _book(village)
    now = book["heap"]
    if not now:
        raise ValueError("there isn’t a heap")
    dice, now, met = random.Random(f"heap {village.seed} {book['goes']} {what}"), dict(now), now["hog"]
    if what == "look":
        if now["looked"]:
            raise ValueError("you have looked")
        book["looked"] += 1
        said = dice.choice(HEDGEHOG if met else NOBODY)
        now.update(looked=True, hog=False)
        book["heap"], book["star"] = now, book["star"] or now["swept"] >= GOOD
    else:
        said = dice.choice(SHARED if met else JUMPED)
        book["heap"] = None
    book["met"] += met
    village.broom = book
    return dict(page(village), said=said, hedgehog=met)
