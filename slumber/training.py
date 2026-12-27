"""
Teaching a dog.

Nobody has told the dog what any of the words mean. You say one, and it does something, and
then it finds out what you thought of that. If there is a biscuit, it will be likelier to do
the same thing the next time that it hears the same word, whether or not it was the right
thing. So it is quite possible to teach a dog that “sit” means rolling over, and then it is
not the dog's fault.

That is all that is written down about it: for each word, how much the dog is inclined to do
each of the things that it knows how to do. If you live here and have a dog, it is yours.
If you haven't, somebody will lend you theirs.
"""
import random

from . import resident

DAY = 1440
WORDS = {"sit": "Sit", "lie": "Lie down", "paw": "Give me your paw", "roll": "Roll over", "speak": "Speak", "spin": "Turn round"}
# Everything it might do: what you see, and what the word would mean if the dog had got hold of the wrong end of it.
DOES = {
    "sit": ("{dog} sits down.", "sitting"), "lie": ("{dog} lies down.", "lying down"), "paw": ("{dog} gives you a paw.", "giving you a paw"), "roll": ("{dog} rolls right over.", "rolling over"),
    "speak": ("{dog} barks. Somebody indoors says “What?”", "barking"), "spin": ("{dog} turns all the way round.", "turning round"),
    "sniff": ("{dog} has found something interesting on the ground.", "sniffing"), "scratch": ("{dog} has an itch.", "scratching"), "off": ("{dog} goes to see about a pigeon, and comes back.", "going to look for a pigeon"),
}
SURE, USUALLY = .75, .5                    # how likely it has to be before the dog can be said to know it, or nearly
BISCUIT, PRAISE, NO, NOTHING = 4, 1.9, .3, .9       # what each of them does to how inclined it is
MOST = 60                                  # no dog is more certain than this about anything
BISCUITS = 20                              # in a day. After that it is only being polite
STAR = len(WORDS)
SAID = {
    "biscuit": ["{dog} thinks that it’s the best thing that has ever happened.", "It was gone before it arrived.", "{dog} will remember that.", "{dog} looks at the biscuit, and at you, and draws a conclusion."],
    "good": ["{dog} is very pleased, and leans on you.", "The tail knocks something over.", "{dog} would have liked a biscuit, but it’ll do.", "{dog} knew that already, but it’s nice to hear."],
    "no": ["{dog} is thinking about what went wrong.", "The ears go down, and come up again.", "{dog} looks behind, in case you meant somebody else.", "{dog} hadn’t thought of it as a mistake."],
}
FULL = "There aren’t any more biscuits today. “Good dog” still works, and doesn’t run out."


def _whose(village):
    """Yours, if you have one; or else the same one that you borrowed the last time; or else anybody's."""
    me = resident.you(village) if village.you else None
    if me and me.alive and me.dog:
        return me
    owners = [p for p in village.living() if p.dog and not p.guest and not p.you and not p.visiting and village.is_adult(p)]
    lent = village.training and village.training["lent"]
    return next((p for p in owners if p.id == lent), min(owners, key=lambda p: int(p.id[1:])) if owners else None)


def _new_dog(village, owner):
    """Every dog has one thing that it does whatever you say, and one that it doesn't see the point of."""
    dice = random.Random(f"dog {village.seed} {owner.id} {owner.dog}")
    always, never = dice.sample(sorted(WORDS), 2)
    leaning = {what: 1.8 if what == always else .7 if what == never else 1.0 for what in DOES}
    return dict(name=owner.dog, always=always, never=never, knows={word: dict(leaning) for word in WORDS}, n=0, day=-1, eaten=0, last=None, shown=False)


def _look(village):
    """(whose, the dog), without writing anything down."""
    owner = _whose(village)
    if not owner:
        return None, None
    dog = (village.training or {"dogs": {}})["dogs"].get(owner.id)
    return owner, dog if dog and dog["name"] == owner.dog else _new_dog(village, owner)


def _dog(village):
    owner, dog = _look(village)
    if not owner:
        raise ValueError("nobody has a dog at the moment")
    if not village.training:
        village.training = dict(dogs={}, lent=None, best=0)
    if not owner.you:
        village.training["lent"] = owner.id
    village.training["dogs"][owner.id] = dog
    today = village.minute // DAY
    if dog["day"] != today:
        dog["day"], dog["eaten"] = today, 0
    return owner, dog


def _chance(dog, word, what):
    knows = dog["knows"][word]
    return knows[what] / sum(knows.values())


def learnt(dog):
    """The words that it has got right."""
    return [word for word in WORDS if _chance(dog, word, word) >= SURE]


def _change(dog, much):
    word, what = dog["last"]["word"], dog["last"]["did"]
    knows = dog["knows"][word]
    knows[what] = round(max(.05, min(MOST, knows[what] * much)), 4)
    dog["last"]["answered"] = True


def say(village, word):
    """Say something to it, and see what it does. If you say nothing about the last thing, it draws its own conclusions."""
    if type(word) is not str or word not in WORDS:
        raise ValueError("no dog has ever known that one")
    owner, dog = _dog(village)
    if dog["last"] and not dog["last"]["answered"]:
        _change(dog, NOTHING)
    dog["n"] += 1
    knows = dog["knows"][word]
    did = random.Random(f"said {village.seed} {owner.id} {dog['name']} {dog['n']}").choices(list(knows), list(knows.values()))[0]
    dog["last"] = dict(word=word, did=did, answered=False)
    return DOES[did][0].format(dog=dog["name"])


def answer(village, how):
    """A biscuit, or a kind word, or the other kind."""
    if type(how) is not str or how not in SAID:
        raise ValueError("the dog doesn’t know what you mean")
    owner, dog = _dog(village)
    if not dog["last"] or dog["last"]["answered"]:
        raise ValueError(f"{dog['name']} hasn’t done anything yet")
    if how == "biscuit":
        if dog["eaten"] >= BISCUITS:
            raise ValueError(FULL[0].lower() + FULL[1:-1])
        dog["eaten"] += 1
    before, word = learnt(dog), dog["last"]["word"]
    _change(dog, {"biscuit": BISCUIT, "good": PRAISE, "no": NO}[how])
    now, name = learnt(dog), dog["name"]
    village.training["best"] = max(village.training["best"], len(now))
    said = random.Random(f"answered {village.seed} {owner.id} {dog['n']}").choice(SAID[how]).format(dog=name)
    if word in now and word not in before:
        said += f" And that’s it: {name} knows what “{WORDS[word].lower()}” means." + (" That’s all six." if len(now) == STAR else "")
    elif word in before and word not in now:
        said += f" {name} isn’t so sure about “{WORDS[word].lower()}” any more."
    return said


def show(village):
    """On the green, in front of everybody. Once for each dog."""
    owner, dog = _dog(village)
    if len(learnt(dog)) < STAR:
        raise ValueError(f"{dog['name']} isn’t ready for that")
    if dog["shown"]:
        raise ValueError("everybody has seen it, and some of them have seen it twice")
    dog["shown"] = True
    me = resident.you(village) if village.you else None
    if owner.you:
        text = f"{owner.name} and {dog['name']} did six tricks on the green, one after the other. {dog['name']} has been asked to do them again. {owner.first} hasn’t."
    else:
        text = f"{dog['name']}, who belongs to {owner.name}, did six tricks on the green, one after the other. {owner.first} had no idea."
        resident.noticed(village, owner, 9, f"{{me}} taught {dog['name']} six tricks")
    village.tell(text, "resident" if me else "village", 6, [owner] + ([me] if me and me is not owner else []))
    for person in village.living():
        if person.place == "green" or person is owner:
            person.mood += 5
    return text


def tally(village):
    best = village.training["best"] if village.training else 0
    return best, best >= STAR


def _thinks(dog, word):
    """What the dog thinks that a word means."""
    knows = dog["knows"][word]
    what = max(knows, key=knows.get)
    chance = _chance(dog, word, what)
    if chance < USUALLY:
        return dict(sure=0, right=False, text="It’s a noise that you make.")
    means = DOES[what][1]
    if what == word:
        return dict(sure=2 if chance >= SURE else 1, right=True, text="Knows it." if chance >= SURE else "Nearly has it.")
    return dict(sure=2 if chance >= SURE else 1, right=False, text=f"It means {means}. {'Somebody has been giving out biscuits for that.' if chance >= SURE else 'Or so it’s beginning to look.'}")


def page(village):
    owner, dog = _look(village)
    if not owner:
        return dict(dog=None, words=WORDS, star=tally(village)[1])
    last = dog["last"]
    return dict(dog=dog["name"], id=owner.id, yours=owner.you, owner=owner.first, lives=bool(village.you), words=WORDS, thinks={word: _thinks(dog, word) for word in WORDS}, knows=learnt(dog),
                left=BISCUITS - (dog["eaten"] if dog["day"] == village.minute // DAY else 0), waiting=bool(last and not last["answered"]), last=last and dict(word=last["word"], did=last["did"]),
                always=dog["always"] if dog["n"] >= 12 else "", does={what: means for what, (_, means) in DOES.items()}, star=tally(village)[1], shown=dog["shown"], ready=len(learnt(dog)) == STAR and not dog["shown"], full=FULL)
