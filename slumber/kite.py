"""
Flying a kite from the green.

It wants to be light, and dry, and blowing a bit. You have ninety seconds to put the kite
through seven clouds, and there is only one thing that you can do, which is to pull the
string or not to. Pull in a gust and the string breaks, and then the kite comes down on
somebody's roof, and you don't get it back until the morning.

The flying is done in the browser (see web/kite.js), since it has to be thought about sixty
times a second. This decides how hard it is blowing, and remembers how you got on. It uses
dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
CLOUDS, LIMIT = 7, 90                       # how many there are, and how many seconds you have
WINDS = {"gentle": (.52, .7, "There is just enough wind"), "breezy": (.6, .9, "There is a good breeze"), "windy": (.68, 1.2, "It is blowing hard, and somebody’s hat has gone past")}
FLYABLE = ("clear", "cloud", "wind")
SHAPES, COLOURS = 3, 6                      # which are in kite.js
PLAIN = [0, 0, 3]
FLYERS = 4                                  # how many other people bring one, when it really blows

ALL = ["All seven of them. It has come down wet, and very pleased with itself.", "Seven. The last cloud has gone off to tell the others.", "All seven! A small boy has asked for your autograph, and then for the kite."]
MOST = ["{n} clouds. The others are saying that you missed.", "{n}. It is starting to know its way about up there.", "{n} clouds, and one seagull, who doesn’t count."]
SOME = ["{n}. The kite would like it to be known that it was the string.", "{n}. There is a good deal of sky, when you look at it.", "{n}. It did look nice, though."]
NONE = ["No clouds at all. It has had a very good look at the grass.", "None. Even so, it was outdoors, and so were you."]
SNAPPED = ["The string has gone. So has the kite. It was last seen over {place}, and going down.", "Snap. It went up very fast, turned over twice, and came down on {place}.", "That was the string. Everybody on the green is looking at {place}, and then at you."]
FOUND = ["{who} fetched it down with a broom.", "{who} thought that it was a bat, and has apologised to it.", "{who} has brought it back, with a new tail, made of ties.", "{who} got it down at breakfast time, in a dressing gown.", "{who} has brought it back, and wants to know if you’ve thought of gardening."]
TOLD_ALL = ["{who} flew a kite through seven clouds on the green, and then did it again for people who had been looking the other way.", "{who} put a kite through every cloud over the green. The clouds have not commented."]
TOLD_LOST = ["A kite belonging to {who} has come down on the roof of {place}. It is not thought to be hurt.", "There is a kite on {place}. It is {who}’s, and it was the string’s fault."]


def _why_not(village):
    sky = village.sky()
    if village.is_dark():
        return "it is dark, and you would only have the string to go on"
    if sky == "storm":
        return "there is thunder about, and everybody knows what happens next"
    if sky not in FLYABLE:
        return {"fog": "it is foggy. You could fly it, but nobody would believe you"}.get(sky, "it is too wet. The kite has said so")
    return ""


def is_open(village):
    return not _why_not(village) and not lost(village)


def wind(village):
    """How hard it is blowing, in a word."""
    if village.sky() == "wind":
        return "windy"
    return random.Random(f"wind {village.seed} {village.minute // DAY}").choice(["gentle", "breezy"])


def _book(village):
    return village.kite or dict(day=-1, goes=0, best=0, flown=0, record=0, look=list(PLAIN), lost=None, told=-99)


def lost(village):
    """Whose roof it is on, until the morning."""
    gone = _book(village)["lost"]
    return gone if gone and gone["day"] == village.minute // DAY else None


def paint(village, look):
    """What shape it is, and what two colours."""
    if type(look) is not list or len(look) != 3 or not all(type(n) is int for n in look) or not (0 <= look[0] < SHAPES and 0 <= look[1] < COLOURS and 0 <= look[2] < COLOURS):
        raise ValueError("nobody makes one like that")
    village.kite = dict(_book(village), look=look)
    return ""


def finish(village, clouds, snapped):
    """What the browser says happened."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    if lost(village):
        raise ValueError("it is still on the roof")
    if type(clouds) is not int or not 0 <= clouds <= CLOUDS or type(snapped) is not bool or snapped and clouds == CLOUDS:
        raise ValueError("somebody has lost count")
    day, book = village.minute // DAY, _book(village)
    if book["day"] != day:
        book = dict(book, day=day, goes=0, best=0)
    dice = random.Random(f"kite {village.seed} {day} {book['goes']}")
    you = village.people.get(village.you["id"]) if village.you else None
    who, told, gone = you.name if you else "a visitor", book["told"], None
    if snapped:
        at = dice.choice(sorted(k for k, p in village.map.places.items() if p["w"] and not (you and k == you.home)))
        near = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.you and not p.guest]
        near = [p for p in near if at == p.home or p.job and at == village.workplace(p)] or near
        gone = dict(day=day, place=at, who=dice.choice(near).id if near else "", n=dice.randrange(len(FOUND)))
        name = village.place_name(at)
        said = dice.choice(SNAPPED).format(place=name)
        lines, news = TOLD_LOST, dict(who=who, place=name)
    else:
        said = dice.choice(ALL if clouds == CLOUDS else MOST if clouds > 3 else SOME if clouds else NONE).format(n=words.NUMBERS[clouds].capitalize())
        lines, news = TOLD_ALL if clouds == CLOUDS else [], dict(who=who)
    if lines and day - told >= 5:
        told, text = day, dice.choice(lines).format(**news)
        village.tell(text[0].upper() + text[1:], "village", 4, [you] if you else [])
    record = clouds > book["record"]
    village.kite = dict(book, goes=book["goes"] + 1, flown=book["flown"] + 1, best=max(book["best"], clouds), record=max(book["record"], clouds), told=told, lost=gone or book["lost"])
    return dict(said=said, record=record and book["flown"] > 0)


def on_the_map(village):
    """Yours, if it is on a roof, and anybody on the green who has brought their own."""
    gone, flying = lost(village), []
    if village.sky() == "wind" and not village.is_dark():
        today = village.today()
        keen = [p for p in village.living() if p.place == "green" and p.activity != "in town, on the bus" and (5 <= p.age(today) < 15 or set(p.traits) & {"daring", "dreamy", "kind"} and p.age(today) >= 15)]
        flying = [p.id for p in sorted(keen, key=lambda p: (p.age(today), p.id))[:FLYERS]]
    return dict(roof=gone["place"] if gone else "", look=_book(village)["look"] if gone else None, flying=flying)


def page(village):
    book, gone, day = _book(village), lost(village), village.minute // DAY
    speed, gusty, says = WINDS[wind(village)]
    today, back = book["day"] == day, book["lost"]
    found = ""
    if back and not gone and day - back["day"] <= 3 and village.people.get(back["who"]):
        found = FOUND[back["n"]].format(who=village.people[back["who"]].name)
    return dict(why=_why_not(village), wind=speed, gusty=gusty, says=says, clouds=CLOUDS, limit=LIMIT, look=book["look"], record=book["record"], flown=book["flown"], goes=book["goes"] if today else 0,
                best=book["best"] if today else 0, roof=village.place_name(gone["place"]) if gone else "", found=found, sky=village.sky())
