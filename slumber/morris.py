"""Nine Men's Morris.

It is older than the church, and it is scratched into the bench in the porch, where the choirboys ought to have been
listening. Nine white pebbles against nine dark ones, on twenty-four places. Three of yours in a row is a mill, and a
mill takes one of theirs off. With two left, or nowhere to go, you have lost.

There are three squares, one inside another, joined at the middles of the sides. The places are numbered clockwise
from the top left corner, and the outside comes first: 0 to 7, then 8 to 15, then 16 to 23. So the odd numbers are in
the middles of the sides, and only those lead from one square to the next.

Some people are better at it than others. After ten at night there is somebody who is better than any of them. The
pebbles move, and nobody is there.
"""

import random

from . import resident

DAY = 1440
MEN = 9
DARK, LIGHT = 22 * 60, 5 * 60        # when nobody is there
NOBODY = "nobody"
HINTS = 3                            # in each game
LONG = 60                            # turns without anything being taken, and then it is a draw
STAR = 3                             # different people beaten
QUIET = 6                            # days before you are in the news about it again
BUSY = ("asleep", "delivering the post", "on the beat")

MILLS = [[r * 8 + a, r * 8 + a + 1, r * 8 + (a + 2) % 8] for r in range(3) for a in (0, 2, 4, 6)] + [[k, 8 + k, 16 + k] for k in (1, 3, 5, 7)]
NEXT = [sorted([p // 8 * 8 + (p + 1) % 8, p // 8 * 8 + (p - 1) % 8] + ([q for q in (p - 8, p + 8) if 0 <= q < 24] if p % 2 else [])) for p in range(24)]
THROUGH = [[[q for q in mill if q != p] for mill in MILLS if p in mill] for p in range(24)]

GOOD = {"tidy": 1, "proud": 1, "nosy": 1, "grumpy": 1, "honest": 0, "early": 0, "kind": 0, "shy": 0, "nightowl": 0, "daring": -1, "chatty": -1, "dreamy": -1}
LEVELS = {1: "Still learning", 2: "Not bad", 3: "Good, and knows it", 4: "Nobody has ever won"}
THINKS = {3: 1800, 4: 30000}          # how many positions they look at before they move
WAYS = {
    "grumpy": "Sighs when it’s your turn, and sighs when it isn’t.", "tidy": "Straightens the pebbles afterwards. Yours too.", "proud": "Learned it from a grandmother, who never lost.", "honest": "Will tell you if you’re about to do something silly, by going red.",
    "early": "Plays quickly, and is usually home by nine.", "kind": "Says sorry to each pebble.", "nosy": "Watches your eyes, not the board.", "dreamy": "Forgets which colour they are.",
    "nightowl": "Gets better as it gets darker.", "shy": "Moves when you aren’t looking.", "chatty": "Talks all the way through. It isn’t always about the game.", "daring": "Has never defended anything in their life.",
}
TALK = {
    "begin": ["{a} has found nine dark pebbles, and is blowing the dust out of the lines.", "{a} has sat down opposite, and says that they haven’t played for years. They all say that.", "“White for you,” says {a}. “You can’t blame the pebbles, then.”"],
    "mill": ["{a} has three in a row, and has taken one of yours. It was a nice one, too.", "“That’s a mill,” says {a}, and it is.", "{a} says sorry, and takes a pebble, and doesn’t look sorry.", "Three in a row. {a} is putting one of yours in a pocket."],
    "yours": ["That’s a mill, and one of theirs has gone. {a} is looking at the place where it was.", "Three in a row. {a} says that they were going to let you have that one.", "“Oh, that’s where you were going,” says {a}.", "One fewer for {a}, who has sat up a bit."],
    "quiet": ["{a} thinks about it, and then moves the one next to the one that they were touching.", "{a} hums while they do it.", "“There,” says {a}.", "{a} puts it down, and leaves a finger on it, and then takes the finger away.", "A pigeon has come to watch. {a} moves.", "{a} has gone there, and seems pleased, or has wind.", "{a} moves, and looks at you, and looks at the sky."],
    "flying": ["{a} has three left, so they can go anywhere they like now. Everybody gets dangerous with three."],
    "fly": ["You have three left. That means that you can go anywhere on the board now, not only next door."],
    "won": ["{a} has shaken your hand, and wants to know who taught you.", "That’s the game. {a} has counted the pebbles, twice, in case.", "{a} says well done. It took a moment to arrive, but it was well done."],
    "stuck": ["{a} can’t move anything at all, and that counts. You have won, and they are looking for the way out anyway."],
    "lost": ["{a} has won. “You nearly had me,” they say, and you didn’t.", "That’s the game, and it’s {a}’s. They have offered to show you where it went wrong, and it will take a while.", "{a} wins, and is being nice about it, which is worse."],
    "trapped": ["You can’t move anything, and that counts. {a} has won, by sitting still."],
    "draw": ["You have both been round and round, and nobody is getting anywhere. You have called it a draw, and {a} has gone to put the kettle on."],
    "back": ["“Go on, then,” says {a}, and looks at the pigeons while you put it back. You only get one of those."],
}
THERE = {
    "begin": ["It is cold in the porch. The dark pebbles are set out already, and they weren’t a minute ago."], "mill": ["Three dark ones in a row. One of yours isn’t there any more. You can hear it rolling, a long way down.", "One of your pebbles has gone out like a candle."],
    "yours": ["You take one of the dark ones. It is so cold that you have to put it down.", "Somewhere behind you, something breathes in.", "The gate has shut. There isn’t any wind."],
    "quiet": ["A dark one slides, by itself, and stops exactly on its line.", "You looked away. When you looked back, one of them had moved.", "There is a small click. It’s your turn.", "The candle leans over, and stands up again. It has moved.", "Nobody is thinking about it. Then nobody moves."],
    "flying": ["There are three of the dark ones left, and now they can be anywhere."], "fly": ["You have three left, so you can go anywhere on the board. It seems to know that."],
    "won": ["All of the candles go out, and then come back. There are nine dark pebbles in a neat row on your side of the bench. You have won, and nobody is going to believe you."], "stuck": ["Nothing moves. Nothing can. After a time you hear somebody clapping, slowly, a long way under the floor. You have won."],
    "lost": ["The last one was yours. The pebbles are all back where they were when you came in.", "You have lost, and it’s warm in the porch again."], "trapped": ["You can’t move. Neither, for a moment, can you get up. You have lost."],
    "draw": ["Round and round. Then the cock crows somewhere, and the dark ones are only pebbles. Call it a draw."], "back": ["You put it back. Nothing happens, but you feel that it has been written down."],
}
BEATEN = ["{me} has beaten {a} at Nine Men’s Morris, on the bench. {a} says that the sun was in the way.", "{a} has lost at Nine Men’s Morris to {me}, and has asked to see the pebbles."]
STARRED = "{me} has now beaten three different people at Nine Men’s Morris, and is not being asked to play as often."
GHOSTLY = "{me} says that nobody was in the church porch last night, and that nobody lost. It took a while to explain."


# -- the rules ------------------------------------------------------------------
def _closes(board, side, there, leaving=-1):
    """Would one of theirs there make three in a row?"""
    return any(board[a] == side and board[b] == side and a != leaving and b != leaving for a, b in THROUGH[there])


def _takeable(board, other):
    """Not one that is in a mill, unless they all are."""
    men = [p for p in range(24) if board[p] == other]
    return [p for p in men if not _closes(board, other, p)] or men


def moves(board, side, hand):
    """Everything that this side could do: [from, to, take]. From is -1 for one that isn't on the board yet, and take is -1 for nothing."""
    if hand:
        ways = [(-1, to) for to in range(24) if not board[to]]
    else:
        men = [p for p in range(24) if board[p] == side]
        ways = [(p, to) for p in men for to in (range(24) if len(men) == 3 else NEXT[p]) if not board[to]]
    victims, found = None, []
    for start, to in ways:
        if _closes(board, side, to, start):
            if victims is None:
                victims = _takeable(board, -side)
            found += [(start, to, take) for take in victims]
        else:
            found.append((start, to, -1))
    return found


def _do(board, side, move):
    start, to, take = move
    if start >= 0:
        board[start] = 0
    board[to] = side
    if take >= 0:
        board[take] = 0


def _undo(board, side, move):
    start, to, take = move
    board[to] = 0
    if start >= 0:
        board[start] = side
    if take >= 0:
        board[take] = -side


# -- how they think ---------------------------------------------------------------
def _worth(board, side, mine, theirs):
    """How good it looks, for whoever is to move."""
    score, men = 0, [mine, theirs]
    for p in range(24):
        who = board[p]
        if who:
            men[who != side] += 1
            free = sum(not board[q] for q in NEXT[p])
            score += (2 * free + len(NEXT[p])) * (1 if who == side else -1)
    for a, b, c in MILLS:
        line = board[a] + board[b] + board[c]
        if line == 3 or line == -3:
            score += 8 if line * side > 0 else -8
        elif (line == 2 or line == -2):
            score += 7 if line * side > 0 else -7
    return score + 45 * (men[0] - men[1])


class _Enough(Exception):
    pass


class _Thinker:
    def __init__(self, budget):
        self.left = budget

    def look(self, board, side, mine, theirs, depth, low, high):
        self.left -= 1
        if self.left < 0:
            raise _Enough
        if not mine and board.count(side) < 3:
            return -10000 - depth
        if not depth:
            return _worth(board, side, mine, theirs)
        found = moves(board, side, mine)
        if not found:
            return -10000 - depth
        found.sort(key=lambda move: move[2] < 0)
        for move in found:
            _do(board, side, move)
            try:
                score = -self.look(board, -side, theirs, mine - (mine > 0), depth - 1, -high, -low)
            finally:
                _undo(board, side, move)
            if score > low:
                low = score
                if low >= high:
                    break
        return low


def choose(board, side, mine, theirs, level, dice):
    """What somebody as good as this would do."""
    board, found = board[:], moves(board, side, mine)
    dice.shuffle(found)

    def score(move, depth, thinker, low=-99999):
        _do(board, side, move)
        try:
            return -thinker.look(board, -side, theirs, mine - (mine > 0), depth, -99999, -low)
        finally:
            _undo(board, side, move)
    if level < 3:                                                                # they look at one move, or at two, and see some of it
        easy = _Thinker(10 ** 9)
        return max(found, key=lambda move: score(move, level - 1, easy) + dice.gauss(0, 26 if level == 1 else 9))
    thinker, best, depth = _Thinker(THINKS[level]), found[0], 1
    try:
        while depth < 12:
            top, first = -99999, None
            for move in found:
                got = score(move, depth, thinker, top)
                if got > top:
                    top, first = got, move
            best = first
            if abs(top) > 9000:
                break
            found.sort(key=lambda move: move != best)                            # it is quicker to begin with the best so far
            depth += 1
    except _Enough:
        pass
    return best


# -- who is there -----------------------------------------------------------------
def is_dark(village):
    return not LIGHT <= village.minute % DAY < DARK


def level(village, person):
    score = sum(GOOD[trait] for trait in person.traits) + (person.age(village.today()) >= 60) + (person.hobby == "cribbage")
    late = "nightowl" in person.traits and village.minute % DAY >= 20 * 60
    return min(3, max(1, 2 + (score + late > 1) - (score + late < 0)))


def here(village):
    """Six people who would give you a game. They are whoever isn't at work, and if everybody is, then somebody is skiving."""
    awake = [p for p in village.living() if village.is_adult(p) and p.activity not in BUSY and not (p.you or p.guest or p.visiting)]
    idle = [p for p in awake if not p.activity.startswith("at ")] or awake
    random.Random(f"morris {village.seed} {village.minute // DAY}").shuffle(idle)
    chosen = []
    for wanted in (1, 2, 3, 1, 2, 3):                                            # some of each, where there are some
        found = next((p for p in idle if p not in chosen and level(village, p) == wanted), None)
        if found:
            chosen.append(found)
    return sorted(chosen, key=lambda p: (level(village, p), p.name))


# -- the game ------------------------------------------------------------------------
def _record(village):
    if not village.morris:
        village.morris = dict(number=0, slate={}, game=None, told=-99, star=False)
    return village.morris


def current(village):
    """The game that is on, if there is one. A game with somebody who has died is let alone."""
    game = village.morris["game"] if village.morris else None
    return game if game and (game["who"] == NOBODY or village.people[game["who"]].alive) else None


def tally(village):
    """How many people you have beaten, and whether it's enough."""
    slate = (village.morris or {}).get("slate", {})
    beaten = sum(bool(won) for won, _, _ in slate.values())
    return beaten, beaten >= STAR


def _board(game):
    return [" yt".index(what) if what != "t" else -1 for what in game["board"]]


def _write(board):
    return "".join("y" if what == 1 else "t" if what == -1 else " " for what in board)


def _say(village, game, occasion):
    nobody = game["who"] == NOBODY
    lines, used = (THERE if nobody else TALK)[occasion], game["used"].get(occasion, 0)
    game["used"][occasion] = used + 1
    order = random.Random(f"morris talk {village.seed} {game['number']} {occasion}").sample(lines, len(lines))
    return order[used % len(lines)].format(a="" if nobody else village.people[game["who"]].first)


def start(village, who):
    record, game = _record(village), current(village)
    if game and not game["over"]:
        raise ValueError("you are in the middle of a game already")
    if who == NOBODY:
        if not is_dark(village):
            raise ValueError("nobody is there after ten at night, and it isn’t ten yet")
    elif not any(p.id == who for p in here(village)):
        raise ValueError("they have just gone")
    record["number"] += 1
    game = record["game"] = dict(number=record["number"], who=who, board=" " * 24, hand=[MEN, MEN], turn=0, over="", said="", used={}, seen={}, still=0, hints=HINTS, before=None, spare=True, level=4 if who == NOBODY else level(village, village.people[who]))
    game["said"] = _say(village, game, "begin")
    steps = []
    if game["number"] % 2 == 0:                                                  # you begin the first one, and then it is turn and turn about
        _answer(village, game, steps)
    return dict(steps=steps)


def _playing(village, turn):
    game = current(village)
    if not game or game["over"]:
        raise ValueError("there is no game on")
    if type(turn) is not int or turn != game["turn"]:
        raise ValueError("that has been done already")
    return game


def _put(game, side, move, steps):
    """One pebble goes down, or along, and perhaps another comes off."""
    board, hand = _board(game), game["hand"]
    _do(board, side, move)
    mine = 0 if side == 1 else 1
    placing = hand[mine] > 0
    hand[mine] -= placing
    game["board"], game["still"] = _write(board), 0 if placing or move[2] >= 0 else game["still"] + 1
    steps.append(dict(who="you" if side == 1 else "them", move=list(move), board=game["board"], hand=hand[:]))
    if move[2] >= 0:
        game["seen"] = {}
    if not any(hand):
        key = f"{game['board']}{side}"
        game["seen"][key] = game["seen"].get(key, 0) + 1
        if game["seen"][key] >= 3 or game["still"] >= LONG:
            return "draw"
    other = 1 - mine
    if not hand[other] and board.count(-side) < 3:
        return "won" if side == 1 else "lost"
    if not moves(board, -side, hand[other]):
        return "stuck" if side == 1 else "trapped"
    return ""


def _finish(village, game, how):
    record, me = village.morris, village.people[village.you["id"]] if village.you else None
    result = dict(won="won", stuck="won", lost="lost", trapped="lost", draw="draw")[how]
    game["over"], game["before"], game["said"] = result, None, _say(village, game, how)
    record["slate"].setdefault(game["who"], [0, 0, 0])[("won", "lost", "draw").index(result)] += 1
    today, name = village.minute // DAY, me.name if me else "A visitor"
    if game["who"] == NOBODY:
        if result == "won" and record["slate"][NOBODY][0] == 1:
            village.tell(GHOSTLY.format(me=name), "village", 7, [me] if me else [])
        return
    person = village.people[game["who"]]
    resident.noticed(village, person, 3, "{me} played Nine Men’s Morris with them")
    if tally(village)[1] and not record["star"]:
        record["star"], record["told"] = True, today
        village.tell(STARRED.format(me=name), "village", 6, [me] if me else [])
    elif result == "won" and today - record["told"] >= QUIET:
        record["told"] = today
        village.tell(BEATEN[game["number"] % len(BEATEN)].format(me=name, a=person.first), "village", 4, [person] + ([me] if me else []))


def _answer(village, game, steps):
    """Their turn."""
    dice = random.Random(f"morris move {village.seed} {game['number']} {game['turn']} {game['spare']}")
    had = _board(game).count(1)
    move = choose(_board(game), -1, game["hand"][1], game["hand"][0], game["level"], dice)
    how = _put(game, -1, move, steps)
    if how:
        return _finish(village, game, how)
    if move[2] >= 0:
        flies = not game["hand"][0] and had == 4
        game["said"] = _say(village, game, "mill") + (" " + _say(village, game, "fly") if flies else "")
    elif not game["said"]:
        game["said"] = _say(village, game, "quiet")


def play(village, turn, start, to, take):
    """Your turn, and then theirs."""
    game = _playing(village, turn)
    move = (start, to, take)
    if any(type(n) is not int for n in move) or move not in moves(_board(game), 1, game["hand"][0]):
        raise ValueError("it can’t go there")
    was = {key: game[key] for key in ("board", "hand", "still")}
    game["before"] = dict(was, hand=was["hand"][:], seen=dict(game["seen"])) if game["spare"] else None
    game["turn"] += 1
    game["said"] = ""
    steps = []
    how = _put(game, 1, move, steps)
    if how:
        _finish(village, game, how)
        return dict(steps=steps)
    mine = ""
    if take >= 0:
        mine = _say(village, game, "yours")
        if not game["hand"][1] and _board(game).count(-1) == 3:
            mine += " " + _say(village, game, "flying")
        game["said"] = mine
    _answer(village, game, steps)
    if mine and not game["over"] and steps[-1]["move"][2] >= 0:
        game["said"] = f"{mine} But then: {game['said']}"
    return dict(steps=steps)


def take_back(village, turn):
    """Once in each game."""
    game = _playing(village, turn)
    if not game["spare"]:
        raise ValueError("you have had one back already")
    if not game["before"]:
        raise ValueError("there is nothing to take back yet")
    game.update(game["before"])
    game["before"], game["spare"], game["turn"] = None, False, game["turn"] + 1
    game["said"] = _say(village, game, "back")
    return dict(steps=[])


def ask(village, turn):
    """What would somebody good do? The answer isn't always right, but it is always meant."""
    game = _playing(village, turn)
    if not game["hints"]:
        raise ValueError("the pigeon has told you everything that it knows")
    game["hints"] -= 1
    return dict(steps=[], hint=list(choose(_board(game), 1, *game["hand"], 3, random.Random(f"morris hint {village.seed} {game['number']} {game['turn']}"))))


def stop(village):
    """Put the pebbles back. It only counts if it was finished."""
    if not current(village):
        raise ValueError("there is no game on")
    village.morris["game"] = None
    return dict(steps=[])


def page(village):
    game, slate, dark = current(village), (village.morris or {}).get("slate", {}), is_dark(village)

    said = set()

    def about(who):
        if who == NOBODY:
            return dict(id=NOBODY, name="Nobody", first="Nobody", level=4, good=LEVELS[4] if not slate.get(NOBODY, [0])[0] else "You have beaten it, and nobody believes you", way="The dark pebbles move by themselves.", slate=slate.get(NOBODY))
        person = village.people[who]
        how, trait = level(village, person), next((t for t in person.traits if t not in said), person.traits[0])
        said.add(trait)                                                          # so that two of them don’t sound the same
        return dict(id=who, name=person.name, first=person.first, coat=person.coat, hat=person.hat, height=person.height, age=person.age(village.today()), level=how, good=LEVELS[how], way=WAYS[trait], slate=slate.get(who))
    seen = None
    if game:
        seen = {key: game[key] for key in ("number", "board", "hand", "turn", "over", "said", "hints")}
        seen.update(who=about(game["who"]), moves=[] if game["over"] else moves(_board(game), 1, game["hand"][0]), back=bool(game["before"]) and game["spare"])
    beaten, star = tally(village)
    said.clear()
    return dict(here=([about(NOBODY)] if dark else []) + [about(p.id) for p in here(village)], dark=dark, game=seen, beaten=beaten, star=star, wanted=STAR)
