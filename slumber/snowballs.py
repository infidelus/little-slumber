"""Snowballs, on foot, whenever there's enough snow lying.

All of the throwing is done in web/snowballs.js, and so is the dodging. This has what people say when they've been hit,
whether they're the sort to do something about it, and who has been hit so far.
"""

import random

from . import resident

ENOUGH = 1                           # how much snow there has to be before any of it can be picked up. The ground turns white at the same time
STAR = 10                            # different people
CHILD = ["Right! That’s it!", "You missed! You didn’t, but you nearly did.", "It’s gone down my neck!", "Do it again! No, don’t!", "I’m telling. I’m telling everybody. Come and see!",
         "I’ve got one with your name on it. I can’t spell your name.", "That was my good ear!", "I’m not even in your team!", "That one had a bit of grass in it.", "Wait, wait, I’m not ready. All right. Now."]
TINY = ["Again!", "Cold.", "I’m a snowman now."]
OLD = ["I’ve been waiting for that since 1962.", "You’ll regret that. I’ve got all afternoon.", "I was county champion. Stand still."]
VICAR = ["I shall turn the other cheek. While I’m turning it, you may want to run.", "The Lord is merciful. I’m off duty."]
WAYS = {
    "chatty": ["Well! I was only just saying that nobody ever throws anything at me. I’ll have to go back and tell them.", "That stopped me in the middle of a word. I’ve lost it now."],
    "nosy": ["Who threw that? I saw who threw that.", "I was watching you make it. I thought that it was for somebody else."],
    "kind": ["Oh, well done! Are your hands cold?", "Lovely shot. Have you had anything to eat?"],
    "grumpy": ["I came out for some peace.", "That’s going in a letter."],
    "shy": ["Oh! Was that for me? Thank you.", "I didn’t think that you’d noticed me."],
    "proud": ["This is a very good coat. It was.", "You were lucky. I was standing still."],
    "dreamy": ["Is it snowing? It’s only snowing on me.", "I think that a cloud’s just fallen off."],
    "tidy": ["I’d just brushed that.", "It isn’t even round."],
    "daring": ["Is that the best that you can do? Here.", "Stand there. No, there. Don’t move."],
    "honest": ["I didn’t like that. That was a good shot, though."],
    "early": ["You wouldn’t have got me before breakfast.", "I’ve been hit by three already. It’s been a good morning."],
    "nightowl": ["Now I’m awake.", "Is it morning? It feels like it’s morning now."]}
ANYBODY = ["Oi!", "I’ll remember that.", "Was that you?", "It’s gone in my pocket.", "Right. Where did I put my gloves?"]
MEEK = ("shy", "kind", "tidy")       # most of these won't throw one back


def _is_vicar(person):
    return person.job == "vicar"


def lying(village):
    return village.weather["snow"] > ENOUGH


def page(village):
    many, star = tally(village)
    return dict(lying=lying(village), hit=many, enough=STAR, star=star)


def tally(village):
    many = len(village.snowballs or [])
    return many, many >= STAR


def hit(village, who):
    """You've got somebody. Says what they think about it, and whether there's one on its way back."""
    person = village.people.get(who) if type(who) is str else None
    if not person or not person.alive or person.you:
        raise ValueError("there’s nobody there")
    if not lying(village):
        raise ValueError("there isn’t enough snow")
    if person.activity == "asleep":
        raise ValueError(f"{person.first} is asleep")
    first = who not in (village.snowballs or [])
    age, dice = person.age(village.today()), random.Random()                     # nothing that lasts depends on it, so it can be different every time
    if first:
        village.snowballs = (village.snowballs or []) + [who]
        resident.noticed(village, person, 2 if age < 16 else 1, "{me} got them with a snowball")
        if _is_vicar(person):
            me = resident.you(village) if village.you else None
            village.tell(f"Somebody has hit the vicar with a snowball. It was {me.name if me else 'a visitor'}, and the vicar has very good aim.", "village", 4, [p for p in (me, person) if p])
    if age < 5:
        lines, back = TINY, False
    elif age < 16:
        lines, back = CHILD, True
    elif _is_vicar(person):
        lines, back = VICAR, True
    else:
        lines = ANYBODY + [line for trait in person.traits for line in WAYS.get(trait, [])] * 2 + (OLD if age >= 70 else [])
        back = dice.random() < (0.25 if any(trait in MEEK for trait in person.traits) else 0.75)
    many, star = tally(village)
    return dict(name=person.first, says=dice.choice(lines), back=back, first=first, hit=many, star=star and first and many == STAR)
