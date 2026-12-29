"""
The marble run. It's on the back of the village hall door, and it's made of drainpipe.

There are seven pegs across and seven down. A marble is let go at the top, and falls one row at a
time until it gets to the jam jars at the bottom. A ramp moves it over by one. A flap sends the
first marble one way and the next one the other. A colander lets the little ones through, and rolls
the big ones off to the side. Anything that hits a coat hook ends up on the floor.

A board is written down as forty-nine letters, a row at a time: see PARTS. Everything about where
the marbles go is worked out here, and web/marbles.js only draws it.
"""
import random

from . import words

WIDE, DEEP = 7, 7
PARTS = {"ramp": "rl", "flap": "RL", "sieve": "><", "bell": "o"}        # what each of them looks like, facing right and facing left
SORT = {letter: part for part, letters in PARTS.items() for letter in letters}
HOOK, NOTHING = "#", "."
# What's nailed on already; what comes out of the top, and where, with a "b" for a big one; and one way of doing it.
LEVELS = [
    (".....................................#.....#.....", "3b", "......................................l.....l...."),
    (".......................#............#.....#.#....", "3b", "........................l............l.....l....."),
    ("..................#............##........#.......", "1b 5b", ".................................l.....l.....l..."),
    (".......#...........................#...#.........", "3b 3b", "......................................R.....r...."),
    ("....................#.......#..........#.........", "3b 3s", "......................................r.......<.."),
    (".............#..#.#...........#................#.", "3b 3s", ".................r.......<......r.......r........"),
    ("................#....................#.....#.#...", "3b 3b", "........................l.....l.....R.......l...."),
    ("..............#...#..#...........R......#...#....", "3b 3b 3b", ".................r.......R...................l..l"),
    ("........#..........#.....##......................", "3b 3b 3b 3b", "........................L.....r.......L.....r...."),
    ("............#......#.......#...<..#.....#.......#", "3b 3b 3s 3s", ".....................................rR......rr.."),
    ("..................#.......#....#..........#..#...", "3b 3s 3b 3s", ".................>......l.....l............R....."),
    ("..................##.#...l#...#.......#..........", "3b 3s 3b 3s 3b", ".................>......r......Rr.......L........"),
    ("...........#........##......#.#...##...L...#.....", "3b 3s 3b 3b 3s 3s", ".................r.......>......Rr....l.....L...."),
    ("..........<.......#.............#.##.#..##...#...", "3b 3b 3s 3b 3s 3s", ".......................Rl.....Lr......l.......l.."),
    (".......#..#...............#..#..#........#...>..#", "2b 4b 2s 4s 2b 4s", ".........................L....rl.....l.....L....."),
]
NAMES = ["Round the hook", "The long way down", "Two at once", "The flap", "The colander", "Mind the gap", "One each", "The draught excluder", "Three and one", "Bigs and littles", "The turnstile", "Five go down", "The coat rack", "Rush hour", "The village hall express"]
TUNE = "3b 3s 2b 4s 3b 1s 5b 3s"                # what comes down when it's your own
WELL = ["It works. {child} has made a noise that only dogs can hear.", "Straight in. {child} would like to do it another forty times.", "They’ve all gone in. {child} says “Again.”", "That’s it. {child} is pretending to have known all along.",
        "All in the right jars. The caretaker has stopped to watch, and is holding a mop, and has forgotten why."]
LOOKS = ["Under the piano", "Behind the radiator", "In somebody’s shoe", "Down the back of the stage", "In the tea urn"]


def _drops(text):
    return [(int(one[0]), one[1]) for one in text.split()]


def roll(board, drops):
    """Let them all go, one after another. It says which column each of them was in at every row, and None if it's come off."""
    turned, paths = {}, []
    for column, size in drops:
        path = [column]
        for row in range(DEEP):
            at = row * WIDE + path[-1]
            part = board[at]
            if part == HOOK:
                path.append(None)
                break
            across = 0
            if part in "rl":
                across = 1 if part == "r" else -1
            elif part in "RL":
                across = (1 if part == "R" else -1) * (-1 if turned.get(at, 0) % 2 else 1)
                turned[at] = turned.get(at, 0) + 1
            elif part in "><" and size == "b":
                across = 1 if part == ">" else -1
            if not 0 <= path[-1] + across < WIDE:
                path.append(None)
                break
            path.append(path[-1] + across)
        paths.append(path)
    return paths


def _both(under, over):
    return "".join(b if a == NOTHING else a for a, b in zip(under, over))


def wanted(n):
    """What there should be in each of the jars at the end, as how many big ones and how many little ones."""
    fixed, drops, answer = LEVELS[n]
    return _count(roll(_both(fixed, answer), _drops(drops)), _drops(drops))


def _count(paths, drops):
    jars = [[0, 0] for _ in range(WIDE)]
    for path, (_, size) in zip(paths, drops):
        if path[-1] is not None:
            jars[path[-1]][size == "s"] += 1
    return jars


def supply(n):
    """The parts in the box: just enough of them, and no more."""
    return {part: sum(SORT.get(letter) == part for letter in LEVELS[n][2]) for part in PARTS}


def _book(village):
    return dict(dict(done=[], at=None, boards={}, own=NOTHING * WIDE * DEEP), **(village.marbles or {}))


def _child(village):
    children = [p for p in village.living() if not (village.is_adult(p) or p.guest or p.visiting or p.you)]
    return random.Random(f"marbles {village.seed} {village.minute // 1440}").choice(children) if children else None


def _own(book):
    return book["at"] == len(LEVELS)


def _level(book):
    if book["at"] is None:
        raise ValueError("you’ll have to choose one first")
    return book["at"]


def _mine(book):
    return book["own"] if _own(book) else book["boards"].get(str(book["at"]), NOTHING * WIDE * DEEP)


def _open(book, n):
    """They're done in order, but there are always three to choose from, in case one of them is annoying you."""
    return n in book["done"] or n in [k for k in range(len(LEVELS)) if k not in book["done"]][:3]


def choose(village, n):
    book = _book(village)
    if type(n) is not int or not 0 <= n <= len(LEVELS):
        raise ValueError("there isn’t one of that number")
    if n < len(LEVELS) and not _open(book, n):
        raise ValueError("that one hasn’t been put up yet")
    village.marbles = dict(book, at=n)
    return ""


def put(village, board):
    """This is how it is now. All of it is sent every time, because it's only forty-nine letters."""
    book = _book(village)
    n = _level(book)
    if type(board) is not str or len(board) != WIDE * DEEP or not set(board) <= set(SORT) | {NOTHING}:
        raise ValueError("that isn’t how the pegs go")
    if _own(book):
        village.marbles = dict(book, own=board)
        return ""
    if any(a != NOTHING and b != NOTHING for a, b in zip(LEVELS[n][0], board)):
        raise ValueError("there’s something nailed on there already")
    if any(sum(SORT.get(letter) == part for letter in board) > many for part, many in supply(n).items()):
        raise ValueError("there aren’t any more of those in the box")
    village.marbles = dict(book, boards=dict(book["boards"], **{str(n): board}))
    return ""


def ask(village):
    """Somebody small has been watching, and puts one of them right."""
    book = _book(village)
    n = _level(book)
    if _own(book):
        raise ValueError("it’s your own one, so there’s no wrong way to do it")
    mine, answer, child = _mine(book), LEVELS[n][2], _child(village)
    who = child.first if child else "The caretaker"
    wrong = [i for i in range(len(answer)) if answer[i] != NOTHING and mine[i] != answer[i]]
    if not wrong:
        return f"{who} looks at it, and at you, and says “Just let them go!”"
    at, board = wrong[0], list(mine)
    part = SORT[answer[at]]
    # If the one that's needed is somewhere that it shouldn't be, it comes from there.
    spare = [i for i in range(len(board)) if i != at and SORT.get(board[i]) == part and board[i] != answer[i]]
    if sum(SORT.get(letter) == part for letter in mine) >= supply(n)[part] and SORT.get(mine[at]) != part and spare:
        board[spare[0]] = NOTHING
    board[at] = answer[at]
    village.marbles = dict(book, boards=dict(book["boards"], **{str(n): "".join(board)}))
    return f"{who} can’t bear it any longer, and has put {dict(ramp='a ramp', flap='a flap', sieve='a colander')[part]} where it ought to go."


def let_go(village):
    """Pull out the peg."""
    book = _book(village)
    n = _level(book)
    if _own(book):
        return dict(paths=roll(book["own"], _drops(TUNE)), well=None, said="")
    drops, child = _drops(LEVELS[n][1]), _child(village)
    paths = roll(_both(LEVELS[n][0], _mine(book)), drops)
    lost, well = sum(path[-1] is None for path in paths), _count(paths, drops) == wanted(n)
    if not well:
        if lost:
            where = LOOKS[(n + lost) % len(LOOKS)]
            return dict(paths=paths, well=False, said=f"{words.NUMBERS[lost].capitalize()} of them ended up on the floor. {where}, to be exact." if lost < len(paths) or lost > 1 else f"It’s on the floor. {where}, to be exact.")
        return dict(paths=paths, well=False, said="They all landed in a jar, but they’re not all in the right one." if len(paths) > 1 else "It’s in a jar, but it isn’t in the right one.")
    said, first = WELL[n % len(WELL)].format(child=child.first if child else "The caretaker"), n not in book["done"]
    if first:
        book["done"] = book["done"] + [n]
        village.marbles = book
        for p in village.living():
            if not village.is_adult(p):
                p.mood += 2
        if len(book["done"]) == len(LEVELS):
            said = "That’s the last of the fifteen, and there’s a gold star for it. The marble run is staying up for good. There was a vote."
            village.tell("The marble run on the back of the hall door is finished, and it works. The parish council had a short meeting about it, and then a long go on it.", "village", 6, [child] if child else [])
    return dict(paths=paths, well=True, said=said)


def tally(village):
    done = len(_book(village)["done"])
    return done, done == len(LEVELS)


def page(village):
    book, child = _book(village), _child(village)
    n, game = book["at"], None
    if n is not None:
        own = _own(book)
        game = dict(number=n, own=own, name="Your own one" if own else NAMES[n], fixed=NOTHING * WIDE * DEEP if own else LEVELS[n][0], mine=_mine(book), drops=_drops(TUNE if own else LEVELS[n][1]), wanted=None if own else wanted(n),
                    supply=None if own else supply(n), done=n in book["done"])
    return dict(levels=[dict(name=name, done=k in book["done"], open=_open(book, k)) for k, name in enumerate(NAMES)], game=game, star=tally(village)[1], child=dict(id=child.id, name=child.name) if child else None, parts=PARTS)
