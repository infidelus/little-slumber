"""The Last Bus: a game on a cassette, for the old computer that was in the jumble.

It's an adventure game of the old kind. It says where you are, and you type what you want to do about it, in two or
three words. Somebody in the village wrote it when they were fourteen, and has been hoping ever since that nobody would
find it.

You can't get stuck for good, and you can't die. Everything that you can pick up can be picked up again, nothing can be
used up in the wrong place, and there's always a hint.
"""

import re

from . import resident

FIRST, LAST = 1981, 1987             # when a person of fourteen would have had a computer like this one
FALLBACK = 1984
KEEP = 60                            # lines that are still on the screen
LONGEST = 60                         # letters that will fit on one line of it
TITLE = "THE LAST BUS"

# Each place: what it's called, what it's like, and which ways lead out of it.
ROOMS = {
    "shelter": ("In the bus shelter", "You fell asleep on the last bus, and it has gone home without you. There’s a bench, and a timetable, and rain that has only just stopped. The village green is to the east.", dict(e="green")),
    "green": ("On the village green", "The grass is wet, and there isn’t one light in one window. You can go west to the bus shelter, east to the street, south to the pond, or north to the church gate.", dict(w="shelter", e="street", s="pond", n="gate")),
    "pond": ("Beside the pond", "The pond is black, with a moon in it. A duck is asleep on one leg. The green is to the north.", dict(n="green")),
    "street": ("In the street", "The shop is shut. Outside it there’s a crisp machine, with its light on, and next to that there’s a phone box. The green is to the west, the pub yard is to the east, and a path goes south to the allotments.", dict(w="green", e="yard", s="allotments", **{"in": "phone"})),
    "phone": ("In the phone box", "It smells of other people’s chips. There’s a telephone, with a slot for money, and a notice on the wall. The only way is out.", dict(out="street")),
    "yard": ("In the yard behind the pub", "There are barrels, and a crate of empties, and a cat that has decided not to see you. The street is to the west.", dict(w="street")),
    "allotments": ("On the allotments", "There are rows and rows of cabbages, and a scarecrow standing over them with his arms out. You can go into the shed, or north to the street.", dict(n="street", **{"in": "shed"})),
    "shed": ("In the shed", "There are flowerpots, and string, and forty years of spiders. The way out is behind you.", dict(out="allotments")),
    "gate": ("At the church gate", "The churchyard is to the north, on the other side of the gate, and the green is to the south.", dict(s="green", n="churchyard")),
    "churchyard": ("In the churchyard", "The gravestones all lean the same way, as if they were listening. High above you, the church clock says five to twelve. The church door is to the north, and the gate is to the south.", dict(s="gate", n="church")),
    "church": ("In the church", "Your footsteps come back to you a moment later, as if they’d been somewhere. There’s an umbrella stand by the door, and a ladder going up into the tower. The way out is to the south.", dict(s="churchyard", out="churchyard", u="tower")),
    "tower": ("In the clock tower", "You’re behind the clock. It’s all wheels, and it ought to be ticking, and it isn’t. The ladder goes down.", dict(d="church")),
}
DARK = ("shed", "church", "tower")

# Each thing: what it's called, the words for it, what it looks like, and where it starts ("" is somewhere out of sight).
THINGS = {
    "coin": ("a 10p coin", "coin 10p money ten", "It’s the old, large sort. It’s still warm, so somebody was sitting on it.", ""),
    "radio": ("a small radio", "radio wireless transistor", "Somebody must have left it on the bus, and the driver has put it out here. It’s hissing to itself, so there must be a battery in it. You could open it.", "shelter"),
    "battery": ("a battery", "battery", "It’s a square one. If you put it on your tongue, it would tickle. You’re not going to do that.", ""),
    "torch": ("a torch", "torch flashlight lamp light", "It’s a rubber one.", ""),
    "crisps": ("a packet of crisps", "crisps packet crisp bag", "They’re salt and vinegar. You aren’t hungry, but you can think of somebody who might be.", ""),
    "net": ("a fishing net", "net", "It’s a child’s one, on a long bamboo pole.", "shed"),
    "can": ("an oil can", "can oilcan oil", "It’s the kind with a long thin spout. It’s nearly full.", "shed"),
    "key": ("a big iron key", "key", "It’s as long as your hand. There’s a label on it: PLEASE DO NOT THROW IN POND.", ""),
    "handle": ("a winding handle", "handle crank winder", "It’s iron, with a wooden grip, and it’s for winding something large.", ""),
    "mitten": ("a woolly mitten", "mitten glove", "It’s red, and it’s for a right hand. It has been chewed a little, by cogs.", ""),
}
# Things that stay where they are, and what you see if you look at them. Some of them change, and those are in _look_at.
SCENERY = {
    "shelter": {"bench seat": "", "timetable sign": "The last bus leaves at 11.54. The next one leaves tomorrow. At the bottom somebody has written: “It has to be tomorrow first.”", "rain": "It’s only just stopped, and it’s still thinking about it."},
    "green": {"grass": "It’s wet. Now your shoes are as well.", "window windows light lights": "They’re all dark. You can hear one person snoring, and it’s the same snore again and again."},
    "pond": {"duck": "It opens one eye, looks at you, and shuts it.", "pond water": "", "moon": "It hasn’t moved since you got here. That can’t be right."},
    "street": {"shop card window": "It’s shut. There’s a card in the window about a lost mitten, red, right hand. “He is cold without it,” it says.", "machine slot": "", "box phonebox telephone phone": "It’s red, and it has a light in it. You could go in."},
    "phone": {"telephone phone receiver": "It works. You could dial something. The only number that anybody has written on the wall is the speaking clock.", "notice wall": "“PARISH COUNCIL. If the church clock stops, then so does everything else. Would whoever has the key please put it back.”", "slot": "It gives you your money back, whatever you do. Everybody in the village knows about it."},
    "yard": {"barrels barrel": "They’re empty. You can tell by the cat, who’s sitting on one as if it were a drum.", "crate empties bottles": "", "cat": "It looks at the crate, and then at you, and then at nothing."},
    "allotments": {"cabbages cabbage": "One of them is enormous. It has a rope round it, and a sign: NOT YET.", "scarecrow": "", "shed": "The door isn’t locked, but it’s very dark in there."},
    "shed": {"flowerpots flowerpot pots pot": "There’s one inside another, all the way down, and then a spider.", "string": "It’s all in one knot.", "spiders spider": "They were here first."},
    "gate": {"goose": "", "gate": "It has been painted so many times that it’s mostly paint."},
    "churchyard": {"gravestones gravestone graves grave stones": "“HE SAID THAT HE WOULD ONLY BE A MINUTE,” says the nearest one.", "clock": "Five to twelve. It was five to twelve when you looked before.", "door church": ""},
    "church": {"stand umbrella umbrellas": "", "ladder": "It goes up through a hole in the ceiling.", "pews pew": "Somebody has carved a very small bus on one of them."},
    "tower": {"clock wheels wheel cogs cog": "", "ladder": "It’s a long way down, so you look at the clock instead."},
}
VERBS = {
    "go": "go walk run head climb enter leave", "look": "look l where", "examine": "examine x inspect read check search describe watch", "take": "take get grab pick fetch steal", "drop": "drop leavebehind throw", "carry": "inventory i inv carrying",
    "open": "open", "unlock": "unlock", "put": "put insert place", "give": "give feed offer", "use": "use try", "wind": "wind turn crank", "oil": "lubricate grease pour", "light": "switch press", "buy": "buy", "dial": "dial ring call telephone phone", "eat": "eat drink taste",
    "talk": "talk say speak shout ask hello", "fish": "fish", "wake": "wake stroke pat kiss hug", "sleep": "sleep wait z", "kick": "kick hit break smash attack kill fight", "help": "help ? commands verbs", "hint": "hint clue stuck", "score": "score", "again": "again g", "list": "list",
    "restart": "restart quit", "swear": "damn blast bother bloody", "please": "please", "thank": "thanks thank", "dance": "dance sing jump",
}
VERB = {word: verb for verb, words in VERBS.items() for word in words.split()}
WAYS = dict(n="n north", s="s south", e="e east", w="w west", u="u up upstairs upwards", d="d down downstairs downwards", out="out outside exit", **{"in": "in inside into"})
WAY = {word: way for way, words in WAYS.items() for word in words.split()}
CALLED = dict(n="north", s="south", e="east", w="west", u="up", d="down", out="out", **{"in": "in"})
SKIP = set("the a an my some to at of that this it its please very big large small old iron red woolly winding fishing wet".split())
NOUNS = {word for _, words, _, _ in THINGS.values() for word in words.split()} | {word for some in SCENERY.values() for words in some for word in words.split()}

POINTS = dict(coin=5, crisps=10, lit=15, goose=10, key=15, church=10, handle=5, mitten=5, scarecrow=5, oiled=10, wound=10)
HELP = ["Type what you want to do, in two or three words. LOOK, or EXAMINE BENCH. TAKE RADIO, or DROP it. GO EAST, or just E. OPEN, UNLOCK, PUT, GIVE, USE, WIND and DIAL are all worth trying. INVENTORY is what you’re carrying.",
        "SCORE says how you’re doing, HINT gives you a hint, and RESTART goes back to the beginning. You can’t die. I tried it with dying, and it wasn’t as good."]
ENDING = ["You wind until your arms ache. Something goes tick. Something else thinks about it, and goes tock.",
          "The wheels go round, and the hands move, and the church clock strikes twelve. You feel every one of them in your teeth.",
          "All over the village the lights come on, and then go off again, because it’s the middle of the night. But it’s tomorrow. Down on the green, two headlights are coming slowly round the pond.",
          "“You’re lucky,” says the driver. “This is the first one.”", "* YOU HAVE CAUGHT THE FIRST BUS *"]


# -- what is where --------------------------------------------------------------------
def _new():
    return dict(room="shelter", where={thing: place for thing, (_, _, _, place) in THINGS.items()}, done=[], moves=0, over=False, opened=False, hints=0, last="", log=[])


def _author(village):
    """Somebody who was fourteen at about the right time, and what year that was."""
    for person in sorted(village.living(), key=lambda p: p.id):
        year = int(person.born[:4]) + 14
        if FIRST <= year <= LAST and not (person.you or person.guest or person.visiting):
            return person.id, year
    return "", FALLBACK


def _record(village):
    if not village.adventure:
        who, year = _author(village)
        village.adventure = dict(game=None, finished=0, best=0, moves=0, who=who, year=year)
    return village.adventure


def score(game):
    return sum(POINTS[what] for what in game["done"])


def _dark(game):
    return game["room"] in DARK and not ("lit" in game["done"] and game["where"]["torch"] in ("me", game["room"]))


def _has(game, thing):
    return game["where"][thing] == "me"


def _here(game, thing):
    return game["where"][thing] in ("me", game["room"])


def _do(game, what):
    if what not in game["done"]:
        game["done"].append(what)


def ways(game):
    """The ways out that you can see."""
    found = ROOMS[game["room"]][2]
    return [way for way in ("n", "s", "e", "w", "u", "d", "in", "out") if way in found and not (way == "out" and "s" in found)]


def _list(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def describe(game):
    if _dark(game):
        return ["In the dark", "It’s so dark in here that you can’t see your own hands. You can still get out the way that you came in."]
    lines = list(ROOMS[game["room"]][:2])
    if game["room"] == "gate" and "goose" not in game["done"]:
        lines[1] += " In between there’s a goose, and it’s looking at you."
    if game["room"] == "tower" and "mitten" not in game["done"]:
        lines[1] += " There’s something red in the middle of it."
    if game["room"] == "allotments" and "scarecrow" in game["done"]:
        lines[1] += " He’s waving, with a red mitten on. He wasn’t waving before."
    there = [THINGS[thing][0] for thing in THINGS if game["where"][thing] == game["room"]]
    return lines + ([f"You can see {_list(there)}."] if there else [])


# -- hints ----------------------------------------------------------------------------
def _wanting(game, thing, name):
    """What to say if they need something that they've put down somewhere, or have walked past."""
    place = game["where"][thing]
    if place in ROOMS and place != game["room"]:
        called = ROOMS[place][0]
        return f"You’ll need {name}, and it’s {called[0].lower()}{called[1:]}. Go back there, and TAKE {thing.upper()}."
    return f"You’ll need {name}, and it’s right here. TAKE {thing.upper()}." if place in ROOMS else ""


def hint(game):
    """What to do next. The part in capitals always works, once you're in the right place."""
    done, where = game["done"], game["where"]
    if "lit" not in done:
        if not where["torch"]:
            return "Cats notice things. The one behind the pub has been looking at the same crate all night. EXAMINE CRATE."
        if not where["battery"]:
            return "A torch needs a battery. What else have you seen tonight that would have one in it? It was hissing. OPEN RADIO."
        return _wanting(game, "torch", "the torch") or _wanting(game, "battery", "the battery") or "You have found a torch, and you have found a battery. PUT BATTERY IN TORCH."
    if "goose" not in done:
        if "crisps" in done:
            return _wanting(game, "crisps", "the crisps") or "The goose at the church gate likes crisps. Everybody likes crisps. GIVE CRISPS TO GOOSE."
        if "coin" in done:
            return _wanting(game, "coin", "your 10p") or "There’s a machine in the street that would like your 10p. PUT COIN IN MACHINE."
        return "People sit on benches, and things fall out of their pockets. There’s a bench in the bus shelter. EXAMINE BENCH."
    if game["where"]["torch"] != "me":                                           # everything after this is in the dark
        return _wanting(game, "torch", "the torch")
    if "key" not in done:
        if where["net"] == "shed":
            return "The church is locked, and the key is in the pond. There’s something in the shed that would help you to get it out. TAKE NET."
        return _wanting(game, "net", "the net") or "Something is shining at the bottom of the pond, and you have a net. GET KEY."
    if "church" not in done:
        return _wanting(game, "key", "the key") or "You have the key, and there’s a door in the churchyard. UNLOCK DOOR."
    if "mitten" not in done:
        return "Go up the ladder in the church. There’s something in the clock that shouldn’t be there. TAKE MITTEN."
    if "oiled" not in done:
        return "The clock is as dry as a biscuit, and there’s an oil can in the shed. TAKE CAN." if where["can"] == "shed" else _wanting(game, "can", "the oil can") or "The clock is as dry as a biscuit. OIL CLOCK."
    if "handle" not in done:
        return "The clock has to be wound up. If you wanted to lose a handle, you’d put it in with some umbrellas. EXAMINE STAND."
    if "scarecrow" not in done:
        return _wanting(game, "mitten", "the mitten") or "You could wind the clock now, and that would be the end. But there’s a card in the shop window about that mitten, and somebody is cold without it. If you want every point, GIVE MITTEN TO SCARECROW."
    return _wanting(game, "handle", "the winding handle") or "Everything’s ready. Go up to the clock, and WIND CLOCK."


# -- doing things ------------------------------------------------------------------------
def _move(game, way):
    exits = ROOMS[game["room"]][2]
    if way not in exits:
        if way == "out" and len(exits) == 1:
            way = next(iter(exits))
        elif way == "in" and game["room"] == "churchyard":
            way = "n"
        else:
            return ["You can’t go that way." if way not in ("in", "out") else f"You’ll have to say which way. You can go {_list([CALLED[w] for w in ways(game)])}."]
    if _dark(game) and way == "u":
        return ["You can’t see anything to climb."]
    if game["room"] == "gate" and way == "n" and "goose" not in game["done"]:
        return ["The goose puts its head down, and opens its wings, and hisses. You find that you’re back where you were. It looks hungry, as well as everything else."]
    if game["room"] == "churchyard" and way == "n" and "church" not in game["done"]:
        return ["The church door is locked. The keyhole is big enough to look through, and there’s nothing to see."]
    game["room"] = exits[way]
    return describe(game)


def _search_bench(game):
    if "coin" in game["done"]:
        return ["There’s nothing else under it but chewing gum, and you’re leaving that."]
    game["where"]["coin"] = "me"
    _do(game, "coin")
    return ["You feel about underneath it. Chewing gum. Chewing gum. And a 10p, which you put in your pocket."]


def _search_crate(game):
    if game["where"]["torch"]:
        return ["There are only bottles in it now."]
    game["where"]["torch"] = "me"
    return ["You move some bottles, very quietly. Under them there’s a torch, and you take it. It doesn’t work, because it hasn’t got a battery. The cat looks away."]


def _look_at_pond(game):
    return ["There’s nothing in it now but the moon."] if "key" in game["done"] else ["Something is shining at the bottom, and it isn’t the moon. It’s too far down to reach with your hand."]


def _look_at_door(game):
    return ["It’s open."] if "church" in game["done"] else ["It’s oak, and it’s locked. It’s got a very large keyhole."]


def _look_at_stand(game):
    if "handle" in game["done"]:
        return ["There are only umbrellas in it now."]
    game["where"]["handle"] = "me"
    _do(game, "handle")
    return ["Umbrella, umbrella, umbrella. Winding handle! You take it, before anybody loses it again."]


def _look_at_clock(game):
    if "mitten" not in game["done"]:
        return ["There’s a red woolly mitten caught between two of the wheels. That would do it."]
    if "oiled" not in game["done"]:
        return ["There’s nothing stuck in it now, but it’s very dry. It squeaks when you breathe on it."]
    return ["It’s oiled, and it shines. All that it needs now is winding up. There’s a square hole for a handle."]


CHANGING = {
    "bench": _search_bench, "crate": _search_crate, "pond": _look_at_pond, "door": _look_at_door, "stand": _look_at_stand, "clock": _look_at_clock,
    "machine": lambda game: ["It’s empty now. You had the last packet."] if "crisps" in game["done"] else ["There’s one packet left, and it’s salt and vinegar. The slot says 10p."],
    "scarecrow": lambda game: ["He’s got two red mittens on, and he looks a good deal more cheerful. So would you."] if "scarecrow" in game["done"] else ["He has a turnip for a head, and an old school scarf. There’s a red mitten on his left hand, and nothing on his right. It looks cold, for straw."],
    "goose": lambda game: ["It’s eating crisps, and it doesn’t care about you any more."] if "goose" in game["done"] else ["It’s very large, and it’s very white, and it’s between you and the churchyard. It’s looking at your pockets."],
}


def _scenery(game, words):
    """Which of the things that stay put these words are about, if any of them are."""
    for names, text in SCENERY[game["room"]].items():
        named = names.split()
        if any(word in named for word in words):
            first = "door" if "church" in named else next((name for name in named if name in CHANGING), named[0]) if not text else named[0]
            return first, text
    return None, ""


def _thing(game, words, only=None):
    """Which thing somebody means: one that's here, if they can."""
    found = [thing for word in words for thing in THINGS if word in THINGS[thing][1].split()]
    return next((thing for thing in found if (only or _here)(game, thing)), None)


def _examine(game, words):
    if not words or words == ["around"]:
        return describe(game)
    if _dark(game) and not _thing(game, words, _has):
        return ["It’s too dark to see."]
    thing, (scene, text) = _thing(game, words), _scenery(game, words)
    if thing:
        if thing == "torch":
            return [THINGS[thing][2] + (" It’s on." if "lit" in game["done"] else " It would work, if it had a battery in it.")]
        if thing == "radio" and game["opened"]:
            return ["It isn’t hissing any more, because you’ve got its battery."]
        return [THINGS[thing][2]]
    if scene:
        return [text] if text else CHANGING[scene](game)
    return _nothing(game, words)


def _nothing(game, words):
    return ["You can’t see one of those here."] if any(word in NOUNS for word in words) else [f"I don’t know what “{' '.join(words)[:30]}” is." if words else "What, though?"]


def _take(game, words):
    if not words:
        return ["What do you want to take?"]
    if _dark(game):
        return ["You feel about in the dark, and touch something with a lot of legs. You need a light."]
    if words[0] in ("all", "everything"):
        there = [thing for thing in THINGS if game["where"][thing] == game["room"]]
        for thing in there:
            game["where"][thing] = "me"
        return [f"You take {_list([THINGS[thing][0] for thing in there])}."] if there else ["There’s nothing here to take."]
    thing = _thing(game, words)
    if thing:
        if _has(game, thing):
            return ["You’ve got it already."]
        game["where"][thing] = "me"
        return [f"You take {THINGS[thing][0]}."]
    room = game["room"]
    if room == "tower" and "mitten" in words + ["mitten"] * ("red" in words) and "mitten" not in game["done"]:
        game["where"]["mitten"] = "me"
        _do(game, "mitten")
        return ["You pull, and it pulls back, and then it comes out all at once. You have a woolly mitten. The clock still isn’t moving, but it looks more comfortable."]
    if room == "pond" and "key" not in game["done"] and any(word in ("key", "something", "shining") for word in words):
        return _fish(game)
    if room == "yard" and "torch" in words and not game["where"]["torch"]:
        return ["You can’t see one of those here."]
    if room == "street" and "crisps" in words and "crisps" not in game["done"]:
        return _pay(game)
    scene, _ = _scenery(game, words)
    if scene in ("cat", "duck", "goose"):
        return [f"The {scene} would rather that you didn’t, and it’s right."]
    if scene:
        return ["You had better leave that where it is."]
    return _nothing(game, words)


def _pay(game):
    if "crisps" in game["done"]:
        return ["It’s empty now. You had the last packet."]
    if not _has(game, "coin"):
        return ["You’ll need 10p for that."]
    game["where"].update(coin="gone", crisps="me")
    _do(game, "crisps")
    return ["The machine takes your 10p, and thinks. You give it a thump, because everybody does. Out comes a packet of crisps."]


def _open(game, words):
    if _dark(game):
        return ["It’s too dark to see."]
    if _thing(game, words) == "radio":
        if game["opened"]:
            return ["It’s empty."]
        game["opened"] = True
        game["where"]["battery"] = "me"
        return ["You open the back of it, and take out a square battery. It stops hissing. You hadn’t noticed how loud it was."]
    if _thing(game, words) == "torch":
        return _light(game)
    if _thing(game, words) == "crisps":
        return ["If you open them, then you’ll eat them. You know what you’re like."]
    scene, _ = _scenery(game, words)
    if scene == "door":
        return _unlock(game)
    if scene in ("crate", "stand", "bench"):
        return CHANGING[scene](game)
    if scene == "gate":
        return _move(game, "n")
    if scene == "shed":
        return _move(game, "in")
    return ["It doesn’t open."] if scene or _thing(game, words) else _nothing(game, words)


def _unlock(game):
    if game["room"] != "churchyard":
        return ["There’s nothing here to unlock."]
    if "church" in game["done"]:
        return ["It’s open already."]
    if not _has(game, "key"):
        return ["It’s locked, and you haven’t got the key."]
    _do(game, "church")
    return ["The key goes round with a noise like a dropped piano, and the door opens. Nobody wakes up. That’s how you can tell that something is wrong."]


def _light(game):
    if not _here(game, "torch"):
        return ["You haven’t got a torch."]
    if "lit" in game["done"]:
        return ["The torch is on, and you’re leaving it on."]
    if not _has(game, "battery"):
        return ["You click it on and off. Nothing happens. It needs a battery."]
    game["where"].update(battery="gone", torch="me")
    _do(game, "lit")
    return ["You put the battery in, and the torch comes on. The dark takes a step backwards."] + (describe(game) if game["room"] in DARK else [])


def _fish(game):
    if game["room"] != "pond":
        return ["There’s nothing here to fish in."]
    if "key" in game["done"]:
        return ["You catch the moon, but it runs out through the holes."]
    if not _has(game, "net"):
        return ["You roll your sleeve up, and put your arm in as far as it will go. It isn’t far enough. You need something with a long handle."]
    game["where"]["key"] = "me"
    _do(game, "key")
    return ["You reach down with the net, and stir about, and up it comes, with some weed and a very surprised snail. It’s a big iron key. You put the snail back."]


def _give(game, thing, words):
    scene, _ = _scenery(game, words)
    person = scene if scene in ("goose", "scarecrow", "duck", "cat") else {"gate": "goose", "allotments": "scarecrow", "pond": "duck", "yard": "cat"}.get(game["room"])
    if not person:
        return ["There’s nobody here to give it to."]
    if person == "goose" and "goose" in game["done"]:
        return ["The goose is busy."]
    if person == "goose" and thing == "crisps":
        game["where"]["crisps"] = "gone"
        _do(game, "goose")
        return ["You throw the crisps as far as you can. The goose looks at you, and at the crisps, and decides that you can wait. The way to the churchyard is clear."]
    if person == "scarecrow" and thing == "mitten":
        game["where"]["mitten"] = "gone"
        _do(game, "scarecrow")
        return ["You put the mitten on his cold hand. It fits. You turn round to go, and when you look back he’s waving. It’s probably the wind. There isn’t any wind."]
    return [{"goose": "The goose doesn’t want that. It wants something salty.", "scarecrow": "The scarecrow doesn’t need that. It’s his hand that’s cold.", "duck": "The duck opens one eye, and shuts it.", "cat": "The cat looks at it, and then washes a foot."}[person]]


def _oil(game):
    if game["room"] != "tower" or _dark(game):
        return ["There’s nothing here that needs oiling."]
    if not _has(game, "can"):
        return ["You haven’t got any oil."]
    if "mitten" not in game["done"]:
        return ["If you oil it now, you’ll only oil the mitten. You had better take that out first."]
    if "oiled" in game["done"]:
        return ["It’s so well oiled that it’s dripping on your shoe."]
    _do(game, "oiled")
    return ["A drop here, and a drop there, and one for luck. The wheels stop squeaking, and begin to shine."]


def _wind(game):
    if game["room"] != "tower" or _dark(game):
        return ["There’s nothing here to wind up. You could try the goose, but it’s been done."] if game["room"] == "gate" else ["There’s nothing here to wind up."]
    if "mitten" not in game["done"]:
        return ["You can’t. There’s something red and woolly caught in the wheels."]
    if "oiled" not in game["done"]:
        return ["It moves the width of one hair, and screams. It needs some oil."]
    if not _has(game, "handle"):
        return ["There’s a square hole for a handle, and you haven’t got the handle."]
    _do(game, "wound")
    game["over"] = True
    return ENDING


def _put(game, words):
    """Something in, or on, something else. Whatever it is, there's usually only one thing that you can have meant."""
    thing, scene = _thing(game, words, _has), _scenery(game, words)[0]
    if not thing:
        return _nothing(game, words) if not _thing(game, words) else ["You haven’t picked that up yet."]
    others = [word for word in words if word not in THINGS[thing][1].split()]
    if thing == "battery" or (thing == "torch" and "battery" in others):
        if "radio" in others and "torch" not in others:
            return ["You’ve only just got it out."]
        return _light(game)
    if thing == "coin":
        if game["room"] == "phone":
            return ["It goes in at the top, and comes out at the bottom. It always does. You’ve still got your 10p."]
        return _pay(game) if game["room"] == "street" else ["There’s nowhere here to put money."]
    if thing == "key" and game["room"] == "churchyard":
        return _unlock(game)
    if thing == "can" and game["room"] == "tower":
        return _oil(game)
    if thing == "handle" and game["room"] == "tower":
        return _wind(game)
    if thing == "net" and game["room"] == "pond":
        return _fish(game)
    if (thing, game["room"]) in (("crisps", "gate"), ("mitten", "allotments")) or scene in ("goose", "scarecrow"):
        return _give(game, thing, words)
    return ["That doesn’t do anything here."]


def _use(game, words):
    if not words:
        return ["What do you want to use?"]
    thing = _thing(game, words, _has)
    if thing == "torch":
        return _light(game)
    if thing == "radio":
        return ["It’s only hissing. You could open it."] if not game["opened"] else ["It hasn’t got a battery any more."]
    if thing:
        return _put(game, words)
    scene, _ = _scenery(game, words)
    if scene in ("telephone", "slot") and game["room"] == "phone":
        return _dial(game)
    if scene == "machine":
        return _pay(game)
    return ["You’d have to pick it up first."] if _thing(game, words) else ["You’ll have to say what you want to do with it."] if scene else _nothing(game, words)


def _dial(game):
    if game["room"] != "phone":
        return ["You’ll need to be in the phone box."] if game["room"] == "street" else ["There’s no telephone here."]
    return ["You ring the speaking clock. “At the third stroke,” it says, “it will be eleven fifty-five. Precisely.” You wait for a whole minute, and it says so again. It’s beginning to sound worried."]


def _drop(game, words):
    thing = _thing(game, words, _has)
    if not thing:
        return ["You aren’t carrying that."] if words else ["What do you want to drop?"]
    game["where"][thing] = game["room"]
    return [f"You put down {THINGS[thing][0]}."]


SAID = {
    "eat": ["It isn’t the time. According to the clock it’s never going to be the time."], "talk": ["You say so, out loud. Nobody answers. It’s that sort of village."], "sleep": ["You wait. It’s still five to twelve."], "wake": ["You had better not."],
    "kick": ["That isn’t the sort of game that I was trying to write."], "list": ["No peeking."], "swear": ["My mum is going to play this."], "please": ["That’s all right."], "thank": ["You’re welcome."], "dance": ["You do that, for a while. The moon watches."],
    "help": HELP,
}


def _obey(game, typed):
    """Works out what somebody meant. Gives the lines to print."""
    words = [word for word in re.findall(r"[a-z0-9?]+", typed.lower().replace("’", "").replace("'", "")) if word not in SKIP or typed.lower().strip() == word]
    if not words:
        return ["You’ll have to give me more to go on than that."]
    verb, rest = VERB.get(words[0]), words[1:]
    if words[0] in WAY and not rest:
        return _move(game, WAY[words[0]])
    if words[:2] == ["pick", "up"] or words[:2] == ["look", "at"]:
        rest = words[2:]
    if verb == "go" or (verb == "look" and rest and rest[0] in ("under", "behind", "inside", "in", "through", "on")):
        if verb == "look":
            return _examine(game, rest[1:])
        way = next((WAY[word] for word in rest if word in WAY), None) or next((way for way, there in ROOMS[game["room"]][2].items() if any(word in there or (len(word) > 3 and word in ROOMS[there][0].lower()) for word in rest)), None)
        if not way and "ladder" in rest:
            way = "u" if game["room"] == "church" else "d"
        if not way and (words[0] == "leave" or rest[:1] == ["back"]):
            way = "out"
        if words[0] == "leave" and _thing(game, rest, _has):
            return _drop(game, rest)
        return _move(game, way) if way else ["Which way?"]
    if verb == "look" or verb == "examine":
        return _examine(game, rest)
    if verb in ("light", "wind") and any(word in ("torch", "light", "on", "off") for word in rest) or words[0] in ("light", "torch"):
        return _light(game)
    if words[0] in ("oil", "oilcan"):
        return _oil(game)
    if verb == "phone" or words[0] in ("phone", "telephone"):
        return _dial(game)
    if verb == "take":                                                           # "get key with net" is about the key
        return _take(game, rest[:next((n for n, word in enumerate(rest) if n and word in ("with", "from", "using", "out", "off")), len(rest))])
    if verb == "drop":
        return _give(game, "crisps", rest) if game["room"] == "gate" and _thing(game, rest, _has) == "crisps" else _drop(game, rest)
    if verb == "put":
        return _drop(game, rest) if rest[:1] == ["down"] or rest[-1:] == ["down"] else _put(game, rest)
    if verb == "give":
        thing = _thing(game, rest, _has) or ("crisps" if words[0] == "feed" and _has(game, "crisps") else None)
        return _give(game, thing, rest) if thing else ["You haven’t got that to give."] if rest else ["What do you want to give?"]
    if verb == "carry":
        mine = [THINGS[thing][0] for thing in THINGS if _has(game, thing)]
        return [f"You’re carrying {_list(mine)}."] if mine else ["You aren’t carrying anything. You had a sandwich, but it’s still on the bus."]
    if verb == "buy":
        return _pay(game) if game["room"] == "street" else ["There’s nothing here to buy."]
    if verb == "hint":
        game["hints"] += 1
        return [hint(game)]
    if verb == "score":
        return [f"You have {score(game)} points out of 100, in {game['moves']} {'move' if game['moves'] == 1 else 'moves'}."]
    if verb == "eat" and _thing(game, rest) == "crisps":
        return ["You could, but you might wish that you hadn’t."]
    simple = dict(open=lambda: _open(game, rest) if rest else ["What do you want to open?"], unlock=lambda: _unlock(game), use=lambda: _use(game, rest), wind=lambda: _wind(game), oil=lambda: _oil(game), light=lambda: _use(game, [w for w in rest if w not in ("on", "off")]), dial=lambda: _dial(game), fish=lambda: _fish(game))
    if verb in simple:
        return simple[verb]()
    if verb in SAID:
        return SAID[verb]
    if any(word in NOUNS for word in words):
        return ["You’ll have to say what you want to do with it. You could EXAMINE it."]
    return [f"I don’t know how to “{words[0][:20]}”. HELP is a list of the things that I do know."]


# -- the computer ---------------------------------------------------------------------
def _lines(lines):
    """For the screen: who's saying each one, and which ones are only the name of a place."""
    places = {name for name, _, _ in ROOMS.values()} | {"In the dark"}
    return [["place" if line in places else "say", line] for line in lines]


def load(village):
    """Put the cassette in, or start it again from the beginning."""
    record = _record(village)
    game = record["game"] = _new()
    game["log"] = _lines(describe(game)) + [["say", "Type HELP if you want some help."]]


def _finish(village, record, game):
    points, first = score(game), not record["finished"]
    record["finished"] += 1
    if points > record["best"] or (points == record["best"] and game["moves"] < record["moves"]):
        record["best"], record["moves"] = points, game["moves"]
    if not first:
        return
    me, person = resident.you(village), village.people.get(record["who"])
    name = me.name if me else "A visitor"
    if person and person.alive:
        resident.noticed(village, person, 6, "{me} finished the game that they wrote when they were fourteen")
        village.tell(f"{name} has finished The Last Bus, a computer game that {person.first} wrote at the age of fourteen. {person.first} has asked, twice, and trying not to look as if it mattered, whether it was any good.", "village", 6, [p for p in (me, person) if p])
    else:
        village.tell(f"{name} has finished The Last Bus, a computer game that was on a cassette in the jumble. Whoever wrote it left the village years ago, and may still be waiting to hear.", "village", 6, [me] if me else [])


def enter(village, number, typed):
    """One line from the keyboard."""
    record = village.adventure
    game = record["game"] if record else None
    if not game:
        raise ValueError("there is no cassette in it")
    if type(number) is not int or number != len(game["log"]) + game["moves"]:
        raise ValueError("the computer has heard that one already")
    if type(typed) is not str or not typed.strip() or len(typed) > LONGEST or not typed.isprintable():
        raise ValueError(f"it only listens to one line at a time, and to {LONGEST} letters of it")
    typed = " ".join(typed.split())
    said = re.sub(r"[^a-z]", "", typed.lower())
    if said in ("restart", "quit"):
        return load(village)
    if game["over"]:
        lines = ["That’s the end of the tape. Type RESTART if you’d like to go round again."]
    else:
        again = VERB.get(said) == "again" and game["last"]
        before = list(game["done"])
        verb = VERB.get(re.split(r"\W+", (game["last"] if again else typed).lower().strip())[0])
        lines = list(_obey(game, game["last"] if again else typed))
        if not again:
            game["last"] = typed
        if verb not in ("help", "hint", "score", "carry"):
            game["moves"] += 1
        won = sum(POINTS[what] for what in game["done"] if what not in before)
        if won:
            lines.append(f"[{won} points]")
        if game["over"]:
            lines.append(f"You scored {score(game)} out of 100, in {game['moves']} moves.")
            if "scarecrow" not in game["done"]:
                lines.append("Somebody on the allotments still has one cold hand. There are more points for that.")
            _finish(village, record, game)
    game["log"] = (game["log"] + [["you", typed]] + _lines(lines))[-KEEP:]


def tally(village):
    record = village.adventure or {}
    return record.get("finished", 0), record.get("best", 0) >= 100


def current(village):
    """A game that has been begun, and isn't finished."""
    game = (village.adventure or {}).get("game")
    return game if game and game["moves"] and not game["over"] else None


def page(village):
    record = village.adventure
    who, year = (record["who"], record["year"]) if record else _author(village)
    person, game = village.people.get(who), record["game"] if record else None
    seen = None
    if game:
        dark = _dark(game)
        seen = dict(number=len(game["log"]) + game["moves"], log=game["log"], room="dark" if dark else game["room"], called=describe(game)[0], done=game["done"], over=game["over"], score=score(game), moves=game["moves"], ways=ways(game),
                    there=[] if dark else [thing for thing in THINGS if game["where"][thing] == game["room"]])
    return dict(title=TITLE, author=dict(id=who, name=person.name, first=person.first) if person else None, year=year, game=seen, finished=record["finished"] if record else 0, best=record["best"] if record else 0, longest=LONGEST)
