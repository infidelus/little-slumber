"""
Nicknames. Do something once, and it's forgotten by the weekend. Do it again, with somebody watching,
and that's what you're called.

Nobody chooses these. They come out of the small things that really have happened to people (see
_incident in sim.py), and whoever was standing nearest is the one who starts it. Nobody will tell
you who a nickname belongs to, but they'll tell you enough to work it out.
"""
import random

from . import words

DAY = 24 * 60
SOON = 120 * DAY                                 # how long people remember the first time
LASTS = 365 * DAY                                # a new one won't stick until you've had the old one for a year
AROUND, ENOUGH = 8, 10                           # how many people it might be, and how many to get first time for a gold star

# What you're called for it. Each of these goes with one of the INCIDENTS in words.py.
NAMES = dict(
    wheelie="Wrong Bin", sausage="Bangers", echo="Hello-Hello", hymn="Descant", bun="Icing", pond="Puddleduck", marrow="Marrow", sprouts="Sprout", swan="Swanny", scone="Smoky", hat="Hatless", ghost="Spooky", letter="Your Grace", darts="Treble Top",
    singing="Shanty", ladder="Wobbles", parcel="Special Delivery", goose="Mother Goose", coin="Treasure", bicycle="Handlebars", snowman="Carrots", ice="Twinkletoes", biscuit="Crumbs", hedge="Clippers", sermon="Forty Winks", bees="Honey", kettle="Butterfingers",
    fox="Foxy", crossword="Seven Across", loaf="Crusty", scarf="Woolly", recipe="Lardy", queue="After You", kite="Up-and-Away", duck="Quackers", crumpet="Butter-Side", carolling="Wenceslas", puddle="Splash", fogged="Foghorn", conker="Conkers", mushroom="Toadstool",
    bluebell="Bluebell", lamb="Lambkin", icecream="Ninety-Nine", wasp="Flapper", tooth="Ouch", homework="The Dog Ate It", egg="Eggy", tractor="Stalls", headstone="Digger", telescope="Starman", spilt="Slops", crisps="Crunch", dominoes="Double Blank",
    pickledegg="Vinegar", joke="The Horse", beermat="Coaster", chair="Goldilocks", change="Tuppence", beans="Beans", postcard="Donkey", pen="Biro", magazine="Back Issue", stamp="Second Class", doughnut="Jammy", sample="Freebie", gingerbread="Ginger",
    crust="The Crust", ball="Safe Hands", bench="Damp", lead="Tangles", cartwheel="Tumbler", molehill="Moley", whistling="Kettle", daisies="Daisy", leaves="Autumn", stick="Fetch", boat="Admiral", frog="Hoppy", reflection="Gorgeous", poohsticks="Twiggy", glove="One-Glove",
    heron="Heron", cow="Buttercup", gate="Five-Bar", scarecrow="Worzel", haybale="Haystack", nettles="Dock Leaf", cuckoo="Cuckoo", den="Hermit", path="Compass", blackberries="Purple", squirrel="Nutty", chairs="Stacker", lightswitch="Fumbles", piano="Chopsticks",
    raffle="Peaches", hassock="Knees", flowers="Petal", candle="Wick", spelling="Comma", yew="Thrice-Round", paint="Blue", sums="Carry-the-One", hamster="Hammy", milk="Milky", pig="Piggy", wellington="Welly", slug="Slugger", shed="Sheddy", watering="Drizzle",
    rake="Rake’s Progress", robin="Cock Robin", waiting="Next Please", scales="Scales", jam="Sticky", sock="Odd Sock", shelf="Spirit Level", bath="Bubbles", tea="Stewed", window="Your Majesty", mouse="Squeak", clock="Tick-Tock",
)
# What whoever it is thinks about it.
LIKES = {
    "proud": "“It’s a great honour,” says {first}, and wants to know if it could go on something.", "grumpy": "{first} says that it isn’t funny, that it never was funny, and that it’s catching on.", "shy": "{first} hasn’t said anything about it, and has gone the same colour as the pillar box.",
    "chatty": "{first} tells the story better than anybody, and it’s got longer.", "kind": "{first} says that people have been called a great deal worse.", "dreamy": "{first} had thought that it was somebody else.", "honest": "“Well, it’s true,” says {first}.",
    "daring": "{first} is hoping to do it again.", "tidy": "{first} would like it to be spelt properly, at least.", "nosy": "{first} already knew. {first} has a list of everybody’s.", "early": "{first} says that people who were up in time to see it have no business telling anybody.", "nightowl": "{first} was hoping that it had been too dark to see.",
}
# Ways of describing somebody without saying who they are.
COATS, HATS = "Look for {} coat.", {"a flat cap": "They’ve a flat cap on.", "a bobble hat": "They’ve a bobble hat on.", "no hat at all": "You won’t see them in a hat.", "a straw hat": "They’ve a straw hat on."}
NATURES = {"chatty": "They’ll talk to anybody.", "nosy": "They’re nosy.", "kind": "They’re very kind.", "grumpy": "They’re a bit grumpy.", "shy": "They’re shy.", "proud": "They’re proud.", "dreamy": "They’re a dreamy sort of person.", "tidy": "They’re very tidy.",
           "daring": "They’re daring.", "honest": "They’re honest, whether or not you’ve asked.", "early": "They’re up early.", "nightowl": "They’re up half the night."}
OPENING = ["“I’m not saying who it is,” says {who}. “It wouldn’t be fair.” There was a pause of about a second.", "“My lips are sealed,” says {who}, and leans over.", "“You won’t get it out of me,” says {who}, who’s been hoping that somebody would ask.",
           "“I couldn’t possibly,” says {who}, looking both ways."]
INCIDENTS = {incident["key"]: incident for incident in words.INCIDENTS}


def _could(village, p):
    return p.alive and not p.moved and not p.guest and not p.visiting and p.age(village.today()) >= 5


def _around(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if _could(village, p)]


def _empty():
    return dict(seen={}, names=[], first=0, number=0)


def _visible(p):
    coat = f"an {p.coat}" if p.coat[0] in "aeiou" else f"a {p.coat}"
    return [("coat", p.coat, COATS.format(coat)), ("hat", p.hat, HATS.get(p.hat, f"They’ve {p.hat} on."))]


def _known(p):
    """What you could only find out by looking them up."""
    return [("hobby", p.hobby, f"They like {p.hobby}.")] + [("trait", t, NATURES[t]) for t in p.traits]


def _has(p, clue):
    sort, value = clue[:2]
    return value in p.traits if sort == "trait" else getattr(p, sort) == value


def _line_up(village, person, number):
    """Seven other people who it might have been, and two things about whoever it is that aren't both true of any of them."""
    dice = random.Random(f"nickname {village.seed} {number}")
    others = [p for p in _around(village) if p is not person and not p.you]
    many, best = min(AROUND - 1, len(others)), None
    for _ in range(80):
        some = dice.sample(others, many)
        for seen in dice.sample(_visible(person), 2):
            alike = [p for p in some if _has(p, seen)]
            sure = [clue for clue in _known(person) if not any(_has(p, clue) for p in alike)]
            if sure and (best is None or min(len(alike), 3) > best[0]):
                best = (min(len(alike), 3), some, [seen[2], dice.choice(sure)[2]])
        if best and best[0] == 3:
            break
    if not best:                                                                 # they're so alike that you'd have to be told
        return [person.id], [f"It’s {person.first}. There, I’ve said it."]
    line = [p.id for p in best[1]] + [person.id]
    dice.shuffle(line)
    return line, best[2]


def _stick(village, book, person, key, starter, when, before=False):
    """That's what they're called now."""
    nick = NAMES[key]
    if any(one["nick"] == nick and village.people[one["who"]].alive for one in book["names"]):
        nick = f"The Other {nick.replace('The ', '', 1)}"
        if any(one["nick"] == nick for one in book["names"]):
            return None
    book["number"] += 1
    line, clues = _line_up(village, person, book["number"])
    book["names"] = [one for one in book["names"] if one["who"] != person.id] + [dict(n=book["number"], who=person.id, nick=nick, key=key, by=starter.id, t=when, before=before, line=line, clues=clues, wrong=[], found=person.you)]
    return nick


def _first_book(village):
    """What people were called already, when anybody first thought of writing it down."""
    book, dice = _empty(), random.Random(f"nicknames {village.seed}")
    people = _around(village)
    grown = [p for p in people if village.is_adult(p) and not p.you]
    if len(grown) > 8:
        keys = dice.sample([i["key"] for i in words.INCIDENTS if not i.get("needs", {}).get("adult")], 5)
        for person, key in zip(dice.sample(grown, 5), keys):
            _stick(village, book, person, key, dice.choice([p for p in grown if p is not person]), village.minute, True)
    return book


def _book(village):
    return dict(_empty(), **village.nicknames) if village.nicknames else _first_book(village)


def watch(village):
    """Every ten minutes, but there's only something to do the first time."""
    if village.nicknames is None:
        village.nicknames = _first_book(village)


def noted(village, person, incident, witnesses):
    """Something small has happened to somebody. If it's happened to them before, that may be that."""
    if village.nicknames is None or not _could(village, person):
        return
    book, key, now = _book(village), incident["key"], village.minute
    seen = {who: {k: t for k, t in did.items() if now - t <= SOON} for who, did in book["seen"].items()}
    mine = seen.setdefault(person.id, {})
    again, mine[key] = key in mine, now
    book["seen"] = {who: did for who, did in seen.items() if did}
    has = next((one for one in book["names"] if one["who"] == person.id), None)
    able = [p for p in witnesses if _could(village, p) and not p.you]
    if again and able and key in NAMES and not (has and now - has["t"] < LASTS):
        # Whoever can't keep anything to themselves.
        starter = max(able, key=lambda p: (len(set(p.traits) & {"chatty", "nosy", "honest", "daring"}), p.id))
        nick = _stick(village, book, person, key, starter, now)
        if nick and person.you:
            village.tell(f"{starter.name} has started calling {person.first} “{nick}”. It’s no good asking them to stop.", "village", 4, [person, starter])
        elif nick:
            village.tell(f"{starter.name} has started calling somebody “{nick}”, and won’t say who.", "village", 3, [starter])
    village.nicknames = book


def _why(village, one):
    incident, who, by = INCIDENTS[one["key"]], village.people[one["who"]], village.people[one["by"]]
    first, second = (f"{incident['did'][n]} {incident['thing'][n]}" for n in (0, 1))
    if one["before"]:
        return f"It was years ago. {who.first} {second}, and {by.first} saw."
    return f"{who.first} {first}, and then went and did it again with {by.first} watching."


def _open(village, book):
    """The ones that you haven't placed yet, with the newest last."""
    return [one for one in book["names"] if not one["found"] and village.people[one["who"]].alive and not village.people[one["who"]].moved]


def guess(village, number, who):
    book = _book(village)
    if type(number) is not int or type(who) is not str:
        raise ValueError("nobody’s called that")
    one = next((one for one in _open(village, book)[:1] if one["n"] == number), None)
    if not one:
        raise ValueError("you’ve placed that one already")
    if who not in one["line"]:
        raise ValueError("it isn’t anybody but these")
    if who in one["wrong"]:
        raise ValueError("you’ve tried that")
    person = village.people[who]
    # The book is only written down again if something's changed, so nothing in it's altered in place.
    changed = dict(one, wrong=one["wrong"] + [who]) if who != one["who"] else dict(one, found=True)
    book["names"] = [changed if other is one else other for other in book["names"]]
    if who != one["who"]:
        village.nicknames = book
        return dict(right=False, said=f"You called out “{one['nick']}!” as {person.first} went by. {person.first} looked round to see who you meant.")
    was, book["first"] = book["first"], book["first"] + (not one["wrong"])
    village.nicknames = book
    if was < ENOUGH <= book["first"]:
        village.tell("There’s somebody in the village who knows what everybody’s called, and why, and is being very decent about it.", "village", 4, [])
    return dict(right=True, said=f"You called out “{one['nick']}!” and {person.first} turned round. {_why(village, one)} {LIKES[person.traits[0]].format(first=person.first)}")


def called(village, person):
    """What they're called, if you've found out."""
    return next((one["nick"] for one in (village.nicknames or _empty())["names"] if one["who"] == person.id and one["found"]), "")


def on_the_map(village):
    return {one["who"]: one["nick"] for one in (village.nicknames or _empty())["names"] if one["found"]}


def tally(village):
    book = _book(village)
    return book["first"], book["first"] >= ENOUGH


def page(village):
    book, today = _book(village), village.today()
    waiting = _open(village, book)
    now = None
    if waiting:
        one = waiting[0]
        opening = OPENING[one["n"] % len(OPENING)].format(who=village.people[one["by"]].first)
        line = [village.people[i] for i in one["line"] if village.people[i].alive and not village.people[i].moved]
        now = dict(number=one["n"], nick=one["nick"], by=dict(id=one["by"], name=village.people[one["by"]].name), opening=opening, clues=one["clues"], wrong=one["wrong"],
                   line=[dict(id=p.id, first=p.first, name=p.name, age=p.age(today), coat=p.coat, hat=p.hat, height=p.height) for p in line])
    known = [one for one in book["names"][::-1] if one["found"]]
    return dict(now=now, more=max(0, len(waiting) - 1), first=book["first"], enough=ENOUGH,
                known=[dict(id=one["who"], name=village.people[one["who"]].name, nick=one["nick"], why=_why(village, one)) for one in known])
