"""
A snow globe, off the mantelpiece, with the village in it.

It isn't a model of the village. It's the village. Everybody's in there, walking about, and if you shake
it then it snows on them. It doesn't have to be snow, either.

You choose which bit of the village shows, what it stands on, and what comes down. The glass and the
shaking are in web/snowglobe.js. This remembers what you've chosen, and what people made of it.
"""
import random

STANDS = {"wood": "Dark wood", "brass": "Brass", "tartan": "Tartan", "shells": "Shells", "marble": "Marble", "tin": "A biscuit tin"}
# What comes down, and what's said about it by whoever's underneath. {v} is a person, and {where} is where they were.
FALLS = {
    "snow": ("Snow", ["{v} was {where} when it snowed for eleven seconds, out of nowhere, and then stopped as if it had been told to.", "“It’s only snow,” said {v}. “It came from the side, that’s all.”", "{v} has put it down to the milk float."]),
    "leaves": ("Leaves", ["{v} was {where}, and is covered in leaves. The nearest tree says that it wasn’t.", "{v} had only just finished sweeping.", "“Autumn’s early,” said {v}, “or it’s very, very late.”"]),
    "petals": ("Blossom", ["{v} was {where}, and it came down pink. Three people have asked who got married.", "{v} found a petal in a cup of tea, and drank round it.", "“It’s got a nice smell, whatever it is,” said {v}."]),
    "glitter": ("Glitter", ["{v} was {where}, and will be finding glitter until about 2041.", "“I’m not vacuuming that,” said {v}, and went in.", "{v} sparkled all the way home, and was asked twice if there was a party."]),
    "letters": ("Letters", ["It rained letters. {v} got an R and two Es, and is sure that it means something.", "{v} was {where}, and got a Q down the back of the neck.", "“Somebody up there’s lost a crossword,” said {v}."]),
    "ducks": ("Ducks", ["It rained ducks, all of them very small and all of them delighted. {v} has said nothing about it to anybody.", "{v} was {where}, counting, and got to fifty before one of them landed on the pencil.", "The ducks on the pond looked up. {v} saw their faces."]),
}
SHOOK = ["Every picture in {v}’s house is crooked again.", "{v} held on to a lamp-post, and said good morning to it.", "“Did you feel that?” said {v}. Nobody ever says yes.", "{v}’s tea went up, stayed there, and came down.", "{v} thinks that it’s the drains."]
MOST, REMEMBERED = 9, 5


def _book(village):
    return dict(dict(place="green", stand="wood", fall="snow", shakes=0, tried=[], said=[], day=None, shelf=[]), **(village.snowglobe or {}))


def _where(village, person):
    place = village.map.places.get(person.place)
    if not place:
        return "on the way somewhere"
    if place["id"] == person.home:
        return "at home, by the window"
    return {"green": "on the green", "pond": "by the pond", "bridge": "on the bridge", "wood": "in the wood", "allotments": "on the allotments", "churchyard": "in the churchyard", "field": "in the field"}.get(place["kind"]) or f"just coming out of {place['name']}"


def choose(village, place, stand, fall):
    if type(place) is not str or place not in village.map.places:
        raise ValueError("that isn’t in the village")
    if type(stand) is not str or stand not in STANDS or type(fall) is not str or fall not in FALLS:
        raise ValueError("there isn’t one of those")
    village.snowglobe = dict(_book(village), place=place, stand=stand, fall=fall)


def shake(village):
    """Shake it. Somebody will have something to say, and once a day it gets into the news."""
    book = _book(village)
    here = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if not (p.dog or p.you) and p.activity != "asleep"]
    dice = random.Random(f"shaken {village.seed} {book['shakes']}")
    near = [p for p in here if p.place == book["place"]]
    book["shakes"] += 1
    if book["fall"] not in book["tried"]:
        book["tried"] = book["tried"] + [book["fall"]]
    if not here:
        said = "It’s the middle of the night, and nobody noticed. Somebody turned over."
    else:
        person = dice.choice(near or here)
        lines = [line for line in FALLS[book["fall"]][1] + SHOOK if line not in [one[0] for one in book["said"]]]
        line = dice.choice(lines[:3] if len(lines) > len(SHOOK) else lines)
        said = line.format(v=person.name, where=_where(village, person))
        book["said"] = ([[line, said, person.id]] + book["said"])[:REMEMBERED]
        if book["day"] != village.minute // 1440:
            book["day"] = village.minute // 1440
            village.tell(said, "weather", 4, [person])
    village.snowglobe = book
    return said


def keep(village):
    """Put this one on the mantelpiece, and start another."""
    book = _book(village)
    one = [book["place"], book["stand"], book["fall"]]
    if one in book["shelf"]:
        raise ValueError("you’ve got one just like that")
    if len(book["shelf"]) >= MOST:
        raise ValueError("there’s no more room on the mantelpiece. You could take one down")
    village.snowglobe = dict(book, shelf=book["shelf"] + [one])


def take_down(village, which):
    book = _book(village)
    if type(which) is not int or not 0 <= which < len(book["shelf"]):
        raise ValueError("there isn’t one there")
    village.snowglobe = dict(book, shelf=[one for n, one in enumerate(book["shelf"]) if n != which])


def tally(village):
    book = _book(village)
    return bool(book["shakes"]), len(book["tried"]) == len(FALLS)


def page(village):
    book = _book(village)
    return dict({key: book[key] for key in ("place", "stand", "fall", "shakes", "tried", "shelf")}, stands=STANDS, falls={key: name for key, (name, _) in FALLS.items()},
                said=[[text, dict(id=who, name=village.people[who].name)] for _, text, who in book["said"] if who in village.people])
