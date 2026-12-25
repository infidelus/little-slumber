"""
Cribbage in the pub: six cards each, and once round the board, which is sixty-one.

You both throw two cards away, and those four make the crib, which belongs to whoever is
dealing. A card is turned up. Then you take it in turns to put cards down, counting up to
thirty-one, and after that everybody's hand is counted, with the turned-up card in it.

A card is a number from 0 to 51: the ace of clubs is 0, the king of clubs is 12, and the
ace of diamonds is 13. What the other person is holding stays on this side of things until
it is counted. It uses dice of its own, so that nothing else depends on it.
"""
import itertools
import random

from . import dominoes, words

DAY = 1440
TARGET = 61
LURCH = 31                     # anybody who has not got this far has been left behind properly
RANKS = ["ace", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "jack", "queen", "king"]
SUITS = ["clubs", "diamonds", "hearts", "spades"]
OTHER = {"you": "them", "them": "you"}
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty"]
_TEENS = ["thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]

BEGIN = ["{a} shuffles in a way that suggests practice.", "{a} finds the board, and three of the pegs. The fourth is a match.", "{a} asks whether you know how to play, and doesn’t wait for the answer.", "{a} moves a pint to the other side of the table, so that you can’t see your cards in it."]
# What they say when they have done well, and then when you have.
QUIPS = {
    "chatty": ("“That’s a good one, that is. My uncle had one like that. He never got over it.”", "“Ooh, look at that. Look at that, everybody. No, over here.”"),
    "nosy": ("“I thought you had the jack. You looked at it twice.”", "“What else have you got? Go on. I’ll not tell anybody.”"),
    "kind": ("“I’m ever so sorry.”", "“Oh, well done. Did you count all of it? Count it again, in case.”"),
    "grumpy": ("“About time.”", "“Hmph. Cards.”"),
    "shy": ("The pegs move, and nothing is said about it.", "There is a very small nod."),
    "proud": ("“It isn’t luck, you know.”", "“That was luck.”"),
    "dreamy": ("“Is that me? I thought that I was the other one.”", "“They look like a little family, all together like that.”"),
    "tidy": ("The cards are squared off, and put down exactly straight.", "“Very nice. They’re crooked, but very nice.”"),
    "daring": ("“Double or nothing? No? Suit yourself.”", "“Now we’ve got a game!”"),
    "honest": ("“I had no idea what I was doing, there.”", "“I’d have thrown the wrong two, if that had been me.”"),
    "early": ("“Good. We might be done by nine.”", "“Will this take long, do you think?”"),
    "nightowl": ("“I’m only just getting going.”", "“Enjoy it. It’s early yet.”"),
}
WON = ["{you} beat {a} at cribbage in the pub, {best} to {least}. {first} says that the cards were cold.", "{a} lost at cribbage to {you}, {best} to {least}, and has counted the pack since."]
LOST = ["{a} beat {you} at cribbage, {best} to {least}, and has offered to explain it.", "{you} lost at cribbage to {a}, {best} to {least}. It was closer than that, according to {you}."]


# -- the rules -----------------------------------------------------------------------------
def rank(card):
    return card % 13


def worth(card):
    return min(rank(card) + 1, 10)


def called(card):
    return f"{RANKS[rank(card)]} of {SUITS[card // 13]}"


def number(n):
    """In words, up to the sixties, because nobody has ever pegged a digit out loud."""
    if n <= 12:
        return words.NUMBERS[n] if n else "nothing"
    if n < 20:
        return _TEENS[n - 13]
    return _TENS[n // 10] + (f"-{words.NUMBERS[n % 10]}" if n % 10 else "")


def count_hand(four, starter, crib=False):
    """Everything that there is in a hand, as a list of what it is called and what it is worth."""
    five, found = list(four) + [starter], []
    for size in range(2, 6):
        for some in itertools.combinations(five, size):
            if sum(map(worth, some)) == 15:
                found.append(("fifteen", 2))
    held = [rank(c) for c in five]
    many = {r: held.count(r) for r in sorted(set(held))}
    for r, n in many.items():
        if n > 1:
            found.append(({2: "a pair", 3: "three the same", 4: "four the same"}[n], n * (n - 1)))
    run = []
    for r in list(many) + [99]:
        if run and r != run[-1] + 1:
            if len(run) >= 3:
                times = 1
                for one in run:
                    times *= many[one]
                found += [(f"a run of {number(len(run))}", len(run))] * times
            run = []
        run.append(r)
    if len({c // 13 for c in four}) == 1:
        if starter // 13 == four[0] // 13:
            found.append(("five of a suit", 5))
        elif not crib:
            found.append(("four of a suit", 4))
    if any(rank(c) == 10 and c // 13 == starter // 13 for c in four):
        found.append(("one for his nob", 1))
    return found


def points(found):
    return sum(n for _, n in found)


def aloud(found):
    """The way that it is said: fifteen two, fifteen four, and a pair is six."""
    if not found:
        return "nothing at all, which is known as nineteen, because nineteen can’t be done"
    total, said = 0, []
    for name, n in found:
        total += n
        said.append(f"fifteen {number(total)}" if name == "fifteen" else f"{name} is {number(total)}" if said or n != 1 else f"{name}")
    return said[0] if len(said) == 1 else ", ".join(said[:-1]) + (", and " if not said[-1].startswith("fifteen") else ", ") + said[-1]


def pegged(pile):
    """What the card that has just gone down is worth, on top of the others."""
    found, total = [], sum(map(worth, pile))
    if total in (15, 31):
        found.append((number(total), 2))
    same = 1
    while same < len(pile) and rank(pile[-1 - same]) == rank(pile[-1]):
        same += 1
    if same > 1:
        found.append(({2: "a pair", 3: "three the same", 4: "four the same"}[same], same * (same - 1)))
    for size in range(len(pile), 2, -1):
        last = sorted(rank(c) for c in pile[-size:])
        if all(b == a + 1 for a, b in zip(last, last[1:])):
            found.append((f"a run of {number(size)}", size))
            break
    return found


# -- how they play -------------------------------------------------------------------------
def best_throw(six, own):
    """Which two to throw away, going by every card that might be turned up. `own` is whether the crib is yours."""
    rest = [c for c in range(52) if c not in six]
    def fancy(two):
        keep = [c for c in six if c not in two]
        crib = 2 * (sum(map(worth, two)) == 15) + 2 * (rank(two[0]) == rank(two[1])) + sum(rank(c) == 4 for c in two) + .5 * (abs(rank(two[0]) - rank(two[1])) == 1)
        return sum(points(count_hand(keep, s)) for s in rest) / len(rest) + (crib if own else -crib)
    return list(max(itertools.combinations(sorted(six), 2), key=fancy))


def best_card(pile, hand):
    """Take what is going, and otherwise leave the other person as little as possible."""
    so_far = sum(map(worth, pile))
    able = [c for c in sorted(hand) if so_far + worth(c) <= 31]
    def fancy(card):
        after = so_far + worth(card)
        return 3 * points(pegged(pile + [card])) - 2.5 * (after in (5, 21)) - 1.5 * (5 <= after < 15 and after != 5 and len(pile) == 0) + .1 * worth(card) - (rank(card) == 4 and not pile)
    return max(able, key=fancy) if able else None


def _careless(person, dice):
    return person.hobby != "cribbage" and dice.random() < (.35 if "dreamy" in person.traits else .12)


# -- the table -----------------------------------------------------------------------------
def _record(village):
    if village.crib is None:
        village.crib = dict(number=0, day=-1, slate={}, game=None)
    return village.crib


def current(village):
    game = (village.crib or {}).get("game")
    if not game or game["who"] not in village.people or not village.people[game["who"]].alive:
        return None
    return game


def _dice(village, game, what):
    return random.Random(f"crib {village.seed} {game['number']} {game['hand']} {what}")


def _snap(game):
    return dict(pile=game["pile"][:], count=sum(map(worth, game["pile"])), theirs=len(game["theirs"]), yours=game["yours"][:], score=game["score"][:], was=game["was"][:], starter=game["starter"], crib=len(game["crib"]), shown=game["shown"][:])


def _step(game, steps, said, who="", **more):
    said = said[0].upper() + said[1:]
    game["said"].append(said)
    steps.append(dict(_snap(game), who=who, said=said, **more))


def _peg(game, side, n):
    """Move the back peg past the front one. True if that is the end of it."""
    i = ("you", "them").index(side)
    if n:
        game["was"][i] = game["score"][i]
        game["score"][i] = min(TARGET, game["score"][i] + n)
    if game["score"][i] >= TARGET:
        game["won"] = side
    return bool(game["won"])


def _deal(village, game):
    pack = list(range(52))
    _dice(village, game, "pack").shuffle(pack)
    game.update(yours=sorted(pack[:6], key=lambda c: (rank(c), c)), theirs=sorted(pack[6:12]), spare=pack[12], starter=None, crib=[], pile=[], laid=[], kept=dict(you=[], them=[]), shown=[], stage="throw", next="", last="")


def start(village, pid):
    game = current(village)
    if game and not game["done"]:
        raise ValueError("you are in the middle of a game already")
    person = next((p for p in dominoes.here(village) if p.id == pid), None)
    if not person:
        raise ValueError("they have gone home, or were never here")
    record = _record(village)
    record["number"] += 1
    game = record["game"] = dict(number=record["number"], who=person.id, score=[0, 0], was=[0, 0], hand=1, turn=0, won="", done=False, said=[])
    game["dealer"] = _dice(village, game, "cut").choice(("you", "them"))
    _deal(village, game)
    if person.activity != "at work":
        person.activity, person.until = "arguing about cribbage", max(person.until, village.minute + 45)
    steps = []
    _step(game, steps, _dice(village, game, "begin").choice(BEGIN).format(a=person.first))
    _whose(game, steps, person)
    return dict(steps=steps)


def _whose(game, steps, person):
    _step(game, steps, "It is your deal, so the crib is yours. Throw two cards into it that will be some use." if game["dealer"] == "you" else f"It is {person.first}’s deal, so the crib is {person.first}’s. Throw two cards into it that won’t be any use.")


def _at(village, turn, stage):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there is no game on")
    if type(turn) is not int or turn != game["turn"]:
        raise ValueError("the game has moved on since then")
    if game["stage"] != stage:
        raise ValueError("it isn’t time for that")
    return game, village.people[game["who"]]


def throw(village, turn, two):
    """Two for the crib."""
    game, person = _at(village, turn, "throw")
    if type(two) is not list or len(two) != 2 or any(type(c) is not int or c not in game["yours"] for c in two) or two[0] == two[1]:
        raise ValueError("it has to be two of your own cards")
    game["turn"] += 1
    game["said"], steps, dice = [], [], _dice(village, game, "throw")
    theirs = dice.sample(game["theirs"], 2) if _careless(person, dice) else best_throw(game["theirs"], game["dealer"] == "them")
    game["yours"] = [c for c in game["yours"] if c not in two]
    game["theirs"] = [c for c in game["theirs"] if c not in theirs]
    game["crib"] = two + theirs
    game["kept"] = dict(you=game["yours"][:], them=game["theirs"][:])
    game["starter"], game["stage"], game["next"] = game["spare"], "play", OTHER[game["dealer"]]
    _step(game, steps, f"The card on the top is the {called(game['starter'])}.")
    if rank(game["starter"]) == 10:
        over = _peg(game, game["dealer"], 2)
        _step(game, steps, f"That is two for his heels, to {'you' if game['dealer'] == 'you' else person.first}, for turning up a jack.")
        if over:
            _finish(village, game, steps)
            return dict(steps=steps)
    _carry_on(village, game, steps)
    return dict(steps=steps)


def play(village, turn, card):
    game, _ = _at(village, turn, "play")
    if type(card) is not int or card not in game["yours"]:
        raise ValueError("that isn’t one of yours")
    if sum(map(worth, game["pile"])) + worth(card) > 31:
        raise ValueError("that would go over thirty-one")
    game["turn"] += 1
    game["said"], steps = [], []
    if not _lay(village, game, steps, "you", card):
        _carry_on(village, game, steps)
    return dict(steps=steps)


def _lay(village, game, steps, side, card):
    """One card goes down. True if that finished the game."""
    person = village.people[game["who"]]
    game["yours" if side == "you" else "theirs"].remove(card)
    game["pile"].append(card)
    game["laid"].append([card, side])
    game["last"], game["next"] = side, OTHER[side]
    total, found = sum(map(worth, game["pile"])), pegged(game["pile"])
    over = _peg(game, side, points(found))
    said = f"{number(total)}" + (f", for {number(points(found))}" + (f": {' and '.join(name for name, _ in found if name != number(total))}" if any(name != number(total) for name, _ in found) else "") if found else "")
    _step(game, steps, f"{'You' if side == 'you' else person.first}: “{said[0].upper() + said[1:]}.”", side, card=card)
    if over:
        _finish(village, game, steps)
    elif total == 31:
        game["pile"] = []
    return over


def _carry_on(village, game, steps):
    """Everything that happens until it is up to you again."""
    person = village.people[game["who"]]
    while True:
        so_far = sum(map(worth, game["pile"]))
        able = {side: [c for c in game[hand] if so_far + worth(c) <= 31] for side, hand in (("you", "yours"), ("them", "theirs"))}
        side = game["next"]
        if not able[side] and able[OTHER[side]]:
            if game["yours" if side == "you" else "theirs"] and game["pile"]:
                _step(game, steps, "You can’t go." if side == "you" else f"{person.first} can’t go.", side, go=True)
            side = game["next"] = OTHER[side]
        if not able[side]:
            if game["pile"]:
                over = _peg(game, game["last"], 1)
                _step(game, steps, f"One for the last card, to {'you' if game['last'] == 'you' else person.first}.")
                if over:
                    return _finish(village, game, steps)
                game["pile"], game["next"] = [], OTHER[game["last"]]
            if not game["yours"] and not game["theirs"]:
                return _show(village, game, steps)
            continue
        if side == "you":
            return
        dice = _dice(village, game, f"card {len(game['laid'])}")
        if _lay(village, game, steps, "them", dice.choice(able["them"]) if _careless(person, dice) else best_card(game["pile"], game["theirs"])):
            return


def _show(village, game, steps):
    """The hands are counted. Whoever didn't deal goes first, which matters at the end."""
    person, dealer = village.people[game["who"]], game["dealer"]
    for side, cards, crib in ((OTHER[dealer], game["kept"][OTHER[dealer]], False), (dealer, game["kept"][dealer], False), (dealer, game["crib"], True)):
        found = count_hand(cards, game["starter"], crib)
        n = points(found)
        over = _peg(game, side, n)
        whose = ("Your" if side == "you" else f"{person.first}’s") + (" crib" if crib else " hand")
        game["shown"].append(dict(whose=whose, cards=sorted(cards, key=lambda c: (rank(c), c)), points=n))
        _step(game, steps, f"{whose}: {aloud(found)}.", side)
        if n >= 8:
            way = next((t for t in person.traits if t in QUIPS), "tidy")
            _step(game, steps, QUIPS[way][0 if side == "them" else 1])
        if over:
            return _finish(village, game, steps)
    game["stage"] = "shown"


def deal_again(village, turn):
    game, person = _at(village, turn, "shown")
    game["turn"] += 1
    game["hand"] += 1
    game["dealer"], game["said"], steps = OTHER[game["dealer"]], [], []
    _deal(village, game)
    _whose(game, steps, person)
    return dict(steps=steps)


def advise(village, turn):
    """Somebody leans over your shoulder. They mean well, and they are generally right."""
    game = current(village)
    if not game or game["done"] or game["stage"] not in ("throw", "play"):
        raise ValueError("nobody can help you with that")
    _at(village, turn, game["stage"])
    who = next((p.first for p in dominoes.here(village) if p.id != game["who"]), "The landlord")
    if game["stage"] == "throw":
        cards = best_throw(game["yours"], game["dealer"] == "you")
        return dict(steps=[], cards=cards, advice=f"{who} leans over. “I’d throw the {called(cards[0])} and the {called(cards[1])}.”")
    card = best_card(game["pile"], game["yours"])
    return dict(steps=[], cards=[card], advice=f"{who} leans over. “The {called(card)}. I didn’t say anything.”")


def stop(village):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there is no game on")
    village.crib["game"] = None
    person = village.people[game["who"]]
    if person.activity == "arguing about cribbage":
        person.activity = "having a quiet half"
    return dict(steps=[])


def _finish(village, game, steps):
    record, person, won = village.crib, village.people[game["who"]], game["won"] == "you"
    me = village.people[village.you["id"]] if village.you and village.you["id"] in village.people else None
    game["done"], game["stage"], record["day"] = True, "over", village.minute // DAY
    tally = record["slate"].pop(person.id, [0, 0])
    tally[0 if won else 1] += 1
    record["slate"][person.id] = tally                                  # the latest goes at the bottom
    best, least = max(game["score"]), min(game["score"])
    left = " It wasn’t even halfway round, which is called being left in the lurch." if least < LURCH else ""
    _step(game, steps, (f"That is sixty-one, and you have won. {person.first} was on {number(least)}." if won else f"That is sixty-one, and {person.first} has won. You were on {number(least)}.") + left)
    name = me.name if me else "a visitor"
    text = _dice(village, game, "news").choice(WON if won else LOST).format(you=name, a=person.name, first=person.first, best=best, least=least)
    village.tell(text[0].upper() + text[1:], "village", 4, [person] + ([me] if me else []))
    if me and me.alive:
        village.adjust(person, me, 1 if won else 4)
        village.adjust(me, person, 2)


def page(village):
    game, slate, there = current(village), (village.crib or {}).get("slate", {}), dominoes.here(village)
    found = dict(pub=village.names["pub"], target=TARGET, why=dominoes._why_not(village), here=[dict(id=p.id, name=p.name, first=p.first, good=p.hobby == "cribbage", tally=slate.get(p.id)) for p in there],
                 slate=[dict(id=i, name=village.people[i].name, first=village.people[i].first, won=w, lost=l) for i, (w, l) in reversed(list(slate.items())) if i in village.people], game=None)
    if game:
        person, so_far = village.people[game["who"]], sum(map(worth, game["pile"]))
        found["game"] = dict(_snap(game), who=dict(id=person.id, name=person.name, first=person.first), number=game["number"], turn=game["turn"], stage=game["stage"], dealer=game["dealer"], said=game["said"], won=game["won"], done=game["done"],
                             yours=[dict(card=c, name=called(c), ok=game["stage"] == "throw" or game["stage"] == "play" and so_far + worth(c) <= 31) for c in game["yours"]])
    return found
