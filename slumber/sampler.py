"""
The sampler: a big piece of cloth in the village hall, with sixteen pictures to be done on
it in cross-stitch, and no picture on the lid.

Whoever drew the pattern only wrote down numbers. Each is how many stitches there are in a
row, one after another, along that line, with a gap before the next lot. That's enough to
work out every one of them, a line at a time, and nobody ever has to guess. (Other people
call these nonograms.)

The same reasoning does two jobs. The tests use it to make sure that every picture can be
finished, and whoever's helping uses it to say what comes next, and how they know.
"""
import random

from . import quilt, resident

DAY = 1440
# The threads. The letters are how the pictures are written down.
THREADS = {"r": "#c4453a", "o": "#d9792b", "y": "#e3b54a", "g": "#6d9a4a", "d": "#3f6b45", "t": "#3f8f86", "b": "#3d6690", "l": "#8fc4dc", "p": "#79446b", "k": "#33302e", "w": "#fffdf4", "n": "#7d5638",
           "c": "#e8cfa0", "s": "#8b9698", "h": "#e6a0a8"}
PICTURES = [
    ("a heart", ".r.r./rrrrr/rrrrr/.rrr./..r.."),
    ("a cottage", "..r../.rrr./rrrrr/.yny./.yny."),
    ("a duck", "...ddd..../..ddddd.../..dkddd.../ooddddd.../..dddd...n/..nnnnnnnn/.nnnnnnnnn/.nnccccnn./..nnnnnn../...oooo..."),
    ("a toadstool", "...rrrr.../..rrwrrr../.rrrrrwrr./rrwrrrrrrr/rrrrwrrwrr/.rrrrrrrr./...cccc.../...cccc.../..cccccc../gggggggggg"),
    ("the teapot", "....bb..../...bbbb.../..bbbbbb../b.bwbbwbbb/bbbbbbbb.b/bbbwbbwb.b/.bbbbbbbbb/..bbbbbb../..bbbbbb../...bbbb..."),
    ("the cat", ".k....k.../.kk..kk.../.kkkkkk.../.kykkyk.../.kkkhkk..k/..kkkk...k/..kkkkkk.k/.kkkkkkkkk/.kkkkkkkk./.kk.kk.kk."),
    ("an umbrella", "....pp..../..pppppp../.pppppppp./pppppppppp/p..pp..p.p/....nn..../....nn..../....nn..../.nn.nn..../.nnnnn...."),
    ("a fish", "....oo..../..ooooo..o/.oooooo.oo/okoooooooo/oooyyooooo/oooooooooo/.ooyyoo.oo/..ooooo..o/....oo..../.........."),
    ("a snail", "...pppp.../..phhhp.../.phppphp../.phphphp../.phphhhp.c/.phppppp.c/..phhhp.cc/c..ppp..cc/cccccccccc/.cccccccc."),
    ("the church", "....y...../....s...../...sss..../...sbs..../...sss..../...sssrrrr/...sssrrrr/...sssssss/...snssbsb/ggggnggggg"),
    ("a bee", ".ll....ll./llll..llll/llll..llll/.lllkklll./...yyyy.../..kkkkkk../..yyyyyy../..kkkkkk../...yyyy.../....kk...."),
    ("a tulip", "..r.rr.r../..rrrrrr../..rrrrrr../..rrrrrr../...rrrr.../....gg..../gg..gg..gg/ggg.gg.ggg/.gggggggg./...gggg..."),
    ("the owl", "...n.......n.../...nn.....nn.../...nnnnnnnnn.../..nnnnnnnnnnn../..nwwwnnnwwwn../..nwkwnnnwkwn../..nwwwnonwwwn../..nnnnooonnnn../.nnncccocccnnn./.nnncccccccnnn./.nnnncccccnnnn./..nnncccccnnn../...nncccccnn.../nnnnoonnnoonnnn/nnnnnnnnnnnnnnn"),
    ("the train", "..ssss........./.ssssss......../..ss.......nnnn/..kk...yy..n..n/..kk..yyyy.n..n/..kk...yy..n..n/.ttttttttttttnn/tttttttttttttnn/tttttttttttttnn/tttttttttttttnn/kkkkkkkkkkkkkkk/.rrr.rrr...rrr./.rkr.rkr...rkr./.rrr.rrr...rrr./sssssssssssssss"),
    ("a sheep", ".........www.../..wwwwwwwwwww../.wwwwwwwwwwkkk./wwwwwwwwwwkkkkk/wwwwwwwwwkkwkwk/wwwwwwwwwkkkkkk/wwwwwwwwwwkkkkk/wwwwwwwwwwkkkk./.wwwwwwwwwwkk../..wwwwwwwwww.../..wwwwwwwww..../...kk....kk..../...kk....kk..../.g.kk.g..kk..g./ggggggggggggggg"),
    ("the Flying Marrow", ".....ggggg...../...ggggggggg.../..ggdggdggdgg../.gggdggdggdggg./.gggdggdggdggg./.gggdggdggdggg./.gggdggdggdggg./..ggdggdggdgg../..ggdggdggdgg../...gdggdggdg.../....gggggggg.../.....k...k...../.....nnnnn...../.....ncncn...../.....nnnnn....."),
]


def rows_of(number):
    return PICTURES[number][1].split("/")


def answer(number):
    return [int(ch != ".") for row in rows_of(number) for ch in row]


def lots(line):
    """How long each run of stitches is, along one line."""
    return [len(run) for run in "".join("x" if v == 1 else " " for v in line).split()] or [0]


def lines(size):
    """Every row and then every column: what to call it, and which squares are in it."""
    return [(f"Row {y + 1}", [y * size + x for x in range(size)]) for y in range(size)] + [(f"Column {x + 1}", [y * size + x for y in range(size)]) for x in range(size)]


def clues(number):
    done, size = answer(number), len(rows_of(number))
    return [lots([done[p] for p in places]) for _, places in lines(size)]


def ways(clue, line):
    """Every way of putting those runs along a line that agrees with what's there. 1 is a stitch, 2 is certainly not, and 0 is not known."""
    size, found = len(line), []
    runs = [r for r in clue if r]

    def put(at, i, so_far):
        if i == len(runs):
            rest = so_far + [2] * (size - len(so_far))
            if all(v == 0 or v == r for v, r in zip(line, rest)):
                found.append(rest)
            return
        for start in range(at, size - sum(runs[i:]) - (len(runs) - i - 1) + 1):
            new = so_far + [2] * (start - len(so_far)) + [1] * runs[i]
            if i < len(runs) - 1:
                new = new + [2]
            if all(v == 0 or v == r for v, r in zip(line, new)):
                put(len(new), i + 1, new)

    put(0, 0, [])
    return found


def certain(clue, line):
    """What is the same in all of them, as [place in the line, what it is], and how many ways there were."""
    possible = ways(clue, line)
    return [[i, possible[0][i]] for i in range(len(line)) if line[i] == 0 and all(w[i] == possible[0][i] for w in possible)] if possible else [], len(possible)


def finish(number, now=None):
    """Do as much of it as can be done, one line at a time and without guessing."""
    size, which = len(rows_of(number)), clues(number)
    now, moved = list(now or [0] * size * size), True
    while moved:
        moved = False
        for clue, (_, places) in zip(which, lines(size)):
            for i, what in certain(clue, [now[p] for p in places])[0]:
                now[places[i]], moved = what, True
    return now


# -- on the table --------------------------------------------------------------------------
FINISHED = ["That’s the last of the stitches, and it’s {what}!", "It’s {what}! Somebody had thought that it was going to be a map.", "And there it is. It’s {what}, and it has been all along."]
NEWS = ["{me} has done another picture on the sampler in the village hall. It’s {what}, and people have stopped arguing about what it was going to be.",
        "There’s a new picture on the sampler in the village hall, which is by {me}. It’s {what}.",
        "{me} has finished {what}, in cross-stitch. The back of it is nearly as tidy as the front."]
ALL = "{me} has finished the sampler in the village hall, all sixteen pictures of it. People have been coming in to find the one that looks like somebody they know."


def _book(village):
    return village.sampler or dict(at=None, now={}, done=[], told=-99)


def tally(village):
    done = _book(village)["done"]
    return len(done), len(done) == len(PICTURES)


def helper(village):
    """Whoever is at the other end of the cloth, which is the same person as for the quilt."""
    return quilt.helper(village)


def current(village):
    """Which one is being done, and what there is of it so far."""
    book = _book(village)
    return None if book["at"] is None else (book["at"], [int(ch) for ch in book["now"][str(book["at"])]])


def choose(village, number):
    if type(number) is not int or not 0 <= number < len(PICTURES):
        raise ValueError("there isn’t one of those on the pattern")
    book = _book(village)
    if number in book["done"]:
        raise ValueError("that one’s finished, and nobody will let you unpick it")
    size = len(rows_of(number))
    village.sampler = dict(book, at=number, now=dict({str(number): "0" * size * size}, **book["now"]))
    return dict(said="")


def sew(village, number, now):
    """Keep what there is so far. It's finished when every stitch is in, whether or not the empty squares have been marked."""
    game = current(village)
    if not game or type(number) is not int or number != game[0]:
        raise ValueError("that isn’t the one on the table")
    if type(now) is not list or len(now) != len(game[1]) or any(type(v) is not int or not 0 <= v <= 2 for v in now):
        raise ValueError("nobody could follow that pattern")
    book = village.sampler
    if [int(v == 1) for v in now] != answer(number):
        village.sampler = dict(book, now=dict(book["now"], **{str(number): "".join(map(str, now))}))
        return dict(done=False)
    book = dict(book, at=None, now={k: v for k, v in book["now"].items() if k != str(number)}, done=book["done"] + [number])
    day, what, dice = village.minute // DAY, PICTURES[number][0], random.Random(f"sampler {village.seed} {number}")
    everything, me = len(book["done"]) == len(PICTURES), resident.you(village) if village.you else None
    if everything or day - book["told"] >= 3:
        village.tell((ALL if everything else dice.choice(NEWS)).format(me=me.name if me else "A visitor", what=what), "village", 4, [me] if me else [])
        book["told"] = day
    village.sampler = book
    return dict(done=True, number=number, said=dice.choice(FINISHED).format(what=what) + (" That’s all sixteen of them, and there’s a gold star for it." if everything else ""))


def _called(clue):
    return " and ".join([", ".join(map(str, clue[:-1])), str(clue[-1])]) if len(clue) > 1 else str(clue[0]) if clue[0] else "nought"


def ask(village):
    """What could be done next, and how anybody would know. If there's a mistake, that comes first."""
    game, who = current(village), helper(village)
    if not game or not who:
        raise ValueError("there’s nobody there to ask")
    number, now = game
    size, right = len(rows_of(number)), answer(number)
    wrong = [p for p, v in enumerate(now) if v and (v == 1) != bool(right[p])]
    if wrong:
        p = wrong[0]
        said = "That stitch will have to come out" if now[p] == 1 else "There’s a stitch to go in where you’ve said that it’s empty"
        return dict(said=f"“{said}. It’s in row {p // size + 1}, column {p % size + 1}.” It was {who.first} who saw it.", cells=[[p, 0]])
    best = None
    for clue, (name, places) in zip(clues(number), lines(size)):
        line = [now[p] for p in places]
        found, many = certain(clue, line)
        if found and (best is None or (many, -len(found)) < best[0]):
            best = (many, -len(found)), clue, name, places, line, found
    if best is None:
        raise ValueError("there’s nothing left to say about it")
    (many, _), clue, name, places, line, found = best
    one, several, sure = len(found) == 1, len(clue) > 1, [i for i, v in found if v == 1]
    if clue == [0]:
        why = f"{name} is nought, so there’s nothing in it at all."
    elif line.count(1) == sum(clue):
        why = f"{name} has got all of its stitches, so {'the other square' if one else 'the rest of it'} must be empty."
    elif many == 1 and not any(line):
        why = f"{name} is {_called(clue)}" + (f". With a gap in between, that takes up the whole {size}, so there’s only one way to do it." if several and sum(clue) + len(clue) - 1 == size else f", which is all of it.")
    elif many == 1:
        why = f"{name} is {_called(clue)}, and there’s only one way left to do it."
    elif sure:
        found = [f for f in found if f[1] == 1]
        why = f"{name} is {_called(clue)}. Try {'them' if several else 'it'} as far one way as {'they’ll' if several else 'it’ll'} go, and then as far the other. There’s a stitch in {'this square' if len(found) == 1 else 'these squares'} every time."
    else:
        why = f"{name} is {_called(clue)}, and nothing in it can get as far as {'this square' if one else 'these squares'}. {'It’s' if one else 'They’re'} empty."
    return dict(said=f"“{why}” {who.first} has got a finger on it.", cells=[[places[i], v] for i, v in found])


def page(village):
    book, game, who = _book(village), current(village), helper(village)
    return dict(threads=THREADS, helper=dict(id=who.id, name=who.name, first=who.first) if who else None, star=tally(village)[1],
                pieces=[dict(size=len(rows_of(n)), begun="1" in book["now"].get(str(n), ""), **(dict(name=PICTURES[n][0], art=PICTURES[n][1]) if n in book["done"] else {})) for n in range(len(PICTURES))],
                game=dict(number=game[0], size=len(rows_of(game[0])), clues=clues(game[0]), now=game[1]) if game else None)
