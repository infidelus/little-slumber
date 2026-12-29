"""
Paper aeroplanes, off the top of the church tower.

The way that it's folded decides how fast it goes, how long it stays up, and whether it curls round.
The wind does the rest. It's all worked out here, one step at a time, and the page only draws where it
went. If there's a note written on it, whoever finds it will usually have something to say.

The dice are its own, so that nothing else depends on them. They only nudge it a little: the same
throw comes down in nearly the same place.
"""
import math
import random

from . import words

DAY = 1440
HIGH, STEP, HARDEST = 14.0, .1, 20               # how high the tower is, how often to look, and the hardest that anybody can throw
SLOWEST, HARDER = .35, .15                       # squares a second, for a throw of nothing at all, and what each notch adds
LONGEST, KEPT, ENOUGH = 60, 6, 10
NOSE = {"blunt": ("Blunt", "It won’t go as far.", .75), "plain": ("Ordinary", "", 1), "sharp": ("Sharp", "It goes further.", 1.25)}
WINGS = {"narrow": ("Narrow", "It comes down sooner, and doesn’t mind the wind.", 1.35, .5), "plain": ("Ordinary", "", 1, 1), "wide": ("Wide", "It stays up for longer, and goes where the wind likes.", .75, 1.5)}
TAIL = {"left": ("Bent left", "It curls round to the left.", -14), "plain": ("Straight", "", 0), "right": ("Bent right", "It curls round to the right.", 14)}
WINDS = {"wind": .75, "storm": .9, "fog": .02}
SOGGY = {"rain", "storm", "snow"}
GOALS = {                                        # what it can come down on, and what it says on the list
    "green": "The green", "pond": "The duck pond", "river": "The river", "bridge": "The bridge", "pub": "The roof of the pub", "shop": "The roof of the shop", "bakery": "The roof of the bakery", "school": "The school roof", "hall": "The roof of the village hall",
    "surgery": "The surgery", "farm": "The farmhouse", "home": "Somebody’s cottage", "tree": "A tree", "allotments": "The allotments", "road": "The middle of the road", "person": "Somebody’s head", "away": "The next parish", "church": "The church, after it’s been somewhere else",
}
SAYS = {
    "green": ["It’s come down on the green, nose first, and is sticking up like a very small signpost.", "It’s on the green. A dog has got to it before anybody else."],
    "pond": ["It’s come down in the duck pond, and is sailing. The ducks are taking it seriously.", "It’s in the pond. It was a good aeroplane, and now it’s a bad boat."],
    "river": ["It’s come down in the river, and is on its way to the sea.", "It’s in the river. That’s somebody else’s aeroplane now."],
    "bridge": ["It’s come down on the bridge. Nobody has ever managed that on purpose, so say that you did.", "It’s on the bridge, and it’s blocking one lane."],
    "pub": ["It’s on the roof of the pub, with all the others.", "It’s gone down the chimney of the pub, and come out in the crisps."],
    "shop": ["It’s on the roof of the shop. If they find it, they’ll put a price on it.", "It’s on top of the shop, next to a frisbee from 1986."],
    "bakery": ["It’s on the roof of the bakery, and going slowly brown.", "It’s on the bakery. It’s warm up there, and there’s a cat asleep on it already."],
    "school": ["It’s on the school roof, where it’ll be happy.", "It’s come down on the school. There’ll be an assembly about it."],
    "hall": ["It’s on the roof of the village hall. That’ll stop one of the leaks.", "It’s on the village hall. The roof is mostly aeroplanes, when you look."],
    "surgery": ["It’s on the roof of the surgery. It’s been told that somebody will see it on Thursday.", "It’s come down on the surgery, with a bent nose. It’s the right place."],
    "farm": ["It’s on the farmhouse, and a cow has looked at it once.", "It’s on the farm. Something will have eaten it by teatime."],
    "home": ["It’s on the roof of {name}.", "It’s come down at {name}, and is hanging out of the gutter."],
    "tree": ["It’s in a tree, with a kite, two balls, and a shoe.", "It’s in a tree. A pigeon is sitting on it, to see whether it hatches."],
    "allotments": ["It’s come down on the allotments, among the beans. It’ll frighten the pigeons, if nothing else does.", "It’s on the allotments. Somebody’s used it to label the radishes."],
    "road": ["It’s in the middle of the road. The number 12 has gone round it.", "It’s come down in the road, and has been run over by a very slow bicycle."],
    "person": ["It’s landed on {name}, who’s looking up at the sky, and then at you.", "It’s stuck in {name}’s hair. There’s been a word.", "It’s hit {name} on the back of the head. You’ve ducked down behind the battlements."],
    "away": ["It’s gone right over the edge of the village. They’ll send it back, if there’s a stamp on it.", "It’s in the next parish. Upper Muttering will think that it’s an invasion."],
    "church": ["It’s been out, had a look, and come back to the church. That’s not supposed to be possible.", "It’s gone all the way round and landed on the church. The vicar is looking for a word that isn’t miracle."],
    "field": ["It’s come down in a field, where it’ll come up again in the spring.", "It’s in the crops. That’s where the crop circles come from."],
    "grass": ["It’s in the long grass. So is everything else.", "It’s come down on the grass. It was a good flight, but nobody was looking.", "It’s on the grass. It’s a perfectly good place, but there isn’t a prize for it."],
}
ANSWERS = ["Yes, but only on a Thursday.", "No. And the last time somebody asked me that, it was on a postcard.", "It depends which leg you mean.", "I’ve asked next door, and they say it’s none of your business.", "Not since the operation.", "I should think so, if you warm it up first.", "Ask me again when I’ve got my glasses on.", "About eleven. Twelve, if you count the vicar."]
REPLIES = {
    "chatty": "It’s funny that you should say that, because I was only saying to my sister, and she said, and I’ve run out of paper.", "nosy": "I’ve read it, and I’ve held it up to the light to see whether there was any more.", "kind": "What a lovely thing to come down out of the sky. I’ve put it on the mantelpiece.",
    "grumpy": "This is litter.", "shy": "I got your note. I hope that’s all right.", "proud": "I assume that this was meant for me. I’m generally the person that people mean.", "dreamy": "I thought it was a bird. I’d said good morning to it before I noticed.", "tidy": "I’ve ironed it, and filed it under A.",
    "daring": "Next time I’ll catch it in my teeth.", "honest": "I’ve corrected the spelling. There was nothing wrong with it, but I’ve corrected it anyway.", "early": "This would have been a better aeroplane before breakfast.", "nightowl": "I was asleep. It was the middle of the day.",
}
PLAIN = ["I’ve been waiting for this.", "It’s gone in the soup, but I could read most of it.", "I’ve shown it to the cat, and the cat agrees with you.", "Same to you."]


def _book(village):
    return dict(dict(thrown=0, been=[], notes=[], far=0, told=-1), **(village.planes or {}))


def tower(village):
    church = next(p for p in village.map.places.values() if p["kind"] == "church")
    return church["x"] + 1.0, church["y"] + church["h"] / 2


def wind(village):
    """Which way it's going, and how fast. It's the same all day."""
    dice = random.Random(f"aeroplanes {village.seed} {village.minute // DAY}")
    way, pace = dice.randrange(360), dice.uniform(.05, .3)
    return dict(way=way, pace=round(WINDS.get(village.sky(), pace), 2))


def _outside(village):
    """Whoever's out of doors, and could be hit by something."""
    places = village.map.places
    return [p for p in village.living() if not p.you and (p.place not in places or places[p.place].get("outdoors"))]


def fly(village, nose, wings, tail, way, power, dice):
    """Everywhere that it went: across, down the map, and how high. "way" is in degrees, and 0 is north."""
    (x, y), high, blowing = tower(village), HIGH, wind(village)
    speed = (SLOWEST + HARDER * power) * NOSE[nose][2] * dice.uniform(.97, 1.03)
    sink, minds, curl = WINGS[wings][2] * (1.4 if village.sky() in SOGGY else 1), WINGS[wings][3], TAIL[tail][2] * dice.uniform(.96, 1.04)
    way, blown, went, n = way + dice.uniform(-2, 2), math.radians(blowing["way"]), [(x, y, high)], 0
    while high > 0:
        a = math.radians(way)
        x += (math.sin(a) * speed + math.sin(blown) * blowing["pace"] * minds) * STEP
        y -= (math.cos(a) * speed + math.cos(blown) * blowing["pace"] * minds) * STEP
        way, high, n = way + curl * STEP, high - sink * STEP, n + 1
        if n % 3 == 0 or high <= 0:
            went.append((round(x, 2), round(y, 2), round(max(0, high), 2)))
    return went


def landed(village, x, y):
    """What it came down on: which of the goals, and the place or the person, if there is one."""
    rows, places = village.map.rows(), village.map.places
    if not (0 <= x < len(rows[0]) and 0 <= y < len(rows)):
        return "away", None
    near = min(_outside(village), key=lambda p: (math.hypot(p.x + .5 - x, p.y + .5 - y), p.id), default=None)
    if near and math.hypot(near.x + .5 - x, near.y + .5 - y) < 1:
        return "person", near
    for place in places.values():
        if not place.get("outdoors") and place["w"] and place["x"] - .2 <= x < place["x"] + place["w"] + .2 and place["y"] - .2 <= y < place["y"] + place["h"] + .2:
            return place["kind"], place
    if any(0 <= int(y + b) < len(rows) and 0 <= int(x + a) < len(rows[0]) and rows[int(y + b)][int(x + a)] == "=" for a in (-.8, .8) for b in (-.8, .8)):
        return "bridge", None
    under, pond = rows[int(y)][int(x)], next(p for p in places.values() if p["kind"] == "pond")
    if under == "~":
        return ("pond" if math.hypot(pond["x"] + .5 - x, pond["y"] + .5 - y) < pond.get("radius", 2) + 2 else "river"), None
    return {"T": "tree", "f": "field", "a": "allotments", "#": "road", "g": "green"}.get(under, "grass"), None


def _finder(village, kind, what, dice):
    """Somebody who might read it."""
    if kind == "person":
        return what
    if kind in ("away", "river", "church", "tree", "field", "grass", "pond", "road"):
        return None
    if kind == "home":
        there = [p for p in village.living() if p.home == what["id"] and not p.you and p.age(village.today()) >= 6]
    else:
        there = [p for p in village.living() if not p.you and p.place == (what["id"] if what else kind) and p.age(village.today()) >= 6]
    return dice.choice(there) if there else None


def _reply(person, note, dice):
    if note.rstrip("!… ").endswith("?"):
        return dice.choice(ANSWERS)
    return dice.choice([REPLIES[t] for t in person.traits if t in REPLIES] * 2 + PLAIN)


def throw(village, nose, wings, tail, way, power, note=""):
    for part, kinds in ((nose, NOSE), (wings, WINGS), (tail, TAIL)):
        if type(part) is not str or part not in kinds:
            raise ValueError("that isn’t a way of folding it")
    if type(way) not in (int, float) or not 0 <= way < 360:
        raise ValueError("that isn’t a direction")
    if type(power) is not int or not 1 <= power <= HARDEST:
        raise ValueError("nobody can throw like that")
    if type(note) is not str or len(note) > LONGEST or any(ord(c) < 32 or ord(c) == 127 for c in note):
        raise ValueError(f"it won’t all go on. There’s only room for {LONGEST} letters")
    book, note = _book(village), " ".join(note.split())
    dice = random.Random(f"aeroplane {village.seed} {book['thrown']}")
    went = fly(village, nose, wings, tail, way, power, dice)
    x, y, _ = went[-1]
    kind, what = landed(village, x, y)
    paces = round(math.hypot(x - went[0][0], y - went[0][1]) * 2)
    says = dice.choice(SAYS[kind]).format(name=what["name"] if isinstance(what, dict) else what.first if what else "")
    new, today, reply, who = kind in GOALS and kind not in book["been"], village.minute // DAY, "", None
    if note:
        finder = _finder(village, kind, what, dice)
        if finder:
            reply, who = _reply(finder, note, dice), dict(id=finder.id, name=finder.name)
            if book["told"] != today:
                finder.mood += 4
            book.update(told=today, notes=([dict(note=note, who=finder.name, id=finder.id, said=reply)] + book["notes"])[:KEPT])
        else:
            says += " Nobody’s found the note, so far."
    first = not book["thrown"]
    book.update(thrown=book["thrown"] + 1, been=book["been"] + [kind] * new, far=max(book["far"], paces))
    village.planes = book
    if first:
        village.tell("Somebody has been throwing paper aeroplanes off the church tower. The vicar is very disappointed, and has asked how you do the wings.", "village", 3, [])
    if new and len(book["been"]) == ENOUGH:
        village.tell(f"There are paper aeroplanes on {words.NUMBERS[ENOUGH]} different things in the village, and people have started to walk about with umbrellas.", "village", 3, [])
    return dict(went=went, says=says, kind=kind, new=new, paces=paces, reply=reply, who=who, star=new and len(book["been"]) == ENOUGH)


def tally(village):
    book = _book(village)
    return book["thrown"], len(book["been"]) >= ENOUGH


def page(village):
    book, (x, y) = _book(village), tower(village)
    return dict(tower=[x, y], high=HIGH, wind=wind(village), soggy=village.sky() in SOGGY, hardest=HARDEST, slowest=round(SLOWEST * HIGH, 3), harder=round(HARDER * HIGH, 3), longest=LONGEST, enough=ENOUGH,
                folds=dict(nose=[[k, *v[:2]] for k, v in NOSE.items()], wings=[[k, *v[:2]] for k, v in WINGS.items()], tail=[[k, *v[:2]] for k, v in TAIL.items()]),
                goals=[[text, key in book["been"]] for key, text in GOALS.items()], thrown=book["thrown"], far=book["far"], notes=book["notes"], star=tally(village)[1],
                people=[[p.first, p.x + .5, p.y + .5, p.coat] for p in _outside(village)])
