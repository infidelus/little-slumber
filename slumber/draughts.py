"""Draughts.

There's a board behind the bar, and a biscuit tin with twenty-four draughts in it, one of which is a button. These
are the English rules, which are the ones that everybody's grandfather knew:

A man goes one square forwards, on the slant. A king can go backwards as well. If one of theirs is next to you, and
there's an empty square straight behind it, you jump over it and take it off, and if you can take another from there
then you've got to. If you can take something, you must, though you can choose which. A man that gets to the far side
is crowned, and that's the end of the turn. You've lost if you can't move, which is usually because there's nothing
left to move.

There are thirty-two squares that get used, numbered along the rows from the top. Whoever is at the bottom goes up
the board, and has got "m" for a man and "M" for a king. The other side has "t" and "T". A move is a list of squares:
where it was, and then everywhere that it comes down.
"""

import random

from . import morris, resident

DAY = 1440
FRIEND = "friend"                    # whoever is sitting next to you
SPOTS = [(x, y) for y in range(8) for x in range(8) if (x + y) % 2]
AT = {spot: n for n, spot in enumerate(SPOTS)}
UP, DOWN = ((-1, -1), (1, -1)), ((-1, 1), (1, 1))
WAYS = dict(m=UP, t=DOWN, M=UP + DOWN, T=UP + DOWN)
STEP = {kind: [[AT[x + a, y + b] for a, b in ways if (x + a, y + b) in AT] for x, y in SPOTS] for kind, ways in WAYS.items()}
HOP = {kind: [[(AT[x + a, y + b], AT[x + 2 * a, y + 2 * b]) for a, b in ways if (x + 2 * a, y + 2 * b) in AT] for x, y in SPOTS] for kind, ways in WAYS.items()}
START = "t" * 12 + "." * 8 + "m" * 12
THEIRS = dict(m="tT", M="tT", t="mM", T="mM")
LONG = 60                            # turns without a man going forwards, or anything being taken, and then it's a draw
QUIET, STAR = 6, 3                   # days before you're in the news about it again, and how many people to beat
THINKS = {1: (1, 45), 2: (3, 18), 3: (5, 3)}       # how many moves ahead they look, and how much of it they get wrong

TALK = {
    "start": ["{a} has found the board, and is using a button for the one that’s missing.", "“I haven’t played this since school,” says {a}, setting them all out in about four seconds.", "{a} has blown the dust off, mostly on to you.", "{a} says that there’s no talking, and then talks."],
    "eaten": ["“Thank you,” says {a}, and puts it in the lid.", "{a} takes it, and says that you had to do that, really.", "“Oh, that’s a pity,” says {a}, who doesn’t think so.", "{a} hops over, and makes a small noise like a frog."],
    "many": ["{a} went hop, hop, hop, and has got rather a lot of yours in the lid.", "“And that one. And that one,” says {a}.", "{a} did that all in one go, and then looked out of the window."],
    "bite": ["“I meant that,” says {a}.", "{a} watches it go, and says nothing, for quite a while.", "“Have it,” says {a}. “It was the button.”", "{a} asks if you’re sure that you’re allowed to do that. You are."],
    "crowned": ["{a} would like it crowned, please, and says “please” twice.", "{a} has got a king, and has sat up straighter.", "“Your Majesty,” says {a}, to a draught."],
    "quiet": ["“Your go,” says {a}.", "{a} slides it across with one finger.", "{a} picks one up, puts it back, and moves the one next to it.", "{a} says “hm”, in a way that you’re meant to notice.", "{a} has moved, and is now looking very hard at a different corner.", "{a} says that it’s all about the middle.", "{a} taps it twice when it’s down. It doesn’t mean anything."],
    "lost": ["That’s that. {a} has won, and is putting them back in the tin, in order.", "You can’t move. {a} has won, and has offered to show you where it went wrong, which was at the beginning.", "{a} has won, and says that you were unlucky, which is kind."],
    "won": ["{a} can’t move. You’ve won, and {a} is looking underneath the board.", "You’ve won. {a} shakes your hand, and says that the light was in the way.", "You’ve won, and {a} says that it’s only a game, and isn’t it getting late?"],
    "draw": ["You’ve been chasing each other round and round. {a} says that it’s a draw, and that somebody ought to put the kettle on."],
    "back": ["“Go on, then,” says {a}. “I didn’t see that.” You only get one of those."],
}
NEWS = "{me} has beaten {a} at draughts. {a} says that there was a button on the board."


# -- the rules ------------------------------------------------------------------
def moves(board, up):
    """Everything that this side can do. If there's anything to take, it's only the ones that take something."""
    man, king = ("m", "M") if up else ("t", "T")
    found = []
    for at, kind in enumerate(board):
        if kind == man or kind == king:
            _hops(board, kind, [at], frozenset(), found)
    if found:
        return found
    return [[at, to] for at, kind in enumerate(board) if kind == man or kind == king for to in STEP[kind][at] if board[to] == "."]


def _hops(board, kind, path, gone, found):
    on = False
    for over, to in HOP[kind][path[-1]]:
        if board[over] in THEIRS[kind] and over not in gone and (board[to] == "." or to == path[0]):
            on = True
            if kind in "mt" and _far(kind, to):                                  # it's crowned, and that's the end of it
                found.append(path + [to])
            else:
                _hops(board, kind, path + [to], gone | {over}, found)
    if not on and len(path) > 1:
        found.append(path)


def _far(kind, at):
    return at < 4 if kind == "m" else at > 27


def between(was, to):
    """What was jumped over, or -1 if it was only a step."""
    (x, y), (a, b) = SPOTS[was], SPOTS[to]
    return AT[(x + a) // 2, (y + b) // 2] if abs(x - a) == 2 else -1


def after(board, path):
    squares = list(board)
    kind = squares[path[0]]
    squares[path[0]] = "."
    for was, to in zip(path, path[1:]):
        over = between(was, to)
        if over >= 0:
            squares[over] = "."
    squares[path[-1]] = kind.upper() if kind in "mt" and _far(kind, path[-1]) else kind
    return "".join(squares)


# -- how they think ---------------------------------------------------------------
def _worth(board):
    """How good it looks from the bottom."""
    total = 0
    for at, kind in enumerate(board):
        if kind != ".":
            x, y = SPOTS[at]
            middle = 3 if 2 <= x <= 5 and 2 <= y <= 5 else 0
            if kind == "m":
                total += 100 + (7 - y) * 2 + middle + (6 if y == 7 else 0)       # the back row keeps their kings out
            elif kind == "t":
                total -= 100 + y * 2 + middle + (6 if y == 0 else 0)
            else:
                total += (160 + 2 * middle) * (1 if kind == "M" else -1)
    # Whoever's in front would like to swap, and whoever's behind wouldn't.
    return total + total * 4 // (32 - board.count("."))


def _look(board, up, deep, low, high):
    found = moves(board, up)
    if not found:
        return -9000 - deep
    taking = between(found[0][0], found[0][1]) >= 0
    if deep <= 0 and not (taking and deep > -8):                                 # never stop in the middle of a fight
        return _worth(board) if up else -_worth(board)
    for path in found:
        low = max(low, -_look(after(board, path), not up, deep - 1, -high, -low))
        if low >= high:
            break
    return low


def choose(board, up, level, dice):
    """What somebody as good as this would do."""
    found = moves(board, up)
    if len(found) == 1:
        return found[0]
    deep, muddle = THINKS[level]
    return max(found, key=lambda path: -_look(after(board, path), not up, deep - 1, -99999, 99999) + dice.random() * muddle)


# -- the game ------------------------------------------------------------------------
def _record(village):
    if not village.draughts:
        village.draughts = dict(number=0, slate={}, game=None, told=-99)
    return village.draughts


def current(village):
    """The game that is on, if there is one. A game with somebody who has died is let alone."""
    game = village.draughts["game"] if village.draughts else None
    return game if game and (game["who"] == FRIEND or village.people[game["who"]].alive) else None


def tally(village):
    """How often you've won, and whether it's been against enough different people."""
    slate = village.draughts["slate"] if village.draughts else {}
    return sum(won for won, _, _ in slate.values()), sum(won > 0 for won, _, _ in slate.values()) >= STAR


def _say(village, game, occasion):
    lines, used = TALK[occasion], game["used"].get(occasion, 0)
    game["used"][occasion] = used + 1
    order = random.Random(f"draughts talk {village.seed} {game['number']} {occasion}").sample(lines, len(lines))
    return order[used % len(lines)].format(a=village.people[game["who"]].first)


def start(village, who, first):
    record, game = _record(village), current(village)
    if game and not game["over"]:
        raise ValueError("you are in the middle of a game already")
    if type(first) is not bool:
        raise ValueError("either you go first, or you don’t")
    if type(who) is not str or who != FRIEND and not any(p.id == who for p in morris.here(village)):
        raise ValueError("they have just gone")
    record["number"] += 1
    game = record["game"] = dict(number=record["number"], who=who, board=START, up=first or who == FRIEND, turn=0, idle=0, over="", said="", used={}, before=None, spare=True, level=0 if who == FRIEND else morris.level(village, village.people[who]))
    steps = []
    if who != FRIEND:
        game["said"] = _say(village, game, "start")
        if not first:
            _answer(village, game, steps)
    return dict(steps=steps)


def _playing(village, turn):
    game = current(village)
    if not game or game["over"]:
        raise ValueError("there is no game on")
    if type(turn) is not int or turn != game["turn"]:
        raise ValueError("that has been done already")
    return game


def _put(game, path, steps):
    """Somebody moves. Gives who has won, or "draw", if that was the end."""
    was = game["board"]
    board = after(was, path)
    took = sum(between(a, b) >= 0 for a, b in zip(path, path[1:]))
    crowned = board[path[-1]] != was[path[0]]
    steps.append(dict(up=game["up"], path=list(path), board=board, took=took, crowned=crowned))
    game["idle"] = 0 if took or was[path[0]] in "mt" else game["idle"] + 1
    game["board"], game["up"], game["turn"] = board, not game["up"], game["turn"] + 1
    if not moves(board, game["up"]):
        return "top" if game["up"] else "bottom"
    return "draw" if game["idle"] >= LONG else ""


def _finish(village, game, how):
    record = village.draughts
    game["over"], game["before"] = how, None
    if game["who"] == FRIEND:
        game["said"] = {"draw": "You’ve been chasing each other round and round, so it’s a draw.", "top": "The white ones have won.", "bottom": "The red ones have won."}[how]
        return
    won, person = how == "bottom", village.people[game["who"]]
    game["said"] = _say(village, game, "draw" if how == "draw" else "won" if won else "lost")
    slate = record["slate"].setdefault(game["who"], [0, 0, 0])
    slate[2 if how == "draw" else not won] += 1
    resident.noticed(village, person, 3, "{me} played draughts with them")
    if won:
        today, me = village.minute // DAY, resident.you(village) if village.you else None
        if today - record["told"] >= QUIET:
            record["told"] = today
            village.tell(NEWS.format(me=me.name if me else "A visitor", a=person.first), "village", 3, [p for p in (me, person) if p])


def _answer(village, game, steps):
    dice = random.Random(f"draughts move {village.seed} {game['number']} {game['turn']} {game['spare']}")
    how = _put(game, choose(game["board"], game["up"], game["level"], dice), steps)
    if how:
        _finish(village, game, how)
    elif steps[-1]["took"]:
        game["said"] = _say(village, game, "many" if steps[-1]["took"] > 1 else "eaten")
    elif steps[-1]["crowned"]:
        game["said"] = _say(village, game, "crowned")
    elif not game["said"]:
        game["said"] = _say(village, game, "quiet")


KEPT = ("board", "up", "idle")


def play(village, turn, path):
    """Your turn, and then theirs, if there's somebody in the village on the other side."""
    game = _playing(village, turn)
    if type(path) is not list or not all(type(n) is int for n in path):
        raise ValueError("it can’t go there")
    can = moves(game["board"], game["up"])
    if path not in can:
        raise ValueError("you’ve got to take something, if you can" if between(can[0][0], can[0][1]) >= 0 else "it can’t go there")
    friend = game["who"] == FRIEND
    game["before"] = {key: game[key] for key in KEPT} if game["spare"] or friend else None
    steps, game["said"] = [], ""
    how = _put(game, path, steps)
    if how:
        _finish(village, game, how)
    elif not friend:
        if steps[0]["took"]:
            game["said"] = _say(village, game, "bite")
        _answer(village, game, steps)
    return dict(steps=steps)


def take_back(village, turn):
    """Once in each game, against somebody in the village. Two people at one table can settle it between themselves."""
    game = _playing(village, turn)
    if game["who"] != FRIEND and not game["spare"]:
        raise ValueError("you have had one back already")
    if not game["before"]:
        raise ValueError("there is nothing to take back yet")
    game.update(game["before"])
    game["before"], game["spare"], game["turn"] = None, False, game["turn"] + 1
    game["said"] = "" if game["who"] == FRIEND else _say(village, game, "back")
    return dict(steps=[])


def stop(village):
    """Put it back in the tin. It only counts if it was finished."""
    if not current(village):
        raise ValueError("there is no game on")
    village.draughts["game"] = None
    return dict(steps=[])


def page(village):
    game, record = current(village), village.draughts or {}

    def about(who):
        person = village.people[who]
        return dict(id=who, name=person.name, first=person.first, coat=person.coat, hat=person.hat, height=person.height, age=person.age(village.today()), good=morris.LEVELS[morris.level(village, person)], slate=record.get("slate", {}).get(who))
    seen = None
    if game:
        seen = {key: game[key] for key in ("number", "board", "up", "turn", "over", "said")}
        seen.update(friend=game["who"] == FRIEND, who=None if game["who"] == FRIEND else about(game["who"]), moves=[] if game["over"] else moves(game["board"], game["up"]), back=bool(game["before"]), left=LONG - game["idle"])
    return dict(here=[about(p.id) for p in morris.here(village)], game=seen, beaten=sum(won > 0 for won, _, _ in record.get("slate", {}).values()), star=STAR)
