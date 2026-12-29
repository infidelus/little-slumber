"""
The auction, in the village hall. Eight lots, and you've got twenty pounds.

The auctioneer never tells a lie. A thing that's "honest" has got a hole in it, and a thing
that "would suit an enthusiast" doesn't work, and it's always the same words for the same
trouble, so anybody who listens will soon know more than they're meant to. (There's a list of
what they all mean in the hints, for people who'd sooner just be told.)

There are three others bidding. Two of them live here, and believe what they're told, and
each has a weakness for one sort of thing. The third is a dealer, who doesn't believe a word,
and who always knows what a thing's worth. Nobody has more money than you.

Only what you did is kept. Everything else is worked out from that, and comes out the same
every time.
"""
import random
from functools import lru_cache

LOTS, PURSE, STAR = 8, 20, 12
SORTS = {"china": "china", "clock": "anything that ticks", "picture": "pictures", "music": "anything with a tune in it", "metal": "brass and copper", "curio": "anything peculiar"}
# What it is, what sort of thing it is, and what a good one is worth, in pounds. These numbers are kept, so new ones go at the end.
THINGS = [
    ("teapot", "a", "teapot", "china", 4), ("dog", "a", "china dog", "china", 6), ("jug", "a", "blue jug", "china", 3), ("clock", "a", "mantel clock", "clock", 7), ("cuckoo", "a", "cuckoo clock", "clock", 6), ("watch", "a", "pocket watch", "clock", 5),
    ("ship", "a", "painting of a ship", "picture", 7), ("cow", "a", "painting of a cow", "picture", 4), ("aunt", "a", "portrait of somebody’s aunt", "picture", 5), ("concertina", "a", "concertina", "music", 6), ("gramophone", "a", "gramophone", "music", 8), ("banjo", "a", "banjo", "music", 4),
    ("kettle", "a", "copper kettle", "metal", 5), ("lamp", "a", "brass lamp", "metal", 6), ("bell", "a", "brass bell", "metal", 3), ("pike", "a", "stuffed pike", "curio", 5), ("globe", "a", "globe", "curio", 7), ("foot", "an", "umbrella stand like a boot", "curio", 4),
]
# What the auctioneer says, how many times over it's really worth it, and what was the matter with it.
SAYS = {
    "enthusiast": ("“{A}, that would suit an enthusiast.”", 0, "It’s never worked, and it’s come to bits on the way out of the door."),
    "honest": ("“An honest {x}.”", .5, "There’s a hole in it. There’s another hole where somebody mended the first one."),
    "age": ("“{A}, of some age.”", .5, "The age is eleven months."),
    "loved": ("“{A}, much loved.”", .5, "It’s been mended with porridge."),
    "order": ("“{A}, in good order.”", 1, "It’s just what it looks like."),
    "seen": ("“{A}, as you see it.”", 1, "There’s nothing wrong with it at all."),
    "mark": ("“{A}. There’s a mark on it that we can’t make out.”", 2, "It’s a very good mark. There’s a chapter about it."),
    "cupboard": ("“{A}, from the back of a cupboard.”", 2, "Nobody’s touched it for ninety years, and it’s perfect."),
    "bank": ("“{A}. It was in the bank, and we don’t know why.”", 3, "There was a reason. A museum has written to you twice."),
}
DEALER = "The dealer"


def worth(thing, said):
    return int(THINGS[thing][4] * SAYS[said][1] + .5)


@lru_cache(maxsize=64)
def _plan(seed, go):
    """The lots, and how high each of the others will go for each of them. The two from the village are 0 and 1, and the dealer is 2."""
    dice = random.Random(f"auction {seed} {go}")
    said = ["enthusiast"] + dice.sample(["honest", "age", "loved"], 2) + dice.sample(["order", "seen"], 2) + ["mark", "cupboard", "bank"]
    dice.shuffle(said)
    lots = list(zip(dice.sample(range(len(THINGS)), LOTS), said))
    likes = dice.sample(sorted({THINGS[thing][3] for thing, _ in lots}), 2)
    limits = []
    for thing, words in lots:
        guide = THINGS[thing][4]
        high = [max(1, int(guide * dice.uniform(1.2, 1.7) if THINGS[thing][3] == fond else guide * dice.uniform(.4, .95))) for fond in likes]
        limits.append(high + [int(worth(thing, words) * dice.uniform(.45, .7))])
    return lots, likes, limits


def _sell(seed, go, moves):
    """Go through the sale so far. "b" is a bid of yours, and "p" is sitting on your hands until that lot has gone."""
    lots, _, limits = _plan(seed, go)
    purses, sold, lot, price, holder, log = [PURSE] * 4, [], 0, 0, None, []              # you are number 3
    dice = random.Random(f"bids {seed} {go}")

    def others():
        return [n for n in range(3) if n != holder and min(limits[lot][n], purses[n]) > price]

    for move in moves:
        if move == "b":
            price, holder = price + 1, 3
            log.append((3, price))
            keen = others()
            if keen:
                price, holder = price + 1, dice.choice(keen)
                log.append((holder, price))
                continue
        else:
            while others():
                price, holder = price + 1, dice.choice(others())
                log.append((holder, price))
        if holder is not None:
            purses[holder] -= price
        sold.append(dict(lot=lot, to=holder, price=price, log=log))
        lot, price, holder, log = lot + 1, 0, None, []
    return dict(lot=lot, price=price, holder=holder, log=log, purses=purses, sold=sold)


def _book(village):
    return dict(dict(sales=0, best=None, star=False, home=[], now=None), **(village.auction or {}))


def _finished(village, now):
    return _sell(village.seed, now["go"], now["moves"])["lot"] >= LOTS


def _mine(village, now):
    """What you came away with, and how much better off you are for it."""
    lots = _plan(village.seed, now["go"])[0]
    got = [one for one in _sell(village.seed, now["go"], now["moves"])["sold"] if one["to"] == 3]
    return [THINGS[lots[one["lot"]][0]] for one in got], sum(worth(*lots[one["lot"]]) - one["price"] for one in got)


def start(village):
    book = _book(village)
    if book["now"] and not _finished(village, book["now"]):
        raise ValueError("there’s one going on already")
    go = book["sales"]
    people = [p for p in village.living() if not p.you and not p.guest and not p.visiting and village.is_adult(p)]
    if len(people) < 2:
        raise ValueError("there’s nobody to bid against")
    pair = random.Random(f"bidders {village.seed} {go}").sample(people, 2)
    village.auction = dict(book, sales=go + 1, now=dict(go=go, moves="", who=[[p.id, p.first] for p in pair]))
    return ""


def bid(village, turn, how):
    """Put your hand up, or don't. The turn is how many times you've been asked, so that pressing it twice only counts once."""
    book = _book(village)
    now = book["now"]
    if not now or _finished(village, now):
        raise ValueError("it’s all been sold")
    if type(turn) is not int or turn != len(now["moves"]) or type(how) is not str or how not in ("b", "p"):
        raise ValueError("the auctioneer didn’t catch that")
    here = _sell(village.seed, now["go"], now["moves"])
    if how == "b" and here["price"] + 1 > here["purses"][3]:
        raise ValueError("you haven’t got enough")
    now = dict(now, moves=now["moves"] + how)
    book["now"] = now
    if _finished(village, now):
        things, profit = _mine(village, now)
        book["home"] = ([f"{a} {name}" for _, a, name, _, _ in things] + book["home"])[:12]
        if things:
            book["best"] = profit if book["best"] is None else max(profit, book["best"])
        if profit >= STAR and not book["star"]:
            book["star"] = True
            village.tell(f"Somebody has come away from the auction £{profit} better off. The dealer from Upper Muttering has asked for a cup of tea, and a sit down.", "village", 3, [])
    village.auction = book
    return ""


def tally(village):
    book = _book(village)
    return book["sales"] - bool(book["now"] and not _finished(village, book["now"])), book["star"]


def page(village):
    book, now = _book(village), None
    if book["now"]:
        saved = book["now"]
        go, moves = saved["go"], saved["moves"]
        lots, likes, limits = _plan(village.seed, go)
        here = _sell(village.seed, go, moves)
        names = [name for _, name in saved["who"]] + [DEALER, "You"]

        def called(thing):
            return dict(key=THINGS[thing][0], name=f"{THINGS[thing][1]} {THINGS[thing][2]}", good=THINGS[thing][4])

        sold = [dict(called(lots[one["lot"]][0]), to=None if one["to"] is None else names[one["to"]], yours=one["to"] == 3, price=one["price"], worth=worth(*lots[one["lot"]]), truth=SAYS[lots[one["lot"]][1]][2], log=[[names[n], price] for n, price in one["log"]]) for one in here["sold"]]
        now = dict(go=go, turn=len(moves), lots=LOTS, over=here["lot"] >= LOTS, purse=here["purses"][3], sold=sold, profit=_mine(village, saved)[1],
                   others=[dict(id=who, name=name, fond=SORTS[fond], purse=here["purses"][n]) for n, ((who, name), fond) in enumerate(zip(saved["who"], likes))] + [dict(id=None, name=DEALER, fond=None, purse=here["purses"][2])])
        if not now["over"]:
            lot, (thing, said) = here["lot"], lots[here["lot"]]
            _, a, name, _, _ = THINGS[thing]
            holder, manner = here["holder"], ""
            if holder is not None and holder != 3:
                left = min(limits[lot][holder], here["purses"][holder]) - here["price"]
                manner = f"{names[holder]} " + ("is looking at the ceiling." if left < 1 else "has started to fidget." if left < 3 else "looks very comfortable.")
            now.update(lot=lot, thing=called(thing), said=SAYS[said][0].format(A=f"{a} {name}".capitalize(), x=name), price=here["price"], holder=None if holder is None else names[holder], manner=manner, seat=holder,
                       log=[[names[n], price] for n, price in here["log"]], coming=[called(thing) for thing, _ in lots[lot + 1:]])
    # The words, and what they come to, for the hints.
    words = [["It’s worth nothing", ["would suit an enthusiast"]], ["It’s worth half", ["honest", "of some age", "much loved"]], ["It’s what it looks like", ["in good order", "as you see it"]], ["It’s worth double", ["a mark that they can’t make out", "from the back of a cupboard"]], ["It’s worth three times as much", ["it was in the bank"]]]
    return dict(now=now, sales=tally(village)[0], best=book["best"], star=book["star"], home=book["home"], purse=PURSE, aim=STAR, words=words)
