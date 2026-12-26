"""Somebody to tea, if you live here.

A guest wants something, and will not say so. What they say is polite. What they look at is the truth: their eyes go
to several things, and keep going back to one of them. You have to do something about that one. A few people simply
say what they mean, which is quicker, and alarming.

Sooner or later what they want is to go home, and they can't until you say so. When a tea has gone well, whatever they
really came to say is said on the doorstep, with the coat on. It uses dice of its own, so that nothing else depends on it.
"""

import random

from . import dominoes, resident

DAY = 1440
OPENS, SHUTS = 9, 20           # nobody asks anybody to tea at midnight, whatever they may be thinking
ASKABLE = 6                    # how many people are suggested
SHORTEST, LONGEST = 4, 6       # how many things they want, the last of which is to go home
PATIENCE = 3                   # how many times they will try to leave before they just do
PLAIN = ("honest", "grumpy", "daring")
HOME = "clock"

# What they are looking at: what doing something about it is called, and how it is put when their glances are listed.
THINGS = {
    "cake": ("Offer them more cake", "the cake"), "pot": ("Fill up their cup", "the teapot"), "fire": ("Put another log on", "the fire"),
    "window": ("Ask who that was", "the window"), "picture": ("Tell them about the picture", "the picture"),
    "door": ("Shut the door properly", "the door"), HOME: ("Say you mustn’t keep them", "the clock"),
}
# What people say when they want it. None of it is any help.
POLITE = {
    "cake": ["Oh, I couldn’t possibly.", "I had a very big lunch.", "Did you make that yourself? No, no, I’m only asking."],
    "pot": ["No, I’m quite all right as I am.", "Don’t get up on my account.", "It does make you thirsty, talking. Not that I’m thirsty."],
    "fire": ["Isn’t it mild?", "I don’t feel the cold, as a rule.", "I’ll just keep my scarf on, if it’s all the same to you."],
    "window": ["I’m not one to look.", "You must see everything, from here. I shouldn’t like that at all.", "Go on, I’m listening. Go on."],
    "picture": ["You’ve got it very nice in here.", "You’ve certainly made it your own.", "I don’t know anything about art."],
    "door": ["Lovely and fresh in here, isn’t it?", "No, no, I like some air on my neck.", "It’s a proper old house, this. You can feel it."],
    HOME: ["There’s no hurry at all.", "Well.", "I’ve got all the time in the world, me.", "Anyway."],
}
BLUNT = {
    "cake": ["I’ll have that last slice, if you’re only going to look at it."], "pot": ["This cup’s been empty for some time."], "fire": ["It’s colder in here than it is out there, and I’ve been out there."],
    "window": ["Somebody’s just gone past with a ladder. Who’s that?"], "picture": ["What’s that supposed to be?"], "door": ["You’ve left the door open. I expect you know that."], HOME: ["Right. I’ve had enough now, and I’d like to go home."],
}
RIGHT = {
    "cake": ["“Well, if it’s only going to waste,” says {a}, and it doesn’t.", "{a} has a small piece, and then the other half of the small piece."], "pot": ["“Just half a cup,” says {a}, and holds it out until it is full.", "{a} says that you shouldn’t have, and drinks it before it is cool enough."],
    "fire": ["{a} says that there was no need, and moves the chair nearer to it.", "{a} takes the scarf off. It is a great compliment."], "window": ["You both look, and it takes a quarter of an hour, and neither of you will ever speak of it.", "{a} knows who it was, and where they had been, and what was in the bag."],
    "picture": ["{a} had thought that it was something else, and is very relieved.", "{a} says that it follows you round the room. You both try it."], "door": ["{a} says that it hadn’t been noticed, and gets some of the colour back.", "“Oh, was it open?” says {a}, whose hair has been moving."],
}
WRONG = {
    "cake": ["{a} eats it. It is slow work, and you both have to watch."], "pot": ["{a} now has two cups of tea to get through, and isn’t looking forward to either of them."], "fire": ["{a} goes a deeper red, and undoes one button."],
    "window": ["There was nobody going past. You both look at the road for some time."], "picture": ["You tell {a} about the picture. There turns out to be a good deal to say about it."], "door": ["You shut the door, and {a} looks at it as if it might have been locked."],
}
STUCK = "{a} had one arm in the coat. {a} takes it out again, and sits down."
OFF = ["“Is that the time?” says {a}, who has been looking at it for ten minutes.", "“Well, if you’re sure,” says {a}, from the gate."]
PUSHED = "{a} had only just got comfortable. “No, no,” says {a}, “I can see that you’re busy,” and goes home, and tells everybody how busy you are."
GAVE_UP = "{a} says, very suddenly, that there is something in the oven, and is gone. You find the scarf behind the cushion."
SAID = {
    "fond": ["“I think the world of {b}. I’d never say so. Don’t you say so, either.”", "“If anything happened to {b}, I don’t know what I’d do. Anyway. Lovely cake.”"],
    "cool": ["“I’ve never taken to {b}. Eleven years I’ve been nodding at {b}, and I’ve not meant one of them.”", "“You want to watch {b}. I’m not saying why. I’m saying it from here because I’ve got my coat on.”"],
    "neither": ["“I’ve had your trowel since the spring. I don’t want to talk about it.”", "“It wasn’t the cat that did that to your gate. That’s all I’m going to say.”"],
}


def _dice(village, game, what):
    return random.Random(f"company {village.seed} {game['day']} {game['who']} {what}")


def current(village):
    """The tea that is going on now, or that has finished today, so long as both of you are still here."""
    game = village.company
    if not game or not game["who"] or not village.you or game["you"] != village.you["id"] or game["day"] != village.minute // DAY or not resident.you(village).alive or not village.people[game["who"]].alive:
        return None
    return game


def _busy(village, person):
    return person.activity in dominoes.BUSY or person.activity.startswith("at ") or not person.place and person.activity == "hurrying home"


def _could(village, me, person):
    return person is not me and person.alive and village.is_adult(person) and person.home != me.home and not (person.guest or person.visiting)


def about(village):
    """Who would come if you asked them now, with whoever has been least often first."""
    me, been = resident.you(village), (village.company or {"been": {}})["been"]
    there = [p for p in village.living() if _could(village, me, p) and not _busy(village, p)]
    return sorted(there, key=lambda p: (been.get(p.id, 0), -p.relations.get(me.id, 0), p.id))[:ASKABLE]


def _why_not(village):
    if not OPENS <= village.minute % DAY / 60 < SHUTS:
        return "It is no time to be asking anybody to tea. Try between nine in the morning and eight at night."
    return "" if about(village) else "Everybody is busy, or says that they are. Try again in an hour or two."


def invite(village, pid):
    """They will be there as soon as they have pretended to think about it."""
    me, person = resident.at_home(village), village.people.get(pid) if type(pid) is str else None
    game = current(village)
    if game:
        raise ValueError("one of those a day is plenty" if game["over"] else "you have got company already")
    if not person or not _could(village, me, person):
        raise ValueError("they can’t come")
    if _why_not(village):
        raise ValueError(_why_not(village)[0].lower() + _why_not(village)[1:].rstrip("."))
    if _busy(village, person):
        raise ValueError(f"{person.first} would like to, but is busy")
    before = village.company or dict(been={}, well=0, best=False)
    game = dict(before, who=person.id, you=me.id, day=village.minute // DAY, wants=[], right=0, wrong=0, tries=0, over="", said="", tale=None)
    dice = _dice(village, game, "wants")
    some = [thing for thing in THINGS if thing != HOME]
    game["wants"] = dice.sample(some, dice.randint(SHORTEST, LONGEST) - 1) + [HOME]
    village.company = game
    village.you["errand"] = None
    for one in (me, person):
        village._send(one, me.home, "having a cup of tea", 60)
    return f"{person.first} says that it would be a nuisance, and then what time, and then is already in the chair."


def glances(village, game):
    """Everything they look at, in order. They go back to one thing more than to any other, and never look twice running."""
    turn = game["right"] + game["wrong"]
    dice, want = _dice(village, game, f"eyes {turn}"), game["wants"][0]
    others = dice.sample([thing for thing in THINGS if thing != want], 3)
    gaps = [others[0], others[1], others[2], others[0]]
    dice.shuffle(gaps)
    looks = []
    for i, other in enumerate(gaps):
        looks += [other] if i == 3 else [other, want]
    while looks[0] == looks[-1] or any(a == b for a, b in zip(looks, looks[1:])):
        dice.shuffle(looks)
    return looks


def _says(village, game):
    person, want, dice = village.people[game["who"]], game["wants"][0], _dice(village, game, f"words {game['right'] + game['wrong']}")
    return dice.choice((BLUNT if set(person.traits) & set(PLAIN) else POLITE)[want])


def _doorstep(village, game, dice):
    """What they came to say. If it is about somebody, it is true."""
    person = village.people[game["who"]]
    known = [q for q in village.living() if q.id in person.relations and not q.you and not (q.guest or q.visiting) and village.is_adult(q) and not village.related(person, q)]
    known.sort(key=lambda q: (-abs(person.relations[q.id]), q.id))
    if not known or abs(person.relations[known[0].id]) < 25:
        return dict(text=dice.choice(SAID["neither"]), about=None)
    about = known[0]
    return dict(text=dice.choice(SAID["fond" if person.relations[about.id] > 0 else "cool"]).format(b=about.first), about=about.id)


def _finish(village, game, how):
    me, person, dice = resident.you(village), village.people[game["who"]], _dice(village, game, "end")
    game["over"], game["wants"] = how, []
    game["been"][person.id] = game["been"].get(person.id, 0) + 1
    if how == "left":
        well = game["wrong"] == 0
        if game["wrong"] <= 1:
            game["tale"], game["well"], game["best"] = _doorstep(village, game, dice), game["well"] + 1, game["best"] or well
        resident.noticed(village, person, 14 if well else 8 if game["wrong"] == 1 else 3, "{me} knew just when to fill the pot" if well else "{me} gave them tea")
        text = f"{person.name} went to tea with {me.name}, and says that it was {'very nice indeed. Nobody can get any more out of either of them' if well else 'very nice' if game['wrong'] == 1 else 'very nice, considering'}."
    elif how == "pushed":
        resident.noticed(village, person, -5, "{me} got the coat before they had finished the cup")
        text = f"{person.name} went to tea with {me.name}, and was back before the kettle had cooled."
    else:
        resident.noticed(village, person, -3, "{me} would not let them go home")
        text = f"{person.name} went to tea with {me.name}, and thought for a time of living there."
    village.tell(text, "resident", 3, [me, person])
    for one in (me, person):
        if one.activity == "having a cup of tea":
            one.until = village.minute


def do(village, what):
    """Something about whatever you think that they are looking at."""
    resident.at_home(village)
    game = current(village)
    if type(what) is not str or what not in THINGS:
        raise ValueError("that isn’t done here")
    if not game or game["over"]:
        raise ValueError("there is nobody here")
    first, want, dice = village.people[game["who"]].first, game["wants"][0], _dice(village, game, f"done {game['right'] + game['wrong']}")
    if what == want:
        game["right"] += 1
        game["wants"].pop(0)
        if what == HOME:
            _finish(village, game, "left")
            text = dice.choice(OFF)
        else:
            text = dice.choice(RIGHT[what])
    else:
        game["wrong"] += 1
        if what == HOME:
            _finish(village, game, "pushed")
            text = PUSHED
        elif want == HOME:
            game["tries"] += 1
            text = STUCK
            if game["tries"] >= PATIENCE:
                _finish(village, game, "gave up")
                text = GAVE_UP
        else:
            text = dice.choice(WRONG[what])
    game["said"] = text.format(a=first)
    return game["said"]


def page(village):
    """Your front room, with somebody in it if there is. What they want is not mentioned, any more than it would be."""
    if not village.you or not resident.you(village).alive:
        return dict(here=False, away=bool(village.you))
    game, been = current(village), village.company or dict(been={}, well=0)
    out = dict(here=True, away=False, place=resident.you(village).home, came=sum(been["been"].values()), well=been["well"], on=False, over="", said="", why="", who=[], game=None)
    if game:
        p = village.people[game["who"]]
        out.update(on=not game["over"], over=game["over"], said=game["said"], right=game["right"], wrong=game["wrong"], tale=game["tale"],
                   guest=dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()), plain=bool(set(p.traits) & set(PLAIN))))
        if not game["over"]:
            out["game"] = dict(says=_says(village, game), looks=glances(village, game), names={key: name for key, (_, name) in THINGS.items()}, things=[[key, label] for key, (label, _) in THINGS.items()])
        return out
    out["why"] = _why_not(village)
    if not out["why"]:
        out["who"] = [dict(id=p.id, name=p.name, first=p.first, doing=p.activity, traits=p.traits, been=been["been"].get(p.id, 0)) for p in about(village)]
    return out


def wanted(village):
    """Whether it is worth mentioning on the front page: you live here, and nobody has been round yet today."""
    return bool(village.you) and resident.you(village).alive and not current(village) and not _why_not(village)
