"""Fences, which other places call dots and boxes.

There are twenty-five small plots on a spare bit of the allotments, and nothing round any of them. Two people take turns
to put up one piece of fence. Whoever puts up the last side of a plot gets to plant it, and then has to go again. When
there's no more fence to put up, whoever has the most plots has won.

It looks like a game for children until somebody who's good at it gives you two plots, on purpose, and takes nine.

The pieces of fence are numbered: first the ones that go across, along the rows from the top, and then the ones that go
down. The plots are numbered along the rows as well. A plot belongs to 0, who is you, or to 1, who isn't, or to nobody.
"""

import random

from . import morris, resident

DAY = 1440
SIDE = 5
PLOTS = SIDE * SIDE                                  # an odd number, so that somebody always wins
ACROSS = SIDE * (SIDE + 1)
FENCES = 2 * ACROSS
NOBODY = -1
FRIEND = "friend"                                    # whoever is sitting next to you
CROPS = ("marrow", "cabbage", "pumpkin", "leek", "swede", "onion")
STAR = 3                                             # beat this many different people
QUIET = 6

ROUND = [(SIDE * y + x, SIDE * (y + 1) + x, ACROSS + (SIDE + 1) * y + x, ACROSS + (SIDE + 1) * y + x + 1) for y in range(SIDE) for x in range(SIDE)]
BESIDE = [[plot for plot in range(PLOTS) if fence in ROUND[plot]] for fence in range(FENCES)]

TALK = {
    "first": ["{a} has found a hammer, and says that you can go first.", "“After you,” says {a}, holding all the nails.", "{a} has looked at the ground for some time, and says that it’s your go."],
    "second": ["You went first last time, so {a} has.", "“My turn to start,” says {a}, who has been keeping count.", "{a} has already put one up, because it’s only fair."],
    "quiet": ["{a} knocks it in, and stands back to look at it.", "“That’s not going anywhere,” says {a}, and wobbles it.", "{a} has hit a thumb, and would rather not discuss it.", "{a} has a nail in each corner of their mouth, and says something.", "“There,” says {a}."],
    "one": ["{a} has planted that one already.", "“I’ll have that,” says {a}.", "{a} was hoping that you’d do that."],
    "lots": ["{a} has planted {many} in a row, and is humming.", "“And that one. And that one,” says {a}. That was {many}.", "{many} at once. {a} has run out of string, and has gone on without it."],
    "gave": ["“You can have those,” says {a}. You may want to wonder why.", "{a} has left you two, and is looking at the rest."],
    "yours": ["{a} watches you plant it, and says that it’s a stony bit anyway.", "“Hm,” says {a}.", "{a} says that yours could do with some water."],
    "won": ["That’s {mine} to you, and {theirs} to {a}, who’s going to have a word with the fence.", "You’ve won, by {mine} plots to {theirs}. {a} says that yours are all in the shade."],
    "lost": ["That’s {theirs} to {a}, and {mine} to you. {a} says that you can borrow the hammer, to practise.", "{a} has won, by {theirs} plots to {mine}, and has put up a small sign."],
    "back": ["{a} has pulled it out again for you. “Mind the hole,” says {a}. You only get one of those."],
}
NEWS = ("{me} beat {a} at fences, by {mine} plots to {theirs}, and all of it has been planted.", "{me} and {a} have fenced the spare end of the allotments. {me} got {mine} of the plots, and {a} got {theirs}.")
COUNTED = ("none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen",
           "twenty", "twenty-one", "twenty-two", "twenty-three", "twenty-four", "twenty-five")


# -- the rules ------------------------------------------------------------------
def sides(up, plot):
    return sum(fence in up for fence in ROUND[plot])


def closes(up, fence):
    """The plots that this piece would finish off."""
    return [plot for plot in BESIDE[fence] if sides(up, plot) == 3 and fence not in up]


def _left(up):
    return [fence for fence in range(FENCES) if fence not in up]


# -- how they think ---------------------------------------------------------------
def _safe(up):
    """Pieces that don't leave a plot with only one side missing."""
    return [fence for fence in _left(up) if all(sides(up, plot) < 2 for plot in BESIDE[fence])]


def _greedy(up):
    """How many plots somebody could plant straight away, if they took everything there was. Gives what's up afterwards too."""
    up, many = set(up), 0
    while True:
        fence = next((f for f in _left(up) if closes(up, f)), None)
        if fence is None:
            return many, up
        many += len(closes(up, fence))
        up.add(fence)


def _two_for_nine(up):
    """
    The piece that gives away the last two plots of a row, so that the other side has to begin the next one.

    There has to be one plot with a side missing, then one with two missing, and then somewhere else for the row to come out.
    """
    for plot in range(PLOTS):
        if sides(up, plot) != 3:
            continue
        gate = next(f for f in ROUND[plot] if f not in up)
        after = [other for other in BESIDE[gate] if other != plot]
        if not after or sides(up, after[0]) != 2:
            continue
        way_out = next(f for f in ROUND[after[0]] if f not in up and f != gate)
        if any(sides(up, other) >= 2 for other in BESIDE[way_out] if other != after[0]):
            continue                                                             # it goes on for longer than two, so take some more first
        return way_out
    return None


def choose(up, level, dice):
    """What somebody as good as this would do."""
    left = _left(up)
    taking = [fence for fence in left if closes(up, fence)]
    safe = _safe(up)
    if level == 1:                                                               # doesn't always look
        if taking and dice.random() < 0.75:
            return dice.choice(taking)
        return dice.choice(safe if safe and dice.random() < 0.7 else left)
    if taking:
        if level == 3:
            many, after = _greedy(up)
            if many == 2 and len(taking) == 1 and not _safe(after) and len(_left(after)) > 4:
                gift = _two_for_nine(up)
                if gift is not None:
                    return gift
            if many > 2 and not _safe(after):                                    # leave the row that can be cut short until last
                gift = _two_for_nine(up)
                spare = [fence for fence in taking if gift is None or not set(BESIDE[fence]) & set(BESIDE[gift])]
                return min(spare or taking)
        return min(taking)
    if safe:
        return dice.choice(safe)
    if level == 2:
        return dice.choice(left)
    costs = {fence: _greedy(set(up) | {fence})[0] for fence in left}
    least = min(costs.values())
    cheap = [fence for fence in left if costs[fence] == least]
    middle = [fence for fence in cheap if len(BESIDE[fence]) == 2 and all(sides(up, plot) == 2 for plot in BESIDE[fence])]
    return dice.choice(middle if least == 2 and middle else cheap)               # so that nobody can do the same thing back


# -- the game ------------------------------------------------------------------------
def _record(village):
    if not village.fences:
        village.fences = dict(number=0, slate={}, crop=0, game=None, told=-99)
    return village.fences


def current(village):
    """The game that is on, if there is one. A game with somebody who has died is let alone."""
    game = village.fences["game"] if village.fences else None
    return game if game and (game["who"] == FRIEND or village.people[game["who"]].alive) else None


def tally(village):
    """How many different people you've beaten, and whether that's enough of them."""
    beaten = sum(won > 0 for won, _ in village.fences["slate"].values()) if village.fences else 0
    return beaten, beaten >= STAR


def _score(game):
    return game["plots"].count(0), game["plots"].count(1)


def _say(village, game, occasion, many=0):
    lines, used = TALK[occasion], game["used"].get(occasion, 0)
    game["used"][occasion] = used + 1
    order = random.Random(f"fences talk {village.seed} {game['number']} {occasion}").sample(lines, len(lines))
    mine, theirs = _score(game)
    text = order[used % len(lines)].format(a=village.people[game["who"]].first, many=COUNTED[many], mine=COUNTED[mine], theirs=COUNTED[theirs])
    return text[0].upper() + text[1:]


def start(village, who, crop):
    record, game = _record(village), current(village)
    if game and not game["over"]:
        raise ValueError("you are in the middle of a game already")
    if type(crop) is not int or not 0 <= crop < len(CROPS):
        raise ValueError("nobody has any seeds for that")
    if who != FRIEND and not any(p.id == who for p in morris.here(village)):
        raise ValueError("they have just gone")
    record["number"] += 1
    record["crop"] = crop
    dice = random.Random(f"fences seeds {village.seed} {record['number']}")
    theirs = dice.choice([n for n in range(len(CROPS)) if n != crop])
    second = who != FRIEND and sum(record["slate"].get(who, (0, 0))) % 2
    game = record["game"] = dict(number=record["number"], who=who, crops=[crop, theirs], up=[], plots=[NOBODY] * PLOTS, turn=int(second), moves=0, over=False, said="", used={}, before=None, spare=True,
                                 level=0 if who == FRIEND else morris.level(village, village.people[who]))
    steps = []
    if second:
        _answer(village, game, steps)
    if who != FRIEND:
        game["said"] = _say(village, game, "second" if second else "first")
    return dict(steps=steps)


def _playing(village, moves):
    game = current(village)
    if not game or game["over"]:
        raise ValueError("there is no game on")
    if type(moves) is not int or moves != game["moves"]:
        raise ValueError("that has been done already")
    return game


def _put(game, fence, steps):
    """One piece goes up. Whoever did it goes again, if it finished a plot off."""
    got = closes(game["up"], fence)
    steps.append(dict(fence=fence, who=game["turn"], got=got))
    for plot in got:
        game["plots"][plot] = game["turn"]
    game["up"].append(fence)
    if not got:
        game["turn"] = 1 - game["turn"]
    game["over"] = len(game["up"]) == FENCES
    return got


def _finish(village, game):
    record, (mine, theirs) = village.fences, _score(game)
    game["before"] = None
    if game["who"] == FRIEND:
        return
    won, person = mine > theirs, village.people[game["who"]]
    game["said"] = _say(village, game, "won" if won else "lost")
    record["slate"].setdefault(game["who"], [0, 0])[not won] += 1
    resident.noticed(village, person, 3, "{me} put up fences with them, at the allotments")
    today = village.minute // DAY
    if won and (sum(a for a, _ in record["slate"].values()) == 1 or today - record["told"] >= QUIET):
        record["told"], me = today, resident.you(village) if village.you else None
        village.tell(NEWS[mine - theirs < 6].format(me=me.name if me else "A visitor", a=person.first, mine=COUNTED[mine], theirs=COUNTED[theirs]), "village", 4, [p for p in (me, person) if p])


def _answer(village, game, steps):
    """Their turn, which goes on for as long as they keep finishing plots off."""
    many, gave = 0, False
    while game["turn"] == 1 and not game["over"]:
        dice = random.Random(f"fences move {village.seed} {game['number']} {len(game['up'])} {game['spare']}")
        fence = choose(set(game["up"]), game["level"], dice)
        gave = game["level"] == 3 and fence == _two_for_nine(set(game["up"])) and not closes(game["up"], fence)
        many += len(_put(game, fence, steps))
    if game["over"]:
        _finish(village, game)
    elif gave or many:
        game["said"] = _say(village, game, "gave" if gave else "one" if many == 1 else "lots", many)
    elif not game["said"]:
        game["said"] = _say(village, game, "quiet")


def play(village, moves, fence):
    """Your turn, and then theirs, if it's somebody in the village and you haven't got to go again."""
    game = _playing(village, moves)
    if type(fence) is not int or not 0 <= fence < FENCES or fence in game["up"]:
        raise ValueError("there is one there already" if type(fence) is int and fence in game["up"] else "it can’t go there")
    friend, steps = game["who"] == FRIEND, []
    game["before"] = dict(up=list(game["up"]), plots=list(game["plots"]), turn=game["turn"]) if game["spare"] or friend else None
    game["said"], game["moves"] = "", game["moves"] + 1
    got = _put(game, fence, steps)
    if game["over"]:
        _finish(village, game)
    elif not friend:
        if got:
            game["said"] = _say(village, game, "yours")
        _answer(village, game, steps) if game["turn"] == 1 else None
    return dict(steps=steps)


def take_back(village, moves):
    """Once in each game, against somebody in the village. Two people at one table can settle it between themselves."""
    game = _playing(village, moves)
    if game["who"] != FRIEND and not game["spare"]:
        raise ValueError("you have had one back already")
    if not game["before"]:
        raise ValueError("there is nothing to take back yet")
    game.update(game["before"])
    game["before"], game["spare"], game["moves"] = None, False, game["moves"] + 1
    game["said"] = "" if game["who"] == FRIEND else _say(village, game, "back")
    return dict(steps=[])


def stop(village):
    """Take it all down again. It only counts if it was finished."""
    if not current(village):
        raise ValueError("there is no game on")
    village.fences["game"] = None
    return dict(steps=[])


def page(village):
    game, record = current(village), village.fences or {}

    def about(who):
        person = village.people[who]
        how = morris.level(village, person)
        return dict(id=who, name=person.name, first=person.first, coat=person.coat, hat=person.hat, height=person.height, age=person.age(village.today()), good=morris.LEVELS[how], slate=record.get("slate", {}).get(who))
    seen = None
    if game:
        seen = {key: game[key] for key in ("number", "up", "plots", "turn", "moves", "over", "said")}
        seen.update(crops=[CROPS[n] for n in game["crops"]], score=_score(game), friend=game["who"] == FRIEND, who=None if game["who"] == FRIEND else about(game["who"]), back=bool(game["before"]))
    beaten, star = tally(village)
    return dict(here=[about(p.id) for p in morris.here(village)], game=seen, side=SIDE, crops=list(CROPS), crop=record.get("crop", 0), beaten=beaten, enough=STAR, star=star)
