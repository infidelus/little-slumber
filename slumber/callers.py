"""
Hallowe'en, on your side of the door.

From four o'clock on the last day of October, eight people from the village come and knock,
dressed as something else. You can't see who they are, but you can see how tall they are and
which coat is showing at the bottom, and none of them can keep quiet for long. Guess who it
is before you hand anything over. All the clues are true, and everything that you need is on
the People page.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
OPENS = 16 * 60
CALLERS = 8
NAMES = 4                      # how many people it could be, each time
COSTUMES = {
    "ghost": "a ghost, in a sheet that has been ironed", "witch": "a witch, with a kitchen broom", "pumpkin": "a pumpkin, which would not go through the gate",
    "robot": "a robot, which was a fridge box until this afternoon", "mummy": "an Egyptian mummy, who has used all of the good bandages", "bat": "a bat, or possibly an umbrella",
    "skeleton": "a skeleton, with the bones in roughly the right order", "hedge": "a hedge. Nobody has asked why",
}
KNOCKS = ["Three knocks, and a rustle.", "Somebody has rung the bell, and then knocked in case it was broken.", "There is breathing behind the letterbox.", "A very small knock.",
          "Somebody is arguing with your gate.", "A knock, and a voice saying “You do it”.", "The knocker falls off. It is put back.", "A long knock, with a tune in it."]

# What gets said through the costume. The first is about what they are like, and the second about what they like doing.
SLIPS = {
    "chatty": "“Trick or treat! Isn’t it mild? It was mild last year. I said so then. I said so to everybody.”", "nosy": "“Trick or treat. Is that a new carpet? You had it delivered on Tuesday, in a green van.”",
    "kind": "“Trick or treat, but only if you can spare it. Would you like one of mine?”", "grumpy": "“Trick or treat. I don’t hold with it. Get on with it, then, it’s cold.”",
    "shy": "There is a long silence. Then a card comes out. It says “Trick or treat”, and “Sorry”.", "proud": "“Trick or treat. You’ll have noticed the costume. It won something, once.”",
    "dreamy": "“Trick or... look at the Moon. Sorry. What was I going to say?”", "tidy": "“Trick or treat. I have wiped my feet. Your mat was crooked, and now it isn’t.”",
    "daring": "“Trick! Definitely trick. I came over the roof.”", "honest": "“Trick or treat. I ought to tell you that I’ve already had one from next door.”",
    "early": "“Trick or treat. Is this going to take long? I’m up at five.”", "nightowl": "“Trick or treat. I’ve only just had breakfast.”",
}
MORE = {
    "vegetables": "“Would you like a leek? I’ve got one in here with me.”", "fishing": "“I’ve been standing on the bridge like this all day. Nothing bit.”", "birdwatching": "“Shh. There’s a tawny owl on your chimney. Don’t look.”",
    "bell-ringing": "“Pull the rope on your bell a bit harder. No, from the shoulder.”", "darts": "“I could hit that pumpkin from here. Double top.”", "painting": "“Orange is only red that has been talked out of it. I’m running low on both.”",
    "knitting": "“I made this myself. You can tell, because it has three sleeves.”", "baking": "“Are those shop ones? No, no, they’re fine. I’m sure that they’re fine.”", "model trains": "“I can’t stop. I’ve left the 4.15 in a tunnel.”",
    "metal detecting": "“There’s a ring-pull under your path. Two foot down. You’re welcome.”", "poetry": "“What rhymes with pumpkin? It’s quite urgent.”", "cribbage": "“Fifteen two, fifteen four, and a toffee makes six.”",
}
RIGHT = ["It is. {a} takes a toffee, and asks how you knew.", "Off it comes. It is {a}, who is very pleased, and rather hot.", "It is {a}, who says that everybody has guessed tonight, and that it must be the shoes.", "It is {a}. You both have a toffee."]
WRONG = ["It isn’t {b}. It is {a}, who will be telling people about this until Easter.", "It is {a}. {b} is standing behind you, and wondered whether you were going to say anything.", "It isn’t {b}. {a} takes two toffees, which is the rule.", "It was {a} all along. {b} will be told."]
VERDICTS = [(8, "All eight people who knocked on one door this Hallowe’en were recognised at once, and have asked for their money back on the costumes."), (5, "{n} of the eight people who went out in costume were recognised on the doorstep."),
            (2, "Only {n} of the eight people who went out in costume were recognised on the doorstep. It has been a very good year for sheets."), (1, "Only one of the eight people who went out in costume was recognised on the doorstep. It has been a very good year for sheets."),
            (0, "Eight people went out in costume, and nobody was recognised at all. One of them is thinking of staying like that.")]


def _tonight(village):
    today = village.today()
    return (today.month, today.day) == (10, 31) and village.minute % DAY >= OPENS


def _fits(village, p, caller):
    """Whether somebody could be the one under there, going by everything that there is to go on."""
    who = village.people[caller["who"]]
    return p.coat == who.coat and caller["trait"] in p.traits and p.hobby == who.hobby


def watch(village):
    """Called every ten minutes. They set out as it gets dark."""
    if not _tonight(village) or (village.callers and village.callers["year"] == village.today().year):
        return
    today = village.today()
    able = sorted((p for p in village.living() if p.age(today) >= 5 and not (p.guest or p.visiting or p.you) and p.hobby in MORE and any(t in SLIPS for t in p.traits)), key=lambda p: p.id)
    if len(able) < CALLERS:
        return
    dice, callers = random.Random(f"callers {village.seed} {today.year}"), []
    costumes, knocks = dice.sample(sorted(COSTUMES), CALLERS), dice.sample(KNOCKS, CALLERS)
    for n, who in enumerate(dice.sample(able, CALLERS)):
        caller = dict(who=who.id, costume=costumes[n], trait=dice.choice([t for t in who.traits if t in SLIPS]), knock=knocks[n], asked=False, guess=None)
        # The others are the people who are most like them, so long as there is something to tell them apart.
        others = [p for p in able if p is not who and not _fits(village, p, caller) and (p.age(today) < 16) == (who.age(today) < 16)]
        if len(others) < NAMES - 1:
            others = [p for p in able if p is not who and not _fits(village, p, caller)]
        order = sorted(others, key=lambda p: (-(2 * (p.coat == who.coat) + 2 * (caller["trait"] in p.traits) + (p.hobby == who.hobby) + (p.height == who.height)), dice.random()))
        names = [who.id] + [p.id for p in order[:NAMES - 1]]
        dice.shuffle(names)
        callers.append(dict(caller, names=names))
    village.callers = dict(year=today.year, day=village.minute // DAY, list=callers)


def here(village):
    """Whether there is anybody on the doorstep. The last of them goes home when you have guessed, or at midnight."""
    book = village.callers
    return bool(book) and book["day"] == village.minute // DAY


def left(village):
    return sum(c["guess"] is None for c in village.callers["list"]) if here(village) else 0


def _at_the_door(village, n):
    if not here(village):
        raise ValueError("there is nobody there. They only come on Hallowe’en")
    waiting = next((i for i, c in enumerate(village.callers["list"]) if c["guess"] is None), None)
    if waiting is None:
        raise ValueError("that was the last of them")
    if type(n) is not int or n != waiting:
        raise ValueError("they have gone on to the next house")
    return village.callers["list"][n]


def ask(village, n):
    """Say something to keep them talking."""
    _at_the_door(village, n)["asked"] = True
    return {}


def guess(village, n, who):
    caller = _at_the_door(village, n)
    if who not in caller["names"]:
        raise ValueError("it can’t be anybody but those four. The others are all indoors, with the lights off")
    caller["guess"] = who
    if not left(village):
        right = sum(c["guess"] == c["who"] for c in village.callers["list"])
        said = next(text for least, text in VERDICTS if right >= least)
        village.tell(said.format(n=words.NUMBERS[right]), "village", 4)
    return {}


def _seen(village, n, caller):
    who, done, people = village.people[caller["who"]], caller["guess"] is not None, village.people
    found = dict(n=n, costume=caller["costume"], dressed=COSTUMES[caller["costume"]], knock=caller["knock"], says=SLIPS[caller["trait"]], more=MORE[who.hobby] if caller["asked"] else "", coat=who.coat,
                 height=who.height, child=min(who.age(village.today()), 16), dog=bool(who.dog), names=[dict(id=i, name=people[i].name) for i in caller["names"]], done=done)
    if done:
        right = caller["guess"] == caller["who"]
        found.update(right=right, who=dict(id=who.id, name=who.name, first=who.first, coat=who.coat, hat=who.hat, height=who.height, age=who.age(village.today())),
                     after=(RIGHT if right else WRONG)[n % 4].format(a=who.first, b=people[caller["guess"]].first))
    return found


def page(village):
    """What is on the doorstep. Who it is stays on this side of things until you have guessed."""
    book = village.callers
    if not here(village):
        return dict(here=False, tonight=_tonight(village), callers=[], last=sum(c["guess"] == c["who"] for c in book["list"]) if book else None, year=book["year"] if book else None)
    seen = []
    for n, caller in enumerate(book["list"]):
        seen.append(_seen(village, n, caller))
        if caller["guess"] is None:
            break
    return dict(here=True, callers=seen, total=CALLERS, right=sum(c["guess"] == c["who"] for c in book["list"]), left=left(village))
