"""
Valentine's Day.

On the 14th of February there are six valentines in the postbag, and nobody has put a name on any
of them, because you aren't supposed to. There is a verse in each one, and every word of it is true,
so it can be worked out who it's for. Then they all go through letterboxes, right or wrong, and
whoever gets one will think differently about whoever sent it. Now and then the wrong one works better.

You can also send one yourself, to anybody you like, and make up the verse.
Everything here uses dice of its own, so that nothing else depends on it.
"""
import random

from . import missed, resident

DAY = 1440
OPENS = 8 * 60
CARDS, STREET = 6, 8           # how many there are, and how many people they might be for
MOST_PAST = 12
DESIGNS = ["heart", "ducks", "potato", "snail", "flowers", "cat"]

# Two lines for something that they do, and two lines for something that you can see from here.
HOBBY = {
    "vegetables": ("You talk to your leeks, and I wish I were one.", "I would stand in a row, and I’d lean to the sun."), "fishing": ("You’ve stood on the bridge with your line in since three.", "There’s only one thing that you’ve caught, and it’s me."),
    "birdwatching": ("You look at the treetops, and never at me.", "I’ve thought about standing all day in a tree."), "bell-ringing": ("On Sundays you pull, and the whole village hears.", "My heart has gone ding, and so have both my ears."),
    "darts": ("You stood at the line, and you squinted, and threw.", "It went in the wall. I was looking at you."), "painting": ("You’ve painted the pond every week since last spring.", "I could stand by the edge, if you need a new thing."),
    "knitting": ("You’ve made something long, and nobody knows what.", "If it’s got any arms, I would wear it a lot."), "baking": ("Your sponge didn’t rise, and you cried on the tin.", "I ate the whole thing, and it’s still settling in."),
    "model trains": ("Your trains run to time, and you wave a small flag.", "I’d travel with you, and I’d carry your bag."), "metal detecting": ("You walk up the field, going beep, in the rain.", "I dropped you a ring-pull. I’ll drop one again."),
    "poetry": ("You do this yourself, and you do it for fun,", "so please don’t send back the mistakes in this one."), "cribbage": ("You count to fifteen, and then start it again.", "I’d let you win sometimes. Say, nine out of ten."),
}
TRAIT = {
    "chatty": ("You talked about drainage from seven till ten.", "I didn’t hear much. Will you tell me again?"), "nosy": ("You know what I bought, and you know what I paid.", "I leave all my curtains undrawn, I’m afraid."),
    "kind": ("You lent me a ladder I don’t need at all.", "I’ve had it since August. It’s up in my hall."), "grumpy": ("You’ve told me you don’t hold with flowers, or spring,", "or birthdays, or cards. So I’ve sent you this thing."),
    "shy": ("You crossed the whole green so you needn’t say hello.", "I waved from the pond. I just thought you should know."), "proud": ("You won second prize, and you’ve told me, and how.", "You’ve told me nine times. I could tell it by now."),
    "dreamy": ("You walked into me, looking up at a cloud.", "I’ve thought of it since, and I’ve said it out loud."), "tidy": ("You iron your tea towels, the backs and the fronts.", "I’ve crumpled all mine. Come and tell me off, once."),
    "daring": ("You swam to the far bank, because of a bet.", "I held both your socks, and I’m holding them yet."), "honest": ("You told me my haircut was “brave”, and walked on.", "I’ve grown it out since, and the worst of it’s gone."),
    "early": ("You’re up before birds are. I’ve set my alarm", "to see you go by with a loaf on your arm."), "nightowl": ("Your light is still on when it’s quarter to two.", "I know, because I can’t sleep either. Can you?"),
}
HAT = {
    "a flat cap": ("I’d know your flat cap if I saw it in space.", "It goes with your ears, and the rest of your face."), "a bobble hat": ("The bobble goes first, and then you come along,", "and all of the birds get the words of it wrong."),
    "no hat at all": ("You never wear hats, so I’ve seen all your hair.", "I counted it, once, in the queue for the fair."), "a straw hat": ("You wear a straw hat, though there’s frost on the way.", "A horse had a bit of it, only today."),
}
COAT = {
    "red": ("Your coat is as red as a postbox. I’ve tried,", "but I can’t get an envelope in at the side."), "green": ("Your coat is so green that you’re lost by a hedge.", "I told this to one, for an hour, by the edge."),
    "blue": ("Your coat is bright blue, like a sky. It’s a shame", "that the sky over here isn’t ever the same."), "mustard": ("I look for your coat, which is mustard, and bright.", "I’d find it in fog. I have found it at night."),
    "plum": ("Your coat is the colour of plums. I’ve got through", "a whole crate of plums since, from thinking of you."), "grey": ("Your coat is as grey as a very nice cloud.", "I’d say so in person, but not in a crowd."),
}
HEIGHT = {
    "short": ("You can’t reach the top shelf. I’ve noticed you try.", "I’ve moved all the good biscuits down. That is why."), "middling": ("You aren’t very tall, and you aren’t very small.", "You’re just the right height to see over my wall."),
    "tall": ("I’ve looked up at you since we met at the fair.", "You’re tall. Is it nice? Is it colder up there?"),
}
VERSES = {"hobby": HOBBY, "trait": TRAIT, "hat": HAT, "coat": COAT, "height": HEIGHT}
KNOWN = {"chatty": "talks a lot", "nosy": "looks in people’s bins", "kind": "would lend you a ladder", "grumpy": "disapproves of most things", "shy": "avoids small talk", "proud": "has won things", "dreamy": "looks at clouds", "tidy": "irons tea towels",
         "daring": "once swam the river", "honest": "says what they think", "early": "gets up early", "nightowl": "stays up late"}

RIGHT = ["{a} read it four times, and then once more in case. It was from {b}, who was behind a hedge.", "{a} knew the writing at once. It was {b}’s, and it had been gone over twice.", "It was from {b}. {a} has put it on the mantelpiece, behind the clock, where everybody will find it.",
         "{a} went straight round to {b}’s, and then couldn’t think of anything to say, and borrowed some sugar.", "It was from {b}, who asked {a} what was in the post today, in a very high voice.", "{a} has gone the colour of a postbox. So has {b}, who sent it."]
WRONG = ["It was meant for {c}. {a} thinks that it’s lovely, and has gone to thank {b}, who hasn’t liked to say.", "It was from {b}, and for {c}. {a} has read it out in the shop, to everybody, including {c}.",
         "It was {b}’s, for {c}. {a} doesn’t recognise a word of it, but has decided to try and be more like that.", "{b} saw {a} open it, and lay down on the grass. It was for {c}."]
SPREE = ["All six of this year’s valentines went to the right people. The postie says that it’s a first.", "Six valentines were delivered this morning, with no names on, and all of them got there. Six people are humming."]
MUDDLE = ["Six valentines were delivered this morning, with no names on, and {n} of them went to the right house. The rest are causing a lot of interest.", "There were no names on the valentines this year. {n} of the six got to the right person, and some of the others have done better than expected."]

# Yours. Any first line will go with any second, and so on, and all the rhymes are the same one.
MINE = [
    ["Roses are red,", "Turnips are round,", "The kettle has boiled,", "It’s cold on the green,", "The bus didn’t come,", "Sheep are quite nice,", "My chimney is swept,"],
    ["and violets are blue.", "and ducks go in two by two.", "and I’ve got the flu.", "and so is the view.", "and I’m number two in the queue.", "and nobody knew.", "and there’s mud on my shoe."],
    ["I’ve thought about this,", "I’ve asked all the cats,", "I haven’t got long,", "I’m not very good at it,", "I’ve looked in the shed,", "I went for a walk,", "They’re all very well,"],
    ["and I’d rather have you.", "and the best one is you.", "but I made this for you.", "and there’s nothing like you.", "and I thought about you.", "and I’ve saved you a pew.", "so I’ve put in some glue."],
]
ANSWERS = {
    "chatty": "{a} has told everybody, and has done the voice.", "nosy": "{a} has held it up to the light, and sniffed it.", "kind": "{a} is worried about whoever didn’t get one.", "grumpy": "{a} doesn’t hold with it, and has put it somewhere safe.",
    "shy": "{a} read it behind the door, and hasn’t come out yet.", "proud": "{a} isn’t surprised, but is very pleased.", "dreamy": "{a} read it, and then walked into the pond.", "tidy": "{a} has corrected the commas, and framed it.",
    "daring": "{a} read it out from the top of the bus shelter.", "honest": "{a} says that it doesn’t scan, and that it’s the nicest thing that has come all year.", "early": "{a} found it before it was light, and has been smiling since.", "nightowl": "{a} got up at noon, and found it, and thought that it was still a dream.",
}


# -- setting it up ----------------------------------------------------------------------------
def _said(p):
    """The things about somebody that could go in a verse."""
    return dict(hobby=p.hobby, trait=next((t for t in p.traits if t in TRAIT), ""), hat=p.hat, coat=p.coat, height=p.height)


def _able(village):
    """Any grown-up who lives here and is not you."""
    today = village.today()
    return sorted((p for p in village.living() if p.age(today) >= 18 and not (p.guest or p.visiting or p.you)), key=lambda p: p.id)


def _admirer(village, p, able, taken):
    """Whoever would send this person one. If they are married, it had better be who they are married to."""
    if p.partner:
        return next((q for q in able if q.id == p.partner and q.id not in taken), None)
    fond = [q for q in able if q.id not in taken and village._might_court(q, p)]
    return max(fond, key=lambda q: (q.relations.get(p.id, 0), q.id)) if fond else None


def _ways(cards, street, taken=()):
    """How many ways there are of delivering them so that every word is true. It stops counting at two."""
    if len(taken) == len(cards):
        return 1
    found = 0
    for n, house in enumerate(street):
        if n not in taken and _fits(cards[len(taken)], house):
            found += _ways(cards, street, (*taken, n))
            if found > 1:
                break
    return found


def _fits(clues, house):
    return all(house[kind] == what for kind, what in clues)


def _post(village):
    """Six cards, and eight people that they might be for. There is only one way of doing it."""
    today = village.today()
    dice, able = random.Random(f"valentines {village.seed} {today.year}"), [p for p in _able(village) if p.hobby in HOBBY and _said(p)["trait"]]
    best = None
    for _ in range(300):
        street = dice.sample(able, STREET) if len(able) >= STREET else []
        taken, pairs = set(), []
        for p in street:
            admirer = _admirer(village, p, able, taken) if len(pairs) < CARDS else None
            if admirer:
                taken.add(admirer.id)
                pairs.append((p, admirer))
        if len(pairs) < CARDS:
            continue
        said = [_said(p) for p in street]
        for _ in range(12):
            clues = []
            for p, _who in pairs:
                own = _said(p)
                clues.append([[kind, own[kind]] for kind in (dice.choice(("hobby", "trait")), dice.choice(("hat", "coat", "height")))])
            # The harder ones say two things about what can be seen, and nothing else.
            for n in dice.sample(range(CARDS), 3):
                own = _said(pairs[n][0])
                clues[n] = [[kind, own[kind]] for kind in dice.sample(("hat", "coat", "height"), 2)]
            if _ways(clues, said) == 1:
                several = sum(sum(_fits(c, house) for house in said) > 1 for c in clues)
                if not best or several > best[0]:
                    best = several, street, pairs, clues
        if best and best[0] >= 3:
            break
    if not best:
        return None
    _several, street, pairs, clues = best
    order = dice.sample(range(CARDS), CARDS)
    designs = dice.sample(DESIGNS, CARDS)
    return dict(year=today.year, street=[p.id for p in dice.sample(street, STREET)], done=False,
                cards=[dict(to=pairs[n][0].id, sender=pairs[n][1].id, clues=clues[n], design=design, went="") for n, design in zip(order, designs)])


# -- what happens -----------------------------------------------------------------------------
def is_today(village):
    today = village.today()
    return (today.month, today.day) == (2, 14)


def is_open(village):
    """While the cards are here, and haven't gone."""
    book = village.valentines
    return bool(is_today(village) and book and book["now"] and book["now"]["year"] == village.today().year and not book["now"]["done"])


def watch(village):
    """Every ten minutes."""
    book, year = village.valentines, village.today().year
    if book and book["now"] and (book["now"]["year"] != year or not is_today(village)):
        now = book["now"]
        right = sum(card["went"] == card["to"] for card in now["cards"]) if now["done"] else -1
        book["past"] = (book["past"] + [dict(year=now["year"], right=right)])[-MOST_PAST:]
        book["now"] = None
    if is_today(village) and village.minute % DAY >= OPENS and not (book and (book["now"] or any(p["year"] == year for p in book["past"]))):
        now = _post(village)
        if now:
            village.valentines = dict(now=now, past=book["past"] if book else [], sent=book["sent"] if book else [])


def deliver(village, where):
    """All six at once, because the postie only comes round the once."""
    if not is_open(village):
        raise ValueError("there aren’t any to deliver")
    now, people = village.valentines["now"], village.people
    if type(where) is not list or len(where) != CARDS or any(type(who) is not str or who not in now["street"] for who in where):
        raise ValueError("every card has to go to somebody")
    if len(set(where)) < CARDS:
        raise ValueError("nobody can have two. It would only cause talk")
    for card, who in zip(now["cards"], where):
        card["went"] = who
        got, sender, meant = people[who], people[card["sender"]], people[card["to"]]
        if got is meant:
            village.recall(got, sender, 12, f"{sender.first} sent a valentine")
            village.recall(sender, got, 6, f"{got.first} kept the valentine")
        elif got is not sender:
            village.recall(got, sender, 9, f"{sender.first} sent a valentine, or seemed to")
    now["done"] = True
    right = sum(card["went"] == card["to"] for card in now["cards"])
    dice = random.Random(f"letterbox {village.seed} {now['year']}")
    word = ["none", "one", "two", "three", "four", "five"]
    village.tell(dice.choice(SPREE) if right == CARDS else dice.choice(MUDDLE).format(n=word[right]).replace(". none", ". None").replace(". one", ". One").replace(". two", ". Two").replace(". three", ". Three").replace(". four", ". Four"), "romance", 6, [people[who] for who in where[:2]])
    return dict(ok=True, right=right)


def send(village, who, verse, signed):
    """One of your own. It can go to anybody grown up, and you needn't say that it was you."""
    if not is_today(village):
        raise ValueError("it isn’t Valentine’s Day")
    if type(who) is not str or who not in {p.id for p in _able(village)}:
        raise ValueError("there is nobody of that name to send it to")
    if type(verse) is not list or len(verse) != len(MINE) or any(type(n) is not int or not 0 <= n < len(lines) for n, lines in zip(verse, MINE)):
        raise ValueError("that isn’t how it goes")
    if type(signed) is not bool:
        raise ValueError("either it’s signed or it isn’t")
    year, book = village.today().year, village.valentines or dict(now=None, past=[], sent=[])
    if book["sent"] and book["sent"][-1]["year"] == year:
        raise ValueError("you have sent one. Two would look desperate")
    me, p = resident.you(village), village.people[who]
    if signed and not me:
        raise ValueError("nobody knows who you are, so there isn’t much point in signing it")
    book["sent"] = (book["sent"] + [dict(year=year, who=who, name=p.name, verse=list(verse), signed=signed)])[-MOST_PAST:]
    village.valentines = book
    p.mood += 10
    if signed:
        resident.noticed(village, p, 10, "{me} sent a valentine")
    else:
        village.tell(f"{p.name} has had a valentine from nobody, and is looking at everybody.", "romance", 4, [p])
    return dict(ok=True, said=_answer(p))


def _answer(p):
    return next((ANSWERS[t] for t in p.traits if t in ANSWERS), "{a} has put it on the mantelpiece.").format(a=p.first)


# -- for the browser --------------------------------------------------------------------------
def _face(village, p):
    return dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()))


def page(village):
    book, people, today = village.valentines or dict(now=None, past=[], sent=[]), village.people, village.today()
    past = [dict(p, text="" if p["right"] >= 0 else missed.line(village, "valentines", p["year"])) for p in book["past"][::-1]]
    now, found = book["now"], dict(today=is_today(village), open=is_open(village), past=past, cards=[], street=[])
    sent = next((s for s in book["sent"] if s["year"] == today.year), None)
    if found["today"]:
        found.update(lines=MINE, neighbours=[[p.id, p.name] for p in sorted(_able(village), key=lambda p: (p.first, p.last))], me=bool(resident.you(village)),
                     sent=dict(name=sent["name"], verse=[MINE[n][line] for n, line in enumerate(sent["verse"])], signed=sent["signed"], said=_answer(people[sent["who"]])) if sent else None)
    if not found["today"] or not now or now["year"] != today.year:
        return found
    for who in now["street"]:
        p = people[who]
        found["street"].append(dict(_face(village, p), hobby=p.hobby, known=KNOWN[_said(p)["trait"]], hatted=p.hat, tall=p.height))
    for n, card in enumerate(now["cards"]):
        shown = dict(design=card["design"], verse=[line for kind, what in card["clues"] for line in VERSES[kind][what]])
        if now["done"]:
            a, b, c = people[card["went"]], people[card["sender"]], people[card["to"]]
            dice = random.Random(f"opened {village.seed} {now['year']} {card['design']}")
            words = f"It was from {b.first}, and for {c.first}. {b.first} has never had one before, and has been told that it doesn’t count." if a is b else (RIGHT[(n + village.seed) % len(RIGHT)] if a is c else dice.choice(WRONG)).format(a=a.first, b=b.first, c=c.first)
            shown.update(went=a.id, to=a.name, right=a is c, said=words)
        found["cards"].append(shown)
    return found


def tally(village):
    """How many have got to the right person, and whether all six ever have in one year."""
    book = village.valentines or dict(now=None, past=[])
    years = [p["right"] for p in book["past"] if p["right"] > 0]
    if book["now"] and book["now"]["done"]:
        years.append(sum(card["went"] == card["to"] for card in book["now"]["cards"]))
    return sum(years), CARDS in years
