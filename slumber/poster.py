"""
The travel poster, of the sort that used to be up in railway stations.

You choose the view, the light, the sky, whatever is standing at the front, and the words. It
is pinned up at the bus stop, and at the next village's as well, and after a day or two people
start to come and see whether it's true. All of the drawing is done in web/poster.js.
"""
import random

from . import resident
from .villagesign import SPELLING

DAY = 1440
# What there is to choose from. The last thing in a view, or a front, is what somebody will say about it.
VIEWS = {
    "church": ("The church on its hill", "“There isn’t a hill. There’s a slope.”"), "pond": ("The duck pond", "“You can see my house in it. Twice.”"),
    "bridge": ("The bridge", "“They’ve left out the man who’s always leaning on it.”"), "locks": ("The canal", "“That boat’s been stuck there since Tuesday.”"),
    "pub": ("The pub", "“I could walk straight into that. I might.”"), "green": ("Cricket on the green", "“He’s out. You can see it from here.”"),
    "wood": ("Snoring Wood", "“It’s never that tidy.”"), "fields": ("The fields, and the bus", "“The bus is on time. It’s very well observed, apart from that.”"),
}
LIGHTS = {"summer": "High summer", "morning": "First thing", "harvest": "Harvest time", "evening": "A fine evening", "moonlight": "By moonlight", "snow": "In the snow"}
SKIES = {"clear": "Nothing", "rays": "Sunbeams", "clouds": "Clouds", "birds": "Birds", "balloon": "A balloon", "kite": "A kite"}
FRONTS = {
    "nothing": ("Nothing", "“It’s nice to have a bit of room at the front.”"), "cat": ("A cat on a wall", "“That’s my wall. It’s not my cat.”"), "ducks": ("Four ducks", "“I make it seven. Three of them are behind the other one.”"),
    "picnic": ("A picnic", "“Somebody’s left their sandwiches.”"), "bicycle": ("A bicycle", "“That’s my bicycle. I’ve been looking for that.”"), "sheep": ("A sheep", "“It’s looking at me. I’ve moved, and it’s still looking at me.”"),
    "walker": ("Somebody with a dog", "“Who’s that? I know the dog.”"), "bench": ("Two people on a bench", "“They haven’t said a word to each other. It’s lovely.”"), "marrow": ("The marrow", "“It was bigger than that. It was bigger than the bus.”"),
}
STYLES = {"lines": "Two lines", "wave": "A curve", "frame": "A frame"}
WORDS = ["It’s quieter than it looks", "Come for the ducks", "There’s no hurry", "Nobody will ask why", "You can lean on it", "It hasn’t changed", "Bring a coat", "There’s a bench", "You’ll wish you’d brought cake", "See it before the bus goes"]
FEET = ["", "By the number 12, on weekdays", "Ask the driver", "Teas", "Shut on Wednesdays", "Dogs welcome, people considered", "Third turning after the cow"]
LONGEST, SPARE = 34, 8                      # letters in the words, and how many old ones are kept

LIKES = ["“I’d go there.” “You live there.”", "“It’s come out better than the real one.”", "“Can I have it when it comes down?”", "“It makes you want to go away, so that you can come back.”", "“That’d look very well in the hall.”"]
MOANS = ["“They’ll all want to come now.”", "“I’m not in it.”", "“It never looks like that when I’m out in it.”", "“How much did that cost?”", "“You can’t get there from the bus stop.” It’s at the bus stop."]
# Who has come because of it. How many days it has been up, and then what is happening.
CAME = [
    (2, "One person has come because of it. They were looking for somewhere else, but they’ve stayed for lunch."), (4, "Three people have come because of it. One of them has asked where the poster was painted from, and has gone to stand there."),
    (8, "Seven people have come because of it. Two of them have bought the same postcard of a donkey."), (15, "Twelve people have come because of it, and one of them wants to know whether anything is for sale."),
    (30, "Thirty-one people have come because of it. Most of them were on the same coach, and it was lost."), (60, "Fifty-eight people have come because of it. There’s been a meeting about whether that’s too many."),
]


def _tidy(design):
    """Only what there is to choose from: nobody is taking a browser's word for it."""
    if type(design) is not dict:
        raise ValueError("that isn’t a poster")
    found = {}
    for part, choices in (("view", VIEWS), ("light", LIGHTS), ("sky", SKIES), ("front", FRONTS), ("style", STYLES), ("foot", FEET)):
        if type(design.get(part)) is not str or design[part] not in choices:
            raise ValueError("there isn’t one of those to choose")
        found[part] = design[part]
    words = design.get("words")
    if type(words) is not str or len(words) > 200:
        raise ValueError("nobody could read that from a train")
    words = " ".join(words.split())
    if len(words) > LONGEST:
        raise ValueError(f"it has to be read from a train, so it can’t be more than {LONGEST} letters long")
    if not all(letter.isalnum() or letter in SPELLING for letter in words):
        raise ValueError("the printer hasn’t got any of those")
    return dict(found, words=words)


def _remarks(village, design, number):
    dice = random.Random(f"poster {village.seed} {number}")
    people = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting]
    said = [dice.choice((VIEWS[design["view"]], FRONTS[design["front"]]))[1], dice.choice(LIKES), dice.choice(MOANS)]
    return [[p.id, p.name, text] for p, text in zip(dice.sample(people, min(3, len(people))), said)]


def put_up(village, design):
    design = _tidy(design)
    book = village.poster or dict(number=0, up=None, old=[], since=0, said=[], told=-99)
    if design == book["up"]:
        raise ValueError("that’s the one that is up already")
    number, day = book["number"] + 1, village.minute // DAY
    old = [one for one in ([book["up"]] if book["up"] else []) + book["old"] if one != design][:SPARE]
    told = book["told"]
    if day - told >= 3:                                         # they won't be told about it every time that you change your mind
        me, told = resident.you(village) if village.you else None, day
        what = VIEWS[design["view"]][0]
        village.tell(f"There’s a new travel poster at the bus stop{f', by {me.name}' if me else ''}. It’s of {what[0].lower() + what[1:] if what.startswith('The') else what}, and people have been missing the bus to look at it.", "village", 4, [me] if me else [])
    village.poster = dict(number=number, up=design, old=old, since=village.minute, said=_remarks(village, design, number), told=told)
    return "It’s up, at the bus stop, and there’s another one at Upper Muttering. We’ll see who comes."


def _came(village):
    """Who has come because of it, so far."""
    days = village.minute // DAY - village.poster["since"] // DAY
    return next((text for after, text in reversed(CAME) if days >= after), "Nobody has come because of it yet. The bus is only once an hour.")


def on_the_map(village):
    """It's on a board by the bus stop, where anybody can go and look at it."""
    return dict(village.poster["up"], came=_came(village)) if village.poster else None


def tally(village):
    return (village.poster["number"], True) if village.poster else (0, False)


def page(village):
    book = village.poster or dict(up=None, old=[], since=0, said=[])
    since, came = village.date_of(book["since"]), _came(village) if book["up"] else ""
    return dict(up=book["up"], old=book["old"], said=[dict(id=i, name=name, text=text) for i, name, text in book["said"] if i in village.people], since=f"{since.day} {since:%B %Y}" if book["up"] else "", came=came,
                views={k: v[0] for k, v in VIEWS.items()}, lights=LIGHTS, skies=SKIES, fronts={k: v[0] for k, v in FRONTS.items()}, styles=STYLES, words=WORDS, feet=FEET, longest=LONGEST)
