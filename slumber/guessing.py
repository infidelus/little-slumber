"""The guessing game.

Twenty people from the village, on twenty little cards. You choose one, somebody else chooses one, and you take turns
to ask about the other's: is it a red coat, is there a dog? Whoever says the right name first has won.

They can't see yours, and don't cheat. How good they are depends on what they are like: nosy people have been
practising for years. Everything on the cards was true when the game began, and doesn't change while it is going on.
It uses dice of its own, so that nothing else depends on it.
"""

import random

from . import resident

DAY = 1440
CARDS = 20
STAR = 5
QUIET = 8                      # days before you are in the news about it again
COATS, HATS = ["red", "green", "blue", "mustard", "plum", "grey"], {"cap": "a flat cap", "bobble": "a bobble hat", "straw": "a straw hat", "none": "no hat at all"}

# How it is asked, and who it would be true of.
QUESTIONS = {f"coat-{coat}": (f"Is it {'an' if coat[0] in 'aeiou' else 'a'} {coat} coat?", lambda card, coat=coat: card["coat"] == coat) for coat in COATS}
QUESTIONS.update({
    "hat-cap": ("Is it a flat cap?", lambda card: card["hat"] == HATS["cap"]), "hat-bobble": ("Is it a bobble hat?", lambda card: card["hat"] == HATS["bobble"]),
    "hat-straw": ("Is it a straw hat?", lambda card: card["hat"] == HATS["straw"]), "hat-none": ("No hat at all?", lambda card: card["hat"] == HATS["none"]),
    "child": ("Are they under sixteen?", lambda card: card["age"] < 16), "forty": ("Are they over forty?", lambda card: card["age"] > 40), "seventy": ("Are they over seventy?", lambda card: card["age"] > 70),
    "dog": ("Have they got a dog?", lambda card: card["dog"]), "married": ("Are they married?", lambda card: card["married"]), "job": ("Have they got a job here?", lambda card: bool(card["job"])),
    "early": ("Does the name begin with A to H?", lambda card: card["first"][0] <= "H"), "late": ("Does the name begin with P to Z?", lambda card: card["first"][0] >= "P"),
})
SHARP = {"nosy": 6, "honest": 4, "early": 4, "tidy": 5, "chatty": 2, "dreamy": 1, "grumpy": 3, "daring": 1, "shy": 4, "proud": 3, "kind": 2, "nightowl": 3}       # how many questions they think about before asking one

READY = ["{a} has chosen, and is trying not to look at it.", "{a} has chosen one, and has laughed.", "{a} has chosen. It took some time."]
WON = ["It was {s}. You have won, and {a} says that it was going to be {s} or nobody.", "{s} it is! {a} has looked at the back of the card, in case.", "Yes, it was {s}. {a} would like you both to choose again, properly."]
LOST = ["{a} says that yours is {mine}, and it is. {a}’s was {s}.", "“{mine},” says {a}, straight away. It is, too. The other one was {s}.", "{a} has got it: {mine}. You were looking for {s}."]
NO = ["It isn’t {g}. {a} is delighted.", "Not {g}. {g} would be pleased to have been thought of.", "It isn’t {g}, and now it’s {a}’s go."]
THEIRS_NO = "{a} says that yours is {g}, and it isn’t."
NEWS = ["{you} beat {a} at the guessing game. It was {s} all along, who was in the shop at the time.", "{you} has beaten {a} at the guessing game, by asking about {s}’s hat. {s} has gone home to look at it.", "{a} has lost to {you} at the guessing game, and has asked {s} not to be so obvious."]


def _able(village):
    return sorted((p for p in village.living() if not (p.guest or p.visiting or p.you)), key=lambda p: p.id)


def _dice(village, what):
    book = village.guessing
    return random.Random(f"guessing {village.seed} {book['played'] if book else 0} {what}")


def current(village):
    return village.guessing["game"] if village.guessing else None


def there(village):
    """Three people who would like a game. They change every day."""
    today = village.today()
    able = [p for p in _able(village) if p.age(today) >= 6]
    return random.Random(f"guessing {village.seed} {village.minute // DAY} there").sample(able, min(3, len(able)))


def start(village, who):
    """Lay the cards out. They have already chosen."""
    p = next((p for p in there(village) if p.id == who), None) if type(who) is str else None
    if not p:
        raise ValueError("they have gone in for their tea")
    game = current(village)
    if game and not game["done"]:
        raise ValueError("you are in the middle of one")
    if not village.guessing:
        village.guessing = dict(game=None, played=0, won=0, lost=0, told=-99)
    village.guessing["played"] += 1
    dice, today = _dice(village, "cards"), village.today()
    people = [one for one in _able(village) if one.id != p.id]
    people = dice.sample(people, min(CARDS, len(people)))
    people.sort(key=lambda one: (one.first, one.id))
    cards = [dict(id=one.id, first=one.first, name=one.name, coat=one.coat, hat=one.hat, height=one.height, age=one.age(today), dog=bool(one.dog), married=bool(one.partner), job=one.job, up=True, theirs=True) for one in people]
    sharp = max([SHARP.get(trait, 3) for trait in p.traits] or [3])
    village.guessing["game"] = dict(who=p.id, first=p.first, name=p.name, sharp=sharp, cards=cards, secret=dice.choice(cards)["id"], mine="", log=[], n=0, done=False, won=None, said=dice.choice(READY).format(a=p.first))
    return village.guessing["game"]["said"]


def _going(village):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there isn’t a game on")
    return game


def _card(game, which):
    return next((card for card in game["cards"] if card["id"] == which), None) if type(which) is str else None


def choose(village, which):
    game = _going(village)
    if game["mine"]:
        raise ValueError("you have chosen, and it would be cheating")
    if not _card(game, which):
        raise ValueError("that isn’t one of the cards")
    game["mine"] = which
    game["said"] = f"You have chosen {_card(game, which)['first']}. {game['first']} says that you can go first."
    return game["said"]


def useful(cards, key):
    """How well a question would divide them up: nothing, if everybody would get the same answer."""
    yes = sum(bool(QUESTIONS[key][1](card)) for card in cards)
    return min(yes, len(cards) - yes)


def ask(village, key):
    """Ask something, and then they have a go."""
    game = _going(village)
    if not game["mine"]:
        raise ValueError("you have to choose one first")
    if type(key) is not str or key not in QUESTIONS:
        raise ValueError("nobody would know the answer to that")
    if not useful([card for card in game["cards"] if card["up"]], key):
        raise ValueError("you know that already")
    text, test = QUESTIONS[key]
    yes = bool(test(_card(game, game["secret"])))
    gone = [card for card in game["cards"] if card["up"] and bool(test(card)) != yes]
    for card in gone:
        card["up"] = False
    game["n"] += 1
    game["log"].append(dict(you=True, text=text, answer="Yes" if yes else "No", gone=len(gone)))
    _their_go(village, game)
    return game["said"]


def guess(village, which):
    game = _going(village)
    if not game["mine"]:
        raise ValueError("you have to choose one first")
    card = _card(game, which)
    if not card or not card["up"]:
        raise ValueError("it can’t be them")
    game["n"] += 1
    dice, secret = _dice(village, f"guess {game['n']}"), _card(game, game["secret"])
    right = card is secret
    game["log"].append(dict(you=True, text=f"Is it {card['first']}?", answer="Yes" if right else "No", gone=0 if right else 1))
    if right:
        game.update(done=True, won=True, said=dice.choice(WON).format(a=game["first"], s=secret["first"]))
        book, today = village.guessing, village.minute // DAY
        book["won"] += 1
        if today - book["told"] >= QUIET:
            book["told"] = today
            you = resident.you(village) if village.you else None
            named = [village.people[one] for one in (game["who"], secret["id"]) if one in village.people]
            village.tell(dice.choice(NEWS).format(you=you.name if you else "A visitor", a=game["name"], s=secret["first"]), "sport", 3, ([you] if you else []) + named)
        return game["said"]
    card["up"] = False
    said = dice.choice(NO).format(a=game["first"], g=card["first"])
    _their_go(village, game)
    if not game["done"]:
        game["said"] = said
    return game["said"]


def _their_go(village, game):
    """They think of a few questions, and ask the best of them. If there is only one left, then they know."""
    dice, left, mine = _dice(village, f"theirs {game['n']}"), [card for card in game["cards"] if card["theirs"]], _card(game, game["mine"])
    asks = [key for key in QUESTIONS if useful(left, key)]
    if len(left) == 1 or not asks or len(left) == 2 and dice.random() < .5:
        card = dice.choice(left)
        right = card is mine
        game["log"].append(dict(you=False, text=f"Is it {card['first']}?", answer="Yes" if right else "No", gone=0 if right else 1))
        if right:
            game.update(done=True, won=False, said=dice.choice(LOST).format(a=game["first"], mine=mine["first"], s=_card(game, game["secret"])["first"]))
            village.guessing["lost"] += 1
        else:
            card["theirs"] = False
            game["said"] = THEIRS_NO.format(a=game["first"], g=card["first"])
        return
    key = max(dice.sample(asks, min(game["sharp"], len(asks))), key=lambda one: (useful(left, one), one))
    text, test = QUESTIONS[key]
    yes = bool(test(mine))
    gone = [card for card in left if bool(test(card)) != yes]
    for card in gone:
        card["theirs"] = False
    game["log"].append(dict(you=False, text=text, answer="Yes" if yes else "No", gone=len(gone)))
    game["said"] = ""


def stop(village):
    game = _going(village)
    game.update(done=True, won=None, said=f"You have put the cards away. {game['first']}’s was {_card(game, game['secret'])['first']}.")
    return game["said"]


def page(village):
    book, game, today = village.guessing, current(village), village.today()
    out = dict(there=[dict(id=p.id, name=p.name, first=p.first, age=p.age(today)) for p in there(village)], won=book["won"] if book else 0, lost=book["lost"] if book else 0, need=STAR, game=None)
    if not game:
        return out
    up, done = [card for card in game["cards"] if card["up"]], game["done"]
    out["game"] = dict(first=game["first"], n=game["n"], mine=game["mine"], done=done, won=game["won"], said=game["said"], log=game["log"][-4:], left=len(up), theirs=sum(card["theirs"] for card in game["cards"]),
                       secret=game["secret"] if done else "", cards=[{key: value for key, value in card.items() if key != "theirs"} for card in game["cards"]],
                       asks=[dict(key=key, text=text, use=bool(useful(up, key))) for key, (text, _) in QUESTIONS.items()])
    return out
