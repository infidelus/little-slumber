"""
The knitting, and what is under the tea.

Somebody has put a mug down on the pattern book, so the pictures are gone, but the numbers
along the edges can still be read: how many stitches of the picture there are together in
each row and column, in order. That is enough. Every pattern in here can be worked out without
guessing, and there is a test to make sure of it.

When it is finished it is given to somebody, who wears it for a week. They have no choice.
"""
import random

DAY = 1440
WORN = 7            # days that somebody can be expected to go about in it
KEPT = 40           # how many the page remembers
# The first is a small one, to learn on. A new pattern can go anywhere after it, but its key must stay the same for ever.
PATTERNS = {
    "heart": ("a heart", ".#.#.|#####|#####|.###.|..#.."),
    "duck": ("a duck", "...###....|..#####...|..##.###..|..######..|...####...|#...###...|##.######.|##########|.########.|..######.."),
    "teapot": ("a teapot", "....##....|...####...|..######..|#.######..|##.#######|.#######.#|..######.#|..#######.|..######..|...####..."),
    "cat": ("a cat", ".#......#.|.##....##.|.########.|.#.####.#.|.########.|.###..###.|..######..|...####...|..######..|.########."),
    "church": ("a church", "...#......|..###.....|..###.....|.#####....|.#.#.#####|.#########|.#.#######|.###.#.#.#|.#########|.##..#####"),
    "sheep": ("a sheep", "..#####...|.#######..|#########.|##########|########.#|##########|.#######..|.##..##...|.#....#...|.#....#..."),
    "mug": ("a mug", "..#..#....|...#..#...|..#..#....|..........|#######...|##########|#######..#|#######..#|##########|.#####...."),
    "tree": ("a tree", "....##....|...####...|..######..|...####...|..######..|.########.|..######..|.########.|##########|....##...."),
    "fish": ("a fish", "..........|...####...|..######.#|.#########|##.######.|#########.|.#########|..######.#|...####...|.........."),
    "snail": ("a snail", ".........#|..####..#.|.##..##.##|.#.##.#.##|.#.#..#.##|.#.####.##|.##....###|..#######.|##########|.########."),
    "boot": ("a wellington", "..#####...|..#####...|..#...#...|..#####...|..#####...|..#####...|..######..|..########|..########|..###..###"),
    "mushroom": ("a toadstool", "...####...|..##.###..|.#######..|.##.###.#.|##########|##########|...###....|...###....|...####...|..#####..."),
    "house": ("a cottage", "......##..|...##.##..|..######..|.########.|##########|.#..##..#.|.#..##..#.|.########.|.###..###.|.###..###."),
    "rabbit": ("a rabbit", "..##.##...|..##.##...|..##.##...|..#####...|.##.#.##..|.#######..|.###.###..|..#####...|.#######..|#########."),
    "snowman": ("a snowman", "...####...|...####...|..######..|...#..#...|...####...|..######..|.###.####.|.########.|.###.####.|..######.."),
    "bell": ("a bell", "....##....|...####...|..######..|..##.###..|..#.####..|..#.####..|.########.|##########|....##....|....##...."),
    "boat": ("a boat", "....#.....|....##....|....###...|....####..|....#####.|....#.....|##########|.########.|..######..|.........."),
    "umbrella": ("an umbrella", "....#.....|..######..|.########.|##########|#.#.##.#.#|....#.....|....#.....|....#.....|....#..#..|....####.."),
    "apple": ("an apple", ".....#....|....#.##..|....###...|.###.####.|##########|#.########|#.########|##########|.########.|..##..##.."),
    "whale": ("a whale", "..#.#.....|...#......|...#.....#|..#....#.#|.#####.###|#######.#.|#.#######.|#########.|.#######..|..####...."),
    "owl": ("an owl", ".#......#.|.########.|##..##..##|#.#.##.#.#|##..##..##|####..####|.###..###.|.########.|..######..|..##..##.."),
    "pear": ("a pear", ".....#....|....#.....|....##....|...####...|...#.##...|..##.###..|.##.#####.|.##.#####.|.########.|...####..."),
}
WOOLS = [("#2f4d7a", "#f3e3b8"), ("#7d2f2f", "#f1d9a0"), ("#2f5d46", "#f0b7a8"), ("#c99a2e", "#4a2b52"), ("#6d4a7d", "#d9e6b0"), ("#d9cfb4", "#a33b2c"), ("#4b4a46", "#7fc0c4"), ("#b8593a", "#f4ead2")]      # the background, and then the picture
GIVEN = ["{who} put it on straight away, and cannot get it off again.", "“It’s lovely,” says {who}. “Is it meant to have two of those?”", "{who} says that nobody has ever knitted {them} {what} before, and nor has anybody been asked to.",
         "It fits {who} perfectly, if {they} {stand} with one shoulder up.", "“I shall save it for best,” says {who}, who is not going to be allowed to.", "{who} was speechless, and is still wearing it."]
HOT = ["{who} put it on. It is {month}. {They} {go} a deeper pink than the wool.", "“Just the thing for {month},” says {who}, quite bravely."]
CHILD = ["{who} asked whether it does anything.", "{who} has put it on back to front, and says that {what} is following {them}."]
SEEN = ["{who} is going about in a jumper with {what} on it. Everybody has been told not to say anything.", "There is a new jumper in the village, with {what} on it, and {who} inside it.", "{who} has been given a jumper with {what} on it, and has already been asked to turn round."]


def rows_of(key):
    return PATTERNS[key][1].split("|")


def clues(line):
    """How many stitches of the picture there are together, in order. A row with none has a nought."""
    return [len(run) for run in line.replace(".", " ").split()] or [0]


def edges(key):
    rows = rows_of(key)
    return [clues(r) for r in rows], [clues("".join(c)) for c in zip(*rows)]


def _ways(numbers, long):
    """Every way of fitting these numbers into a line."""
    if numbers == [0]:
        return ["." * long]
    first, rest = numbers[0], numbers[1:]
    room = long - sum(numbers) - len(rest)
    if not rest:
        return ["." * n + "#" * first + "." * (long - n - first) for n in range(room + 1)]
    return ["." * n + "#" * first + "." + end for n in range(room + 1) for end in _ways(rest, long - n - first - 1)]


def certain(numbers, known):
    """What can be said for sure about one line, given what is known of it. The unknown ones are question marks."""
    fits = [w for w in _ways(numbers, len(known)) if all(k in ("?", c) for k, c in zip(known, w))]
    return "".join(cells[0] if len(set(cells)) == 1 else "?" for cells in zip(*fits)) if fits else known


def _now(village):
    """What is on the needles. Looking at it changes nothing: it is only written down when you do some."""
    if village.needles:
        return village.needles
    return dict(number=0, key="heart", grid="0" * 25, done=False, made=[], asked=0, told=-99)


def _next(village, number):
    """The heart comes first, and then all of the others, in an order that belongs to this village."""
    others = [k for k in PATTERNS if k != "heart"]
    random.Random(f"wool {village.seed} {(number - 1) // len(others)}").shuffle(others)
    return others[(number - 1) % len(others)]


def _wools(village, number):
    return WOOLS[(village.seed + number) % len(WOOLS)]


def _across(now):
    return len(rows_of(now["key"])[0])


def knit(village, number, grid):
    """Put down everything that has been done so far: 0 is not knitted yet, 1 is the picture, and 2 is the background."""
    now = _now(village)
    if type(grid) is not str or len(grid) != len(now["grid"]) or set(grid) - set("012"):
        raise ValueError("that isn’t knitting")
    if type(number) is not int or number != now["number"] or now["done"]:
        raise ValueError("that one is finished")
    village.needles = now = dict(now, grid=grid)
    if grid.replace("2", ".").replace("0", ".").replace("1", "#") != "".join(rows_of(now["key"])):
        return ""
    now["done"] = True
    return f"It’s {PATTERNS[now['key']][0]}!"


def _knitter(village):
    """Somebody who knows about it, or failing that, the oldest person there is."""
    folk = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.you and not p.guest]
    return next((p for p in folk if p.hobby == "knitting"), None) or min(folk, key=lambda p: p.born)


def ask(village):
    """Somebody who can knit has a look over your shoulder."""
    now = _now(village)
    if now["done"]:
        raise ValueError("there is nothing wrong with it. It’s finished")
    village.needles = now = dict(now, asked=now["asked"] + 1)
    who, wide, right = _knitter(village).first, _across(now), "".join(rows_of(now["key"]))
    wrong = [i for i, c in enumerate(now["grid"]) if c != "0" and (c == "1") != (right[i] == "#")]
    if wrong:
        return f"“You’ve gone wrong in row {wrong[0] // wide + 1},” says {who}. “Everybody does. Column {wrong[0] % wide + 1}.”"
    known = now["grid"].replace("0", "?").replace("1", "#").replace("2", ".")
    rows, columns = edges(now["key"])
    lines = [(f"row {n + 1}", c, known[n * wide:(n + 1) * wide]) for n, c in enumerate(rows)] + [(f"column {n + 1}", c, known[n::wide]) for n, c in enumerate(columns)]
    # Wherever the most can be worked out next.
    gain, name = max(((sum(a != b for a, b in zip(certain(c, line), line)), name) for name, c, line in lines), key=lambda g: g[0])
    return f"“I’d look at {name},” says {who}. “{'There’s one stitch there' if gain == 1 else f'There are {gain} stitches there'} that can’t go any other way.”"


def give(village, who):
    """Somebody gets it, whether or not they like it."""
    now, person = _now(village), village.people.get(who) if type(who) is str else None
    if not now["done"]:
        raise ValueError("it hasn’t got any sleeves yet")
    if not person or not person.alive or person.guest or person.you:
        raise ValueError("they aren’t here to try it on")
    what, day, number = PATTERNS[now["key"]][0], village.minute // DAY, now["number"]
    dice, today = random.Random(f"jumper {village.seed} {number}"), village.today()
    lines = CHILD if person.age(today) < 10 else HOT if today.month in (6, 7, 8) else GIVEN
    they = person.they
    said = dice.choice(lines).format(who=person.first, what=what, them=person.them, they=they, They=they.capitalize(), month=f"{today:%B}",
                                     stand="stand" if person.plural else "stands", go="go" if person.plural else "goes")
    made = (now["made"] + [dict(key=now["key"], number=number, who=person.id, name=person.name, day=day)])[-KEPT:]
    key = _next(village, number + 1)
    village.needles = fresh = dict(number=number + 1, key=key, grid="0" * len("".join(rows_of(key))), done=False, made=made, asked=0, told=now["told"])
    person.mood += 8
    if day - fresh["told"] >= 5:
        fresh["told"] = day
        village.tell(dice.choice(SEEN).format(who=person.name, what=what), "village", 4, [person])
    from . import resident
    resident.noticed(village, person, 14, "{me} knitted " + f"{person.first} a jumper with {what} on it")
    return said


def worn(village):
    """For the map: who is going about in one, and what colours it is."""
    day, found = village.minute // DAY, {}
    for one in (village.needles or {}).get("made", []):
        if 0 <= day - one["day"] < WORN and one["who"] in village.people and village.people[one["who"]].alive:
            found[one["who"]] = list(_wools(village, one["number"]))
    return found


def page(village):
    now = _now(village)
    rows, columns = edges(now["key"])
    who, today = _knitter(village), village.today()
    return dict(number=now["number"], grid=now["grid"], done=now["done"], rows=rows, columns=columns, wools=_wools(village, now["number"]), what=PATTERNS[now["key"]][0] if now["done"] else "",
                helper=dict(id=who.id, name=who.name, first=who.first),
                people=[dict(id=p.id, name=p.name) for p in sorted(village.living(), key=lambda p: p.name) if not p.guest and not p.you and p.age(today) >= 2] if now["done"] else [],
                made=[dict(what=PATTERNS[m["key"]][0], rows=rows_of(m["key"]), wools=_wools(village, m["number"]), who=dict(id=m["who"], name=m["name"])) for m in now["made"][::-1]], of=len(PATTERNS))
