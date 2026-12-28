"""
Swaps.

You've got a button. Somebody would take a button for a jam jar, and somebody else has been
looking for a jam jar, and it's well known that a person once got a rowing boat like that.

Everybody has one thing to get rid of, and wants a certain sort of thing for it: something
warm, or something with wheels. It's up to you to see that a hot-water bottle would do. There
is always a way through to the one big thing that's on offer, and there are always a few ways
of ending up with a colander.
"""
import random

from . import resident

# What each sort of thing is called by somebody who wants one, and by somebody who has just been offered something else.
WANTS = {
    "warm": ("something to keep me warm", "It wouldn’t keep me warm"), "noise": ("something that makes a noise", "It doesn’t make a noise. I’ve tried it"), "wheels": ("something with wheels on", "It’s got no wheels"),
    "eat": ("something to eat", "I’m not eating that"), "water": ("something that’ll hold water", "The water would come out"), "sharp": ("something sharp", "It isn’t very sharp"),
    "read": ("something to read", "There’s nothing on it to read"), "wear": ("something to wear", "I’d get looked at, wearing that"), "sit": ("something to sit on", "I’m not sitting on that"),
    "light": ("something that gives a light", "I’d still be in the dark"), "alive": ("something that’s alive", "It’s not alive, is it?"), "music": ("something to play a tune on", "You’d not get a tune out of that"), "garden": ("something for the garden", "What would I do with that in a garden?"),
    "tell": ("something to tell the time by", "What time does it say, then?"), "fly": ("something that flies", "It won’t fly. I’m not letting go of it to see"), "tie": ("something to tie things up with", "I can’t tie anything up with that"),
}
# Every one of the things, and all of the sorts of thing that it is. More than one is best, as nobody agrees what anything is for.
THINGS = {
    "a button": ["wear"], "a jam jar": ["water"], "a ball of string": ["tie"], "half a fruit cake": ["eat"], "a bicycle bell": ["noise"], "a candle end": ["light", "warm"],
    "a colander": ["wear"], "a hot-water bottle": ["warm", "water"], "a wheelbarrow": ["wheels", "garden", "water"], "a tea cosy": ["warm", "wear"], "a very long scarf": ["warm", "wear", "tie"], "a tin whistle": ["noise", "music"],
    "a pair of roller skates": ["wheels", "wear"], "a watering can": ["water", "garden"], "a pair of shears": ["sharp", "garden"], "a bread knife": ["sharp"], "a map of Wales": ["read"], "a bus timetable from 1974": ["read", "tell"],
    "a deckchair": ["sit", "garden"], "a milking stool": ["sit"], "a pouffe": ["sit"], "a bicycle lamp": ["light"], "a goose": ["alive", "noise", "fly"], "a hen": ["alive", "noise"], "a tortoise": ["alive", "garden"], "a ukulele": ["music", "noise"],
    "an accordion": ["music", "noise"], "a cuckoo clock": ["tell", "noise"], "a sundial": ["tell", "garden"], "a kite": ["fly", "tie"], "a model aeroplane": ["fly"], "a pork pie": ["eat"], "a marrow": ["eat", "garden"], "a jar of pickled eggs": ["eat"],
    "a skateboard": ["wheels", "sit"], "a pram with no baby": ["wheels"], "a saw": ["sharp", "music"], "a paper hat": ["wear", "read"], "a washing line": ["tie", "garden"], "a cookery book with gravy on it": ["read"], "a bucket": ["water", "sit"], "a paraffin heater": ["warm", "light"],
}
START = "a button"
GRAND = {
    "a rowing boat": "It’s in your front garden. The river is not.", "a suit of armour": "It’s in the hall, and it says good night to you. It doesn’t. But it looks as if it might.", "a grand piano": "It won’t go through the door, so you’ll have to play it in the road.",
    "an ice cream van": "It plays “Greensleeves”. It won’t stop playing “Greensleeves”.", "a stuffed bear": "You’ve put a hat on it. Everybody does.", "half of a racehorse": "It’s the half that you’d want.", "a church organ": "The church says that it’s not theirs. They’ve gone to look.",
    "a hot-air balloon": "You’re to keep hold of the string.", "a traction engine": "It does four miles an hour, and so everybody in the village has been behind it.", "a telephone box": "It still rings. It’s never for you.", "a barrel organ": "The monkey isn’t included. There was some feeling about that.",
    "a helter-skelter": "It’s in the back garden, and you’re the most popular person in the village.",
}
PEOPLE, SHORTEST, LONGEST = 12, 5, 7                  # how many are asked, and how many swaps it ought to need
SHED = 12                                             # as many as will go in the shed


def suits(thing, want):
    return want in THINGS.get(thing, ())


def fewest(offers, start=START):
    """How many swaps it needs at the least, or 0 if it can't be done. An offer is [who, what they have, what they want]."""
    seen, edge, swaps = {start}, [start], 0
    while edge:
        swaps += 1
        found = []
        for thing in edge:
            for _, has, want in offers:
                if suits(thing, want) and has not in seen:
                    if has in GRAND:
                        return swaps
                    seen.add(has)
                    found.append(has)
        edge = found
    return 0


def _set_out(village, number, already):
    """Ask round. It's done again until there's a way through, and it isn't too short, and there are some wrong turnings."""
    dice = random.Random(f"swaps {village.seed} {number}")
    people = [p for p in village.living() if p.age(village.today()) >= 7 and not p.guest and not p.you and not p.visiting]
    many = min(PEOPLE, len(people))
    grand = [thing for thing in GRAND if thing not in already] or list(GRAND)
    best = None
    for _ in range(4000):
        who = dice.sample(people, many)
        has = dice.sample([thing for thing in THINGS if thing != START], many - 1) + [dice.choice(grand)]
        offers = [[p.id, thing, dice.choice([want for want in WANTS if not suits(thing, want)])] for p, thing in zip(who, has)]
        steps = fewest(offers)
        if steps and (best is None or abs(steps - SHORTEST) < abs(best[0] - SHORTEST)):
            best = steps, offers
        turnings = sum(suits(thing, want) for _, thing, _ in offers for _, _, want in offers)
        if SHORTEST <= steps <= LONGEST and turnings >= many + 2:
            break
    else:
        steps, offers = best
    dice.shuffle(offers)
    return dict(number=number, offers=offers, names={p.id: p.name for p in people if any(p.id == offer[0] for offer in offers)}, fewest=steps, held=[START], done=False, clean=True)


def _book(village):
    return village.swaps or dict(number=0, shed=[], star=False, game=None)


def current(village):
    game = _book(village)["game"]
    return game if game and not game["done"] else None


def start(village):
    book = _book(village)
    number = book["number"] + 1
    village.swaps = dict(book, number=number, game=_set_out(village, number, [one["name"] for one in book["shed"]]))
    return "You’ve been round and asked. It’s surprising what people have got."


def offer(village, who):
    """Offer somebody what you've got. They'll take it if it's the sort of thing that they want."""
    game = current(village)
    if not game:
        raise ValueError("you haven’t asked round yet")
    found = next((one for one in game["offers"] if type(who) is str and one[0] == who), None)
    if not found:
        raise ValueError("they aren’t getting rid of anything")
    _, has, want = found
    mine = game["held"][-1]
    first = game["names"][who].split()[0]
    if has in game["held"]:
        raise ValueError(f"{first} has swapped with you once already, and is happy with it")
    if not suits(mine, want):
        game["clean"] = False
        return f"{first} looks at {_the(mine)}. “{WANTS[want][1]}.”"
    game["held"].append(has)
    if has not in GRAND:
        return f"{first} has got {_the(mine)}, and you’ve got {has}."
    book, swaps = village.swaps, len(game["held"]) - 1
    game["done"] = True
    game["star"] = game["clean"] and swaps == game["fewest"]
    first_star = game["star"] and not book["star"]
    book["star"] = book["star"] or game["star"]
    today = village.today()
    book["shed"] = ([dict(name=has, swaps=swaps, when=f"{today.day} {today:%B %Y}")] + book["shed"])[:SHED]
    if first_star or len(book["shed"]) == 1:
        me, person = resident.you(village) if village.you else None, village.people.get(who)
        village.tell(f"{me.name if me else 'Somebody'} began with a button, and has swapped it, {swaps} swaps later, for {has}.", "village", 4, [p for p in (me, person) if p])
    return f"{first} has got {_the(mine)}, and you’ve got {has}. {GRAND[has]}"


def _the(thing):
    return "the " + thing.split(" ", 1)[1] if thing.split(" ", 1)[0] in ("a", "an") else "your " + thing


def back(village):
    """Go back, and say that you've changed your mind. People are very good about it."""
    game = current(village)
    if not game or len(game["held"]) < 2:
        raise ValueError("there’s nothing to swap back")
    gone, game["clean"] = game["held"].pop(), False
    return f"You’ve given back {_the(gone)}, and you’ve got {game['held'][-1]} again. Nobody minds. They hadn’t got used to it."


def tally(village):
    book = _book(village)
    return len(book["shed"]), book["star"]


def _looks(village, who):
    """For drawing them by, if they haven't moved away since."""
    p = village.people.get(who)
    return dict(looks=dict(id=p.id, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()))) if p else {}


def page(village):
    book = _book(village)
    game = book["game"]
    known = game and dict(number=game["number"], done=game["done"], held=game["held"], swaps=len(game["held"]) - 1, fewest=game["fewest"] if game["done"] else 0,
                          offers=[dict(id=who, name=game["names"][who], here=who in village.people, has=has, want=WANTS[want][0], grand=has in GRAND, been=has in game["held"], **_looks(village, who)) for who, has, want in sorted(game["offers"], key=lambda one: one[1] not in GRAND)], star=game.get("star", False))
    return dict(game=known, shed=book["shed"], star=book["star"], start=START)
