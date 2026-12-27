"""The way down behind the barrels.

There is a passage under the pub. The smugglers dug it, and hardly anybody has been along it since. You walk about in it,
pick things up, and use them on other things, until you get to what is at the end.

The rooms are the same in every village, but the answers are not: which barrel is hollow, what is carved over which arch,
who is in the crypt, and what opens the chest. All of that is made up at the beginning and written down, in `plan`. What
you have done so far is a list of words in `did`, and what is in your pockets is a list of words in `has`.

`next_step` knows what ought to be done next from wherever you have got to. The hints come from it, and so do the tests,
which do whatever it says until they reach the end. So if there were ever a way of getting stuck, they'd find it.
"""

import random

from . import resident

SIGNS = ["anchor", "gull", "crab", "moon", "fish", "bell"]
FIRSTS = ["Josiah", "Temperance", "Ebenezer", "Patience", "Obadiah", "Mercy", "Hezekiah", "Dorcas", "Septimus", "Keziah", "Barnabas", "Prudence"]
COUNTED = {"steps": "the steps going down", "casks": "the casks in the store", "hooks": "the hooks in the cold room", "candles": "the candles in the crypt"}
MANY = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]

# How the four in the crypt have to be woken, and what is cut in the floor there to say so.
RULES = {
    "longest": "Wake us, but let whoever had the longest life go first, and whoever had the shortest go last.",
    "shortest": "Wake us, but let whoever had the shortest life go first, and whoever had the longest go last.",
    "born": "Wake us in the order that we came.",
    "died": "Wake us in the order that we went.",
}

ITEMS = {"lantern": "a lantern", "matches": "a box of matches", "oil": "a can of oil", "crowbar": "a crowbar", "handle": "an iron handle", "key": "a big wet key"}

ROOMS = {
    "cellar": ("The pub cellar", "It’s cold, and it smells of beer and mice. There are five old barrels along the back wall that nobody has ever moved."),
    "tunnel": ("The passage", "Steps go down behind the barrel, and then it’s level. There is some daylight, from a grating that must be under the green."),
    "store": ("The smugglers’ store", "Somebody kept things here, and didn’t want them found. There are casks on a rack, and some writing on the wall."),
    "crossroads": ("Three arches", "The passage goes three ways. Something has been carved over every arch, with a knife."),
    "cold": ("The cold room", "It’s an ice house. There is still some ice in it, and nobody can remember whose. There are hooks in the ceiling."),
    "well": ("The bottom of the well", "It isn’t the bottom, it turns out. It goes down a lot further. There is a rope, and an iron door on the other side."),
    "crypt": ("The crypt", "You must be under the church. There are four stone people lying down in a row, each with one hand up, and there are words cut in the floor."),
    "last": ("The last room", "It’s only small, and it’s dry. There is a chest in it, with three brass wheels on the lock."),
}

FINDS = [
    ("Forty pairs of silk stockings, and a bill for thirty-nine.", "forty pairs of silk stockings"),
    ("Eleven bottles of brandy. Ten of them have been filled up again with tea.", "a lot of cold tea in brandy bottles"),
    ("A cheese. It must be two hundred years old, and it’s still not ready.", "a cheese that was older than the pub"),
    ("Six hundred lace handkerchiefs, all with somebody else’s initials on.", "six hundred handkerchiefs"),
    ("A wooden leg, hollow, and full of pepper.", "a wooden leg full of pepper"),
    ("A very good map of the passage, which would have been useful earlier.", "a map of how to get there"),
]
LEDGER = "Underneath is the smugglers’ book. The last page says, “I think that will do. If anybody asks, we were at choir practice.” It’s signed by somebody called {first} {last}, which is a name that you’ve heard before."
NEWS = ["{me} has been under the village, by way of the pub cellar, and has come up with {what}. A {last} was in charge of it all. The {last} family say that they always wondered about the choir.",
        "There is a passage from the pub to the church, and {me} has walked along it. It was dug by smugglers, one of them was a {last}, and at the end there was {what}."]
SHED = ["It goes a long way, and then up a ladder, and comes out in {name}’s shed. {name} doesn’t ask. You’re given a cup of tea, and sent back round to the pub.",
        "It bends, and bends again, and ends under a flower pot. {name} says good morning. You have to walk all the way back round to the pub."]


# -- making one up ---------------------------------------------------------------------------
def order_of(plan):
    """Which way round the four in the crypt have to be woken."""
    key = {"longest": lambda t: t["born"] - t["died"], "shortest": lambda t: t["died"] - t["born"], "born": lambda t: t["born"], "died": lambda t: t["died"]}[plan["rule"]]
    return sorted(range(4), key=lambda n: key(plan["tombs"][n]))


def make(village, number):
    dice = random.Random(f"passage {village.seed} {number}")
    signs = dice.sample(SIGNS, 3)
    lasts = sorted({p.last for p in village.living() if not (p.you or p.guest or p.visiting)})
    neighbours = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    plan = dict(hollow=dice.randrange(5), signs=signs, ways=dice.sample(["well", "cold", "shed"], 3), rule=dice.choice(sorted(RULES)), tombs=[],
                counts={what: dice.randint(3, 9) for what in COUNTED}, lock=dice.sample(sorted(COUNTED), 3), shed=dice.choice(neighbours).first, find=(dice.randrange(6) + number) % len(FINDS),
                first=dice.choice(FIRSTS), last=dice.choice(lasts))
    firsts = dice.sample(FIRSTS, 4)
    while not plan["tombs"]:
        tombs = []
        for first in firsts:
            born = dice.randint(1640, 1740)
            tombs.append(dict(name=f"{first} {dice.choice(lasts)}", born=born, died=born + dice.randint(31, 94)))
        orders = [order_of(dict(rule=rule, tombs=tombs)) for rule in sorted(RULES)]
        # No two the same, or it might come down to luck. Four different answers, or it wouldn't matter whether you had read the floor.
        if all(len({value(t) for t in tombs}) == 4 for value in (lambda t: t["born"], lambda t: t["died"], lambda t: t["died"] - t["born"])) and len({tuple(order) for order in orders}) == 4:
            plan["tombs"] = tombs
    return dict(number=number, plan=plan, room="cellar", has=[], did=[], woken=[], seen=["cellar"], helped=0, done=False)


# -- where you are ---------------------------------------------------------------------------
def tally(village):
    done = len(village.passage["found"]) if village.passage else 0
    return done, done > 0


def current(village):
    return village.passage["now"] if village.passage else None


def is_waiting(village):
    """Whether you're half way along it."""
    now = current(village)
    return bool(now and not now["done"])


def begin(village):
    """Go down. When you have been all the way, it can be put back how it was, with everything somewhere else."""
    now = current(village)
    if now and not now["done"]:
        raise ValueError("you are down there already")
    village.passage = dict(found=village.passage["found"] if village.passage else [], now=make(village, now["number"] + 1 if now else 0))
    return ""


def _now(village):
    now = current(village)
    if not now:
        raise ValueError("you haven’t gone down yet")
    return now


def _ways(now):
    """Everywhere that can be got to from here: (where, what the button says)."""
    room, did, plan = now["room"], now["did"], now["plan"]
    if room == "cellar":
        return [("tunnel", "Down the steps")] if "barrel" in did else []
    if room == "tunnel":
        return [("cellar", "Up to the cellar"), ("store", "Through the low door"), ("crossroads", "On, into the dark")]
    if room == "store":
        return [("tunnel", "Back to the passage")]
    if room == "crossroads":
        known = {"well": "the well", "cold": "the cold room", "shed": f"{plan['shed']}’s shed"}
        return [(f"arch{n}", f"Under the {plan['signs'][n]}" + (f", to {known[way]}" if way in now["seen"] else "")) for n, way in enumerate(plan["ways"])] + [("tunnel", "Back to the passage")]
    if room == "cold":
        return [("crossroads", "Back to the three arches")]
    if room == "well":
        return ([("crypt", "Through the iron door")] if "door" in did else []) + [("crossroads", "Back to the three arches")]
    if room == "crypt":
        return ([("last", "Through the gap in the wall")] if "awake" in did else []) + [("well", "Back to the well")]
    return [("crypt", "Back to the crypt")]


def _things(now):
    """Everything here that can be looked at, or touched, or have something used on it: (word, name)."""
    room, has, did, plan = now["room"], now["has"], now["did"], now["plan"]
    here = []
    if room == "cellar":
        here = [(f"barrel{n}", f"The {['first', 'second', 'third', 'fourth', 'last'][n]} barrel") for n in range(5)]
        if "took lantern" not in did:
            here.append(("lantern", "A lantern on a nail"))
        if "took matches" not in did:
            here.append(("matches", "Some matches on the shelf"))
    elif room == "tunnel":
        here = [("steps", "The steps"), ("grating", "The grating")]
    elif room == "store":
        here = [("casks", "The casks"), ("wall", "The writing on the wall"), ("crate", "A crate" if "crate" in did else "A crate, nailed shut")]
        if "took oil" not in did:
            here.append(("oil", "A can"))
        if "crate" in did and "took handle" not in did:
            here.append(("handle", "Something iron in the crate"))
    elif room == "cold":
        here = [("hooks", "The hooks")] + ([] if "took crowbar" in did else [("crowbar", "A crowbar on the floor")])
    elif room == "well":
        here = [("winch", "The winch"), ("door", "The iron door")] + ([("key", "Something in the bucket")] if "bucket" in did and "took key" not in did else [])
    elif room == "crypt":
        here = [("floor", "The words in the floor")] + [(f"tomb{n}", f"{t['name']}, {t['born']} to {t['died']}") for n, t in enumerate(plan["tombs"])] + [("candles", "The candles")]
    elif room == "last":
        here = [("lid", "What it says on the lid")]
    return here


# -- doing things -------------------------------------------------------------------------------
def go(village, where):
    now = _now(village)
    if type(where) is not str or where not in [way for way, _ in _ways(now)]:
        raise ValueError("you can’t get there from here")
    said = ""
    if where == "crossroads" and now["room"] == "tunnel" and "lit" not in now["did"]:
        return "You go ten steps, and can’t see your own hand. Then something drips on you. You need a light."
    if where.startswith("arch"):
        where = now["plan"]["ways"][int(where[4:])]
        if where == "shed":
            now["seen"] = sorted(set(now["seen"]) | {"shed"})
            where, said = "cellar", SHED[now["number"] % len(SHED)].format(name=now["plan"]["shed"])
    now["room"] = where
    if where not in now["seen"]:
        now["seen"].append(where)
    return said


def _take(now, what, said):
    now["did"].append(f"took {what}")
    now["has"].append(what)
    return said


def use(village, thing, item=""):
    """Look at something, or take it, or use something out of your pocket on it."""
    now = _now(village)
    did, plan = now["did"], now["plan"]
    if type(thing) is not str or type(item) is not str or item and item not in now["has"]:
        raise ValueError("you haven’t got one of those")
    if item and thing in now["has"]:
        return _together(now, {thing, item})
    if thing not in [word for word, _ in _things(now)]:
        raise ValueError("that isn’t here")
    if item:
        return _on(now, thing, item)
    if thing.startswith("barrel"):
        if int(thing[6:]) != plan["hollow"]:
            return ["Thud. It’s full, or it’s full of something.", "Thud. That one is just a barrel.", "Thud. Something moved in there, and it was probably a mouse."][int(thing[6:]) % 3]
        if "barrel" in did:
            return "It swings quite easily, now that it has been done once."
        did.append("barrel")
        return "Bong. That one is hollow. It hasn’t got a bottom, either, and when you lean on it, it swings round like a door. There are steps behind it, going down."
    if thing == "winch":
        if "bucket" in did:
            return "It goes round very nicely. There is nothing else down there, or nothing that wants to come up."
        return "There’s a rope, and there’s something heavy on the end of it, but the winch has lost its handle."
    if thing == "crate":
        return "There is nothing else in it, except straw." if "took handle" in did else "There’s something iron in it, in the straw." if "crate" in did else "It has been nailed shut by somebody who meant it. You won’t do it with your fingers."
    if thing == "door":
        return "It’s open. It won’t shut again, so you haven’t tried to." if "door" in did else "It’s locked. The keyhole is big enough to look through, and there is nothing to see."
    if thing.startswith("tomb"):
        return _wake(now, int(thing[4:]))
    if thing in COUNTED:
        return {"steps": "You count them. There are {n} steps.", "casks": "They’re all empty. There are {n} of them on the rack.", "hooks": "You would rather not know what they were for. There are {n}.", "candles": "They haven’t been lit for a long time. There are {n} candles."}[thing].format(n=MANY[plan["counts"][thing]])
    if thing == "grating":
        return "You can see a bit of grass, and somebody’s boots. They have stopped to talk about the weather."
    if thing == "wall":
        ways = dict(zip(plan["ways"], plan["signs"]))
        return f"Somebody has painted it neatly, so as not to have to say it again: “The {ways['cold']} is cold, and the {ways['shed']} is long. Follow the {ways['well']}, and you won’t go wrong.”"
    if thing == "floor":
        return f"It says, “{RULES[plan['rule']]}”"
    if thing == "lid":
        return f"Somebody has scratched on it, “First {COUNTED[plan['lock'][0]]}, then {COUNTED[plan['lock'][1]]}, then {COUNTED[plan['lock'][2]]}. If you didn’t count them, that’s your own fault.”"
    return _take(now, thing, {"lantern": "You have a lantern. It’s empty, and there’s a spider in it, who gets out.", "matches": "You have some matches. They’re the landlord’s. He won’t mind, if he isn’t asked.", "oil": "It’s lamp oil, and there’s plenty left.", "crowbar": "It’s heavy, and so cold that it hurts. You have a crowbar.",
                              "handle": "It’s an iron handle, with a square hole in the end. It must fit something.", "key": "It’s a key, as long as your hand, and very wet."}[thing])


def _together(now, pair):
    did = now["did"]
    if pair == {"lantern", "oil"}:
        did.append("filled")
        now["has"].remove("oil")
        return "You fill the lantern, and most of it goes in."
    if pair == {"lantern", "matches"}:
        if "lit" in did:
            return "It’s alight already."
        if "filled" not in did:
            return "The wick glows for a moment, and goes out. There’s nothing in it to burn."
        did.append("lit")
        return "It lights at the third match. Everything looks a bit better, apart from the walls."
    return "They don’t go together."


def _on(now, thing, item):
    did = now["did"]
    if (thing, item) == ("crate", "crowbar") and "crate" not in did:
        did.append("crate")
        return "It comes open with a noise like a gate. There’s something iron in the straw."
    if (thing, item) == ("winch", "handle") and "bucket" not in did:
        did.append("bucket")
        now["has"].remove("handle")
        return "It fits. You wind for a long time. A bucket comes up, with something in it, and a frog, who gets out."
    if (thing, item) == ("door", "key") and "door" not in did:
        did.append("door")
        now["has"].remove("key")
        return "It turns. You have to use both hands. The door opens just far enough, and the key won’t come out again."
    if item == "crowbar":
        return "Best not. It’s holding something up." if not thing.startswith(("tomb", "barrel")) else "That would be very rude."
    if item == "matches":
        return "It’s much too damp to burn, luckily."
    return "Nothing happens."


def _wake(now, n):
    """Push down one of the hands. After four, they either are in the right order, or they aren't."""
    if "awake" in now["did"]:
        return "The hand is down, and it’s going to stay down."
    if n in now["woken"]:
        return "That hand is down already."
    now["woken"].append(n)
    if len(now["woken"]) < 4:
        return ["You push the hand down, and it stays there. Something clicks, under the floor.", "It goes down. Click.", "It goes down. Click. There’s only one left."][len(now["woken"]) - 1]
    right = now["woken"] == order_of(now["plan"])
    if not right:
        now["woken"] = []
        return "There is a long sigh, and all four hands come up again. That wasn’t the right order."
    now["did"].append("awake")
    return "There is a long, slow noise, like somebody moving a wardrobe in the next house. A piece of the wall has gone. There’s a room behind it."


def unlock(village, numbers):
    """Turn the three wheels on the chest."""
    now = _now(village)
    if type(numbers) is not list or len(numbers) != 3 or any(type(n) is not int or not 0 <= n <= 9 for n in numbers):
        raise ValueError("there are three wheels, and they go from nought to nine")
    if now["room"] != "last" or now["done"]:
        raise ValueError("there is nothing here to open")
    plan = now["plan"]
    right = sum(number == plan["counts"][what] for number, what in zip(numbers, plan["lock"]))
    if right < 3:
        return ["It doesn’t open. None of the wheels felt right.", "It doesn’t open, but one of the wheels felt right.", "It doesn’t open, but two of the wheels felt right."][right]
    now["done"] = True
    text, what = FINDS[plan["find"]]
    village.passage["found"].append(dict(text=text, last=plan["last"], day=village.today().isoformat(), helped=now["helped"]))
    me = resident.you(village) if village.you else None
    family = [p for p in village.living() if p.last == plan["last"] and not p.you][:2]
    village.tell(NEWS[now["number"] % len(NEWS)].format(me=me.name if me else "Somebody", what=what, last=plan["last"]), "village", 6 if now["number"] == 0 else 3, family + ([me] if me else []))
    return f"It opens. {text}"


# -- a hint, if you want one --------------------------------------------------------------------
def _towards(now, room):
    """The next way to go, to get from here to there."""
    plan, here = now["plan"], now["room"]
    arch = {where: f"arch{n}" for n, where in enumerate(plan["ways"])}
    deep = {"well": ["well"], "crypt": ["well", "crypt"], "last": ["well", "crypt", "last"], "cold": ["cold"], "crossroads": []}
    path = {"cellar": ["cellar"], "tunnel": ["cellar", "tunnel"], "store": ["cellar", "tunnel", "store"], **{end: ["cellar", "tunnel", "crossroads"] + rest for end, rest in deep.items()}}
    to, at = path[room], path[here]
    step = to[len(at)] if to[:len(at)] == at else at[-2]
    return arch.get(step, step) if here == "crossroads" else step


def next_step(now):
    """What ought to be done next: (what to say, where, what to do there). What to do is the words that go in front of `use` or `unlock`."""
    did, plan = now["did"], now["plan"]
    if "barrel" not in did:
        return "Knock on all of the barrels. One of them won’t sound like the others.", "cellar", ("use", f"barrel{plan['hollow']}")
    if "lit" not in did:
        for what, room, said in (("lantern", "cellar", "You’ll want a light. There’s a lantern in the cellar."), ("matches", "cellar", "You’ll want something to light the lantern with. Try the shelf in the cellar."), ("oil", "store", "The lantern is empty. There may be something to put in it, through the low door.")):
            if f"took {what}" not in did:
                return said, room, ("use", what)
        if "filled" not in did:
            return "Choose the oil in your pockets, and then the lantern.", now["room"], ("use", "lantern", "oil")
        return "Choose the matches in your pockets, and then the lantern.", now["room"], ("use", "lantern", "matches")
    if "bucket" not in did:
        if "took crowbar" not in did:
            return "That crate needs something strong to open it. The writing in the store says which arch is cold, and it’s worth being cold for a minute.", "cold", ("use", "crowbar")
        if "crate" not in did:
            return "Now you can open the crate in the store. Choose the crowbar, and then the crate.", "store", ("use", "crate", "crowbar")
        if "took handle" not in did:
            return "There’s something in the crate, in the store.", "store", ("use", "handle")
        return "That handle fits the winch at the well. The writing in the store says which arch to take.", "well", ("use", "winch", "handle")
    if "door" not in did:
        if "took key" not in did:
            return "Have a look in the bucket, at the well.", "well", ("use", "key")
        return "Try the key in the iron door, at the well.", "well", ("use", "door", "key")
    if "awake" not in did:
        order = order_of(plan)
        if now["woken"] != order[:len(now["woken"])]:
            rest = next(n for n in range(4) if n not in now["woken"])
            return "You’ve started with the wrong one, in the crypt. Push the rest of the hands down, and they’ll all come up again.", "crypt", ("use", f"tomb{rest}")
        return f"Read the floor in the crypt again, and then do some sums with the dates. The {'first' if not now['woken'] else 'next'} is {plan['tombs'][order[len(now['woken'])]]['name']}.", "crypt", ("use", f"tomb{order[len(now['woken'])]}")
    if not now["done"]:
        what = plan["lock"]
        return f"Read the lid. You can go back and count {COUNTED[what[0]]}, if you didn’t. There are {MANY[plan['counts'][what[0]]]}.", "last", ("unlock", [plan["counts"][one] for one in what])
    return "", now["room"], ()


def think(village):
    now = _now(village)
    if now["done"]:
        raise ValueError("there is nothing left to work out")
    now["helped"] += 1
    return next_step(now)[0]


def page(village):
    now, (count, star) = current(village), tally(village)
    out = dict(now=None, found=village.passage["found"] if village.passage else [], count=count, star=star)
    if now:
        plan, room = now["plan"], now["room"]
        name, about = ROOMS[room]
        if room == "cellar" and "barrel" in now["did"]:
            about = "It’s cold, and it smells of beer and mice. There are four old barrels along the back wall, and one that has been hiding something."
        out["now"] = dict(number=now["number"], room=room, name=name, about=about, ways=[dict(to=to, name=says) for to, says in _ways(now)], things=[dict(key=key, name=says) for key, says in _things(now)], has=[dict(key=key, name=ITEMS[key] if key != "lantern" else "a lantern, lit" if "lit" in now["did"] else "a lantern, full of oil" if "filled" in now["did"] else "an empty lantern") for key in now["has"]],
                          did=now["did"], woken=now["woken"], done=now["done"], helped=now["helped"], signs=plan["signs"] if room == "crossroads" else [plan["signs"][plan["ways"].index(way)] for way in ("cold", "shed", "well")] if room == "store" else [], counts={what: n for what, n in plan["counts"].items() if dict(steps="tunnel", casks="store", hooks="cold", candles="crypt")[what] == room},
                          hollow=plan["hollow"] if "barrel" in now["did"] else -1, find=plan["find"] if now["done"] else -1, ledger=LEDGER.format(first=plan["first"], last=plan["last"]) if now["done"] else "")
    return out
