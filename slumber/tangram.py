"""
The broken tile, which is a tangram: seven pieces that make a square, and also a crab.

The pieces only turn by quarters, and every corner of every piece is always on a whole number,
so whether a picture is finished can be worked out exactly. Each unit square is cut into four
little triangles by its diagonals, and a piece is a set of those. If the seven pieces cover the
same triangles as the picture does, it's done, however you did it. Most of them can be done in
more than one way.

What each picture turns out to be is a secret until you've finished it.
"""
from functools import lru_cache

# The corners of each piece, the first way up: two large triangles, one middling, two small, a square, and the one that nobody can name.
SHAPES = {"L": [(0, 0), (4, 0), (2, 2)], "M": [(0, 0), (2, 0), (0, 2)], "S": [(0, 0), (2, 0), (1, 1)], "Q": [(1, 0), (2, 1), (1, 2), (0, 1)], "P": [(0, 0), (2, 0), (3, 1), (1, 1)]}
PIECES = "LLMSSQP"
WIDE, HIGH = 12, 15                              # the table, with room for all of the pieces underneath
ENOUGH = 10                                      # how many to do without any help, for a gold star
# What it is, what's said about it, and one way of doing it: which way up each piece is, and where. The easiest are first. New ones go at the end.
PICTURES = [
    ("spanner", "A spanner", "It’s the wrong size. It always is.", [(1, 1, 1), (3, 1, 3), (0, 0, 0), (0, 2, 0), (1, 2, 5), (0, 0, 1), (1, 3, 0)]),
    ("trousers", "A pair of trousers", "They’ve been on the line since Monday.", [(1, 3, 0), (0, 1, 0), (3, 4, 3), (2, 0, 4), (3, 1, 0), (0, 1, 1), (3, 1, 2)]),
    ("fir", "A fir tree", "It drops needles, even though it’s made of tile.", [(2, 0, 3), (2, 0, 0), (1, 1, 2), (2, 2, 5), (3, 3, 2), (0, 0, 2), (2, 0, 5)]),
    ("rosette", "A rosette", "Highly Commended, which is what they give you when they can’t think why not.", [(3, 1, 3), (2, 0, 0), (1, 2, 2), (0, 0, 2), (1, 2, 5), (0, 2, 3), (3, 0, 2)]),
    ("crab", "A crab", "It’s a crab. Mind your fingers.", [(2, 2, 1), (0, 1, 3), (3, 0, 1), (0, 2, 1), (1, 0, 0), (0, 1, 1), (3, 5, 0)]),
    ("nestbox", "A nest box", "There’s a blue tit looking at it already.", [(0, 2, 2), (2, 1, 0), (2, 3, 3), (0, 0, 2), (3, 1, 3), (0, 1, 2), (2, 1, 4)]),
    ("cup", "The cup", "The village has never won one, so somebody’s asked whether it can be kept.", [(3, 2, 1), (2, 1, 4), (1, 0, 1), (0, 3, 2), (1, 3, 3), (0, 2, 0), (2, 3, 1)]),
    ("timer", "An egg timer", "That’s three minutes. The eggs took ten.", [(0, 0, 0), (2, 0, 2), (3, 4, 2), (0, 4, 0), (1, 2, 1), (0, 3, 0), (3, 3, 1)]),
    ("bath", "The bath", "Somebody’s left a ring round it already.", [(0, 0, 2), (2, 2, 2), (3, 0, 0), (0, 5, 3), (1, 7, 0), (0, 6, 1), (0, 4, 2)]),
    ("rocket", "A rocket", "It’s to stay on the ground. There’s a rule about it, after last November.", [(3, 1, 0), (1, 1, 2), (1, 1, 0), (2, 1, 5), (3, 0, 5), (0, 0, 4), (3, 3, 4)]),
    ("present", "A present", "It’s wrapped, and there’s a bow on it. It’s probably socks.", [(2, 1, 2), (0, 1, 0), (0, 1, 2), (0, 4, 1), (1, 4, 2), (0, 3, 1), (0, 0, 1)]),
    ("lighthouse", "A lighthouse", "It’s eleven miles to the sea, so it’s mostly for show.", [(1, 1, 3), (3, 1, 1), (3, 2, 6), (1, 2, 1), (2, 0, 7), (0, 1, 0), (3, 1, 5)]),
    ("pin", "A drawing pin", "You found it before your foot did. That’s a good day.", [(0, 2, 0), (3, 2, 2), (2, 2, 4), (0, 1, 1), (1, 3, 2), (0, 2, 1), (0, 0, 0)]),
    ("rabbit", "A rabbit", "It’s a rabbit, from behind. That’s how you generally see them.", [(3, 2, 3), (1, 0, 3), (2, 1, 0), (0, 0, 3), (3, 1, 0), (0, 2, 2), (2, 0, 2)]),
    ("person", "Somebody", "It’s got somebody’s ears, but nobody will say whose.", [(1, 1, 3), (2, 0, 0), (0, 1, 3), (0, 2, 2), (3, 3, 5), (0, 0, 5), (0, 0, 2)]),
    ("bat", "A bat", "It’s a bat. It’s the right way up, so it must have got up early.", [(2, 3, 0), (0, 0, 2), (2, 1, 0), (0, 6, 2), (3, 3, 0), (0, 5, 2), (2, 3, 2)]),
    ("boat", "A paper boat", "It floats beautifully, for about as long as you’d expect.", [(2, 2, 2), (0, 4, 2), (3, 4, 0), (0, 1, 3), (1, 3, 0), (0, 2, 1), (0, 0, 2)]),
    ("arrow", "An arrow", "It points to the ceiling. There’s nothing up there.", [(2, 2, 1), (0, 1, 3), (3, 2, 4), (1, 3, 4), (2, 1, 1), (0, 2, 0), (2, 0, 2)]),
    ("crown", "A crown", "It’s been on six heads already, and the postie’s still wearing it.", [(2, 1, 2), (3, 1, 0), (1, 2, 1), (1, 0, 0), (2, 2, 0), (0, 4, 0), (3, 4, 1)]),
    ("tulip", "A tulip", "It’ll last longer than the real ones did.", [(1, 2, 0), (3, 0, 0), (2, 0, 2), (0, 1, 5), (3, 2, 2), (0, 2, 3), (0, 0, 4)]),
    ("fox", "A fox", "It’s a fox, and it knows about the hens.", [(2, 1, 2), (3, 1, 0), (1, 2, 1), (0, 2, 4), (1, 0, 2), (0, 4, 2), (1, 4, 0)]),
    ("cat", "A cat", "It’s a cat. It’s sitting on the piece that you were looking for.", [(1, 2, 0), (3, 0, 0), (2, 0, 2), (0, 1, 1), (3, 2, 2), (0, 2, 3), (0, 0, 4)]),
    ("heart", "A heart", "Somebody in the village has gone red, and won’t say why.", [(1, 2, 0), (3, 4, 0), (3, 1, 1), (0, 2, 4), (1, 0, 1), (0, 1, 0), (0, 1, 3)]),
    ("tile", "The tile", "It’s the tile, from before somebody dropped it. That’s all of the pieces, so nobody need know.", [(0, 0, 0), (1, 2, 0), (3, 0, 2), (2, 2, 3), (3, 1, 1), (0, 1, 2), (3, 0, 0)]),
]


def _neat(points):
    left, top = min(x for x, _ in points), min(y for _, y in points)
    return [(x - left, y - top) for x, y in points]


def _ways(shape):
    """Every different way up that a piece can be."""
    found = {}
    for over in (0, 1):
        points = [(-x, y) if over else (x, y) for x, y in shape]
        for _ in range(4):
            neat = _neat(points)
            found.setdefault(tuple(sorted(neat)), neat)
            points = [(-y, x) for x, y in points]
    return list(found.values())


def _within(x, y, points):
    inside = False
    for (a, b), (c, d) in zip(points, points[1:] + points[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            inside = not inside
    return inside


MIDDLES = [(.5, .17), (.83, .5), (.5, .83), (.17, .5)]                   # of the top, right, bottom and left triangles in a square
WAYS = {kind: _ways(shape) for kind, shape in SHAPES.items()}
CELLS = {kind: [[(x, y, n) for x in range(4) for y in range(4) for n, (a, b) in enumerate(MIDDLES) if _within(x + a, y + b, points)] for points in ways] for kind, ways in WAYS.items()}


def _covered(pieces):
    return [(x + across, y + down, n) for kind, (way, across, down) in zip(PIECES, pieces) for x, y, n in CELLS[kind][way]]


@lru_cache(maxsize=None)
def picture(number):
    """Which triangles are in the picture, and how far it's been moved to be in the middle of the table."""
    cells = _covered(PICTURES[number][3])
    left, wide = min(x for x, _, _ in cells), max(x for x, _, _ in cells) + 1
    top, high = min(y for _, y, _ in cells), max(y for _, y, _ in cells) + 1
    across, down = (WIDE - (wide - left)) // 2 - left, (9 - (high - top)) // 2 - top
    return frozenset((x + across, y + down, n) for x, y, n in cells), across, down


# Where the pieces are to begin with, underneath.
TRAY = [(0, 0, 10), (2, 5, 9), (0, 10, 9), (0, 0, 13), (2, 3, 13), (0, 9, 12), (0, 5, 13)]


def _book(village):
    return dict(dict(done={}, now=None), **(village.tangram or {}))


def _checked(pieces):
    if type(pieces) is not list or len(pieces) != len(PIECES):
        raise ValueError("there ought to be seven pieces")
    for kind, piece in zip(PIECES, pieces):
        if type(piece) is not list or len(piece) != 3 or any(type(n) is not int for n in piece) or not 0 <= piece[0] < len(WAYS[kind]):
            raise ValueError("one of the pieces has gone under the table")
        points = WAYS[kind][piece[0]]
        if not (0 <= piece[1] <= WIDE - max(x for x, _ in points) and 0 <= piece[2] <= HIGH - max(y for _, y in points)):
            raise ValueError("one of the pieces has gone under the table")
    return pieces


def start(village, number):
    if type(number) is not int or not 0 <= number < len(PICTURES):
        raise ValueError("there isn’t one of those")
    village.tangram = dict(_book(village), now=dict(number=number, pieces=[list(piece) for piece in TRAY], helped=0, over=False))
    return ""


def put(village, number, pieces):
    """Where all of the pieces have got to. If that finishes it, it's finished."""
    book = _book(village)
    now = book["now"]
    if not now or type(number) is not int or number != now["number"]:
        raise ValueError("that one’s been put away")
    now = dict(now, pieces=_checked(pieces))
    if not now["over"]:
        covered = _covered(pieces)
        now["over"] = len(set(covered)) == len(covered) and set(covered) == picture(number)[0]
        if now["over"]:
            key, before = PICTURES[number][0], _alone(book)
            book["done"] = dict(book["done"], **{key: max(book["done"].get(key, 0), 1 if now["helped"] else 2)})
            if before < ENOUGH <= _alone(book):
                village.tell(f"Somebody has made {'ten' if ENOUGH == 10 else ENOUGH} different things out of one broken tile. The bathroom still has a gap in it.", "village", 3, [])
    book["now"] = now
    village.tangram = book
    return ""


def show(village, number):
    """Put one piece where it goes, in one way of doing it, and take whatever was there off again."""
    book = _book(village)
    now = book["now"]
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("there’s nothing to help with")
    _, across, down = picture(number)
    answer = [[way, x + across, y + down] for way, x, y in PICTURES[number][3]]
    helped = min(now["helped"] + 1, len(PIECES) - 1)
    pieces = []
    taken = set(_covered(answer[:helped] + [[0, 90, 90]] * (len(PIECES) - helped)))
    for n, kind in enumerate(PIECES):
        way, x, y = now["pieces"][n]
        clash = any((a + x, b + y, c) in taken for a, b, c in CELLS[kind][way])
        pieces.append(answer[n] if n < helped else list(TRAY[n]) if clash else now["pieces"][n])
    book["now"] = dict(now, helped=helped)
    village.tangram = book
    return put(village, number, pieces)


def _alone(book):
    return sum(n == 2 for n in book["done"].values())


def tally(village):
    book = _book(village)
    return len(book["done"]), _alone(book) >= ENOUGH


def page(village):
    book = _book(village)
    now = book["now"]
    if now:
        key, name, says, _ = PICTURES[now["number"]]
        now = dict(now, cells=sorted(picture(now["number"])[0]), name=name if now["over"] else "", says=says if now["over"] else "")
    return dict(pieces=PIECES, ways=WAYS, wide=WIDE, high=HIGH, tray=TRAY, now=now, enough=ENOUGH, alone=_alone(book),
                pictures=[dict(name=name if key in book["done"] else "", done=book["done"].get(key, 0), cells=sorted(picture(n)[0])) for n, (key, name, _, _) in enumerate(PICTURES)])
