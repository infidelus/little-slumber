"""
The village sign, which stands by the crossroads, at the corner of the green.

There has always been one. It was white, and it said “Please drive slowly”. You can design a
better one: a shape, two colours, up to three things on it, and some words underneath. It
goes up straight away, and stays up, and people have opinions about it. The old ones are
kept behind the hall, in case anybody would like one of them back.
"""
import random

from . import resident

SHAPES = {"shield": "A shield", "arch": "An arch", "round": "Round", "board": "A board"}
PATTERNS = {"plain": "Plain", "halves": "Side by side", "across": "One above the other", "slant": "Corner to corner", "quarters": "Quarters", "stripe": "A stripe", "hills": "Hills", "waves": "A river"}
COLOURS = {"green": ("green", "#2f6b4a"), "blue": ("blue", "#33618f"), "red": ("red", "#a83a30"), "gold": ("gold", "#dda838"), "cream": ("cream", "#f3ead2"), "sky": ("sky blue", "#a9d3e0"), "plum": ("plum", "#70426a"), "brown": ("brown", "#7a5030")}
# What can go on it, and what somebody will say if it does.
EMBLEMS = {
    "oak": ("An oak tree", "“That oak came down in 1987. I expect it’s meant to be the other one.”"), "church": ("The church", "“They’ve got the church the right way up. That’s more than the last one.”"),
    "duck": ("A duck", "“I know that duck.”"), "snail": ("A snail", "“Well, it’s honest.”"), "bell": ("A bell", "“It’s only got the one bell on it. The other five will be upset.”"), "bee": ("A bee", "“Somebody will have to tell the bees.”"),
    "wheat": ("Some wheat", "“We haven’t grown wheat since the war. It looks nice, though.”"), "sun": ("The sun", "“The sun? Here?”"), "key": ("A key", "“What’s the key for? Has anybody tried it in the hall?”"), "teapot": ("A teapot", "“Now that’s what I call history.”"),
    "cat": ("A cat", "“All of the cats think that it’s them.”"), "fish": ("A fish", "“It was bigger than that.”"), "leek": ("A leek", "“That’s my leek. Nobody asked me, but that’s my leek.”"), "bicycle": ("A bicycle", "“I’ve been looking for that bicycle.”"),
    "bridge": ("The bridge", "“It’s a very good bridge. You can lean on it in the picture as well.”"), "rose": ("A rose", "“That’s a Lancashire rose, that is.” “It’s a rose, Dad.”"), "owl": ("An owl", "“It looks at you. I go round the other way now.”"), "sheep": ("A sheep", "“It’s the one with ideas. You can tell.”"),
}
MOTTOES = ["Please drive slowly", "Mind the ducks", "Mostly harmless", "You have arrived", "Twinned with nowhere", "We were here first", "Nothing to see here", "Shut on Wednesdays", "It was like this when we came", "Tardius quam testudo", "Semper in lecto", "Nemo rogavit te"]
LATIN = {"tardius quam testudo": "It’s Latin. It means “Slower than a tortoise”.", "semper in lecto": "It’s Latin. It means “Always in bed”.", "nemo rogavit te": "It’s Latin. It means “Nobody asked you”. The vicar went very quiet."}
LONGEST, SHED, SPACES = 32, 8, 3                    # letters in the words, old signs behind the hall, and things on a sign
SPELLING = " .,!?&'’-"                              # what there is in the box, besides letters and numbers

LIKES = ["“I like it. I liked the old one, but I like it.”", "“It’s very bright, isn’t it?”", "“You can see it from the bus.”", "“Two cars have slowed down to look at it. Two.”", "“It makes you proud. I couldn’t tell you what of.”"]
MOANS = ["“What was wrong with the old one?”", "“How much did that cost?”", "“It’s crooked.” It isn’t.", "“I wasn’t consulted.” There was a meeting. It was about this.", "“You wait until it rains.”", "“I shall be writing to somebody.”"]
PALE = "“It’ll show the dirt.”"
EMPTY = "“There’s nothing on it.” “It’s modern.”"
SILENT = "“It doesn’t say anything.” “Good.”"


def _tidy(design):
    """Only what there is in the shed: nobody is taking a browser's word for it."""
    if type(design) is not dict:
        raise ValueError("that isn’t a sign")
    found = {}
    for part, choices in (("shape", SHAPES), ("pattern", PATTERNS), ("one", COLOURS), ("two", COLOURS)):
        if type(design.get(part)) is not str or design[part] not in choices:
            raise ValueError("there isn’t any of that in the shed")
        found[part] = design[part]
    things = design.get("things")
    if type(things) is not list or len(things) > SPACES or any(type(t) is not str or t not in EMBLEMS for t in things):
        raise ValueError("there isn’t room for that")
    words = design.get("words")
    if type(words) is not str or len(words) > 200:
        raise ValueError("that isn’t what you would call a motto")
    words = " ".join(words.split())
    if len(words) > LONGEST:
        raise ValueError(f"it has to fit on the board, so it can’t be more than {LONGEST} letters long")
    if not all(letter.isalnum() or letter in SPELLING for letter in words):
        raise ValueError("there aren’t any of those in the box of letters")
    return dict(found, things=list(things), words=words)


def _remarks(village, design, number):
    """Three people, one of whom doesn't like it."""
    dice = random.Random(f"sign {village.seed} {number}")
    people = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting]
    good = [EMBLEMS[thing][1] for thing in dict.fromkeys(design["things"])] or [EMPTY]
    if not design["words"]:
        good.append(SILENT)
    dice.shuffle(good)
    likes = dice.sample(LIKES, 2)
    moans = MOANS + [PALE] * 3 if "cream" in (design["one"], design["two"]) else MOANS
    said = (good + likes)[:2] + [dice.choice(moans)]
    return [[p.id, p.name, text] for p, text in zip(dice.sample(people, min(3, len(people))), said)]


def put_up(village, design):
    design = _tidy(design)
    book = village.sign or dict(number=0, up=None, shed=[], since=0, said=[], told=-1)
    if design == book["up"]:
        raise ValueError("that’s the one that is up already")
    number, today = book["number"] + 1, village.minute // 1440
    shed = [old for old in ([book["up"]] if book["up"] else []) + book["shed"] if old != design][:SHED]
    said = _remarks(village, design, number)
    if book["told"] != today:                                    # they won't be told about it every time that you change your mind
        me = resident.you(village) if village.you else None
        village.tell(f"There is a new village sign by the crossroads{f', by {me.name}' if me else ''}. {said[-1][1] if said else 'Somebody'} has an opinion about it.", "village", 5, [me] if me else [])
    village.sign = dict(number=number, up=design, shed=shed, since=village.minute, said=said, told=today)
    latin = LATIN.get(design["words"].lower().rstrip(".!"))
    return "It’s up. People have started to come and look at it." + (f" {latin}" if latin else "")


def on_the_map(village):
    return village.sign["up"] if village.sign else None


def tally(village):
    return (village.sign["number"], True) if village.sign else (0, False)


def page(village):
    book = village.sign or dict(up=None, shed=[], since=0, said=[])
    since = village.date_of(book["since"])
    return dict(up=book["up"], shed=book["shed"], said=[dict(id=i, name=name, text=text) for i, name, text in book["said"] if i in village.people], since=f"{since.day} {since:%B %Y}" if book["up"] else "",
                shapes=SHAPES, patterns=PATTERNS, colours={key: name for key, (name, _) in COLOURS.items()}, emblems={key: name for key, (name, _) in EMBLEMS.items()}, mottoes=MOTTOES, longest=LONGEST, spaces=SPACES)
