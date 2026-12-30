"""Which of the people here are you most like?

Ten questions, all asked by somebody who lives here. Each answer belongs to one of the twelve ways that people can be, and
every one of those comes up three times, so that nobody starts with an advantage. The last question is about hobbies.
Whoever has got the most in common with your answers is who you are. Nothing is kept, and nobody in the village is told.
"""

import random

from . import words

# What happens, and what you'd do about it. Every answer has to make sense after "You’d", as well as by itself.
QUESTIONS = [
    ("The vicar has given you a marrow, and it’s enormous.", [("kind", "take it round to somebody who likes marrows"), ("honest", "say that you don’t like marrows"), ("proud", "say that yours was bigger"), ("dreamy", "draw a face on it, and give it a name")]),
    ("It’s six o’clock on a Sunday morning.", [("early", "be out already, telling the birds to hurry up"), ("nightowl", "only just be going to bed"), ("grumpy", "shout at whoever’s ringing that bell"), ("tidy", "have the washing on the line, in order of size")]),
    ("There’s a van outside, and nobody knows whose it is.", [("nosy", "need to walk past it, several times"), ("chatty", "ask the driver, and be there until lunch"), ("shy", "go home the other way, in case it said hello"), ("daring", "look in the back")]),
    ("Somebody wants to know what you think of their haircut.", [("honest", "tell them"), ("kind", "say that it’s lovely, and lend them a hat"), ("nosy", "ask how much it was"), ("grumpy", "say that there was nothing wrong with the old one")]),
    ("The bridge is shut, because they’re mending it.", [("daring", "jump"), ("grumpy", "write to the council, in capitals"), ("early", "have crossed it before they got there"), ("dreamy", "watch the water until they’d finished")]),
    ("There’s a party at the pub.", [("nightowl", "still be there when the chairs were on the tables"), ("shy", "stay in the kitchen, with the dog"), ("proud", "do your song again, whether or not anybody asked"), ("chatty", "talk to all of them, and then start again")]),
    ("You’ve found a five pound note on the green.", [("honest", "hand it in, and ask for a receipt"), ("nosy", "find out whose it was, and what it was for"), ("kind", "buy everybody a bun"), ("tidy", "iron it")]),
    ("You’re lost in the wood.", [("dreamy", "not notice until it got dark"), ("daring", "climb the tallest tree, and wave"), ("shy", "stay lost, sooner than ask"), ("early", "still be back in time for breakfast")]),
    ("Somebody’s coming to tea.", [("tidy", "hoover the garden path"), ("proud", "leave your silver cup where they’d have to ask about it"), ("chatty", "have told them everything before they sat down"), ("nightowl", "ask them to come at eleven, and mean at night")]),
    ("You’ve got a whole afternoon, and nothing to do.", [("vegetables", "metal detecting", "dig something up"), ("fishing", "birdwatching", "keep very still, and wait"), ("painting", "poetry", "make something that nobody asked for"),
                                                       ("knitting", "baking", "make something useful, more or less"), ("darts", "cribbage", "win a game of something"), ("bell-ringing", "model trains", "do something very complicated, exactly on time")]),
]
# The same ten again, for saying why.
WHENEVER = ["Given an enormous marrow", "At six on a Sunday morning", "If there was a strange van outside", "If somebody asked about their haircut", "If the bridge was shut",
            "At a party", "If you found five pounds", "Lost in the wood", "If somebody was coming to tea", "With a whole afternoon to yourself"]
YOUNGEST = 10


def _anybody(village):
    today = village.today()
    return sorted((p for p in village.living() if not (p.you or p.guest or p.visiting) and p.age(today) >= YOUNGEST), key=lambda p: int(p.id[1:]))


def _is(way):
    """What somebody is like, with a verb on the front if it hasn't got one."""
    text = words.TRAITS[way]
    return f"is {text}" if way in ("chatty", "dreamy", "early") else text


def _in_common(person, picked):
    """How much somebody has got in common with your answers. Being like them in both ways counts for more than twice in one."""
    ways = [sum(way in answer[:-1] for answer in picked) for way in person.traits]
    return sum(ways) + .7 * min(ways) + 1.4 * any(person.hobby in answer[:-1] for answer in picked)


def questions(village):
    folk = _anybody(village)
    dice = random.Random(f"alike {village.seed} {village.minute // 1440}")
    asking = dice.sample(folk, min(len(folk), len(QUESTIONS)))
    return dict(questions=[dict(text=text, answers=[answer[-1] for answer in answers], who=dict(id=asking[n % len(asking)].id, name=asking[n % len(asking)].name)) for n, (text, answers) in enumerate(QUESTIONS)])


def result(village, answers):
    """Who you are, given which answer you picked to each of the questions, as a row of figures."""
    if not (isinstance(answers, str) and len(answers) == len(QUESTIONS) and answers.isascii() and answers.isdigit() and all(int(a) < len(q[1]) for a, q in zip(answers, QUESTIONS))):
        raise ValueError("that is not an answer to any of the questions")
    picked = [q[1][int(a)] for a, q in zip(answers, QUESTIONS)]
    dice = random.Random(f"alike {village.seed} {answers}")
    order = sorted([(_in_common(p, picked), dice.random(), p) for p in _anybody(village)], key=lambda one: one[:2], reverse=True)
    most, least = order[0][2], order[-1][2]
    why = [dict(when=WHENEVER[n], you=picked[n][-1], them=_is(way)) for way in most.traits for n in [n for n, a in enumerate(picked) if way in a[:-1]][:1]]
    if most.hobby in picked[-1][:-1]:
        why.append(dict(when=WHENEVER[-1], you=picked[-1][-1], hobby=most.hobby))
    row = lambda p: dict(id=p.id, name=p.name, first=p.first)
    return dict(row(most), why=why, bit=row(order[1][2]), pinch=row(order[2][2]), least=dict(row(least), them=_is(least.traits[0])))
