"""
The mole.

From the end of January until the end of April there are molehills on the green, and one more every
morning. Nobody ever sees who is doing it. You can find out with a stick: push it into the grass, put
your ear to the other end, and you can hear how far away he is. But he can hear you, too, so after
every second stick he moves one square along, and leaves a molehill where he was.

There is a different mole every day. The way that he is going to go is settled before you start, so
nothing that you do puts him off. Everything here uses dice of its own.
"""
import random
from datetime import date

from . import tin

DAY = 1440
FIRST, LAST = (1, 20), (4, 30)
SIZE, STICKS = 7, 8
STAYS = 2                      # sticks, before he moves
GOOD = 3                       # sticks, for a star
MOST_HILLS, MOST_MET = 6, 12

NAMES = ["Digby", "Mr Shovel", "Velvet", "Clod", "Lady Pamela", "Tunnel", "Nigel", "Dusty", "The Colonel", "Burrows", "Little Dig", "Spade", "Mabel", "Loam", "Professor Mound", "Ronnie", "Deep Susan", "Moley", "Grubb", "Sir Humphrey"]
FOUND = ["Up comes a pink nose, and two very large hands. {name} shakes yours, and says that you’re very good.", "{name} comes up, looks straight past you, and says “Is it Tuesday?”", "It’s {name}, who had thought that you were a worm, and is trying not to show it.",
         "{name} comes up with a small hat of grass on, and asks you to mind the ceiling.", "There is {name}. You both say “Oh!” and then nobody knows what to do."]
GONE = ["That’s all the sticks. There is a new molehill, a long way off, and it looks pleased with itself.", "You have run out of sticks. Something under your feet is laughing, or possibly digging.", "He has got away. You have made eight holes in the green, and he has only made four."]
TAKEN = ["{name} has been carried to Far Field in a hat.", "{name} has gone to Far Field, where there is more room, and nobody plays bowls.", "{name} has been shown a map, and has agreed to go to Far Field."]
NEWS = ["{you} found the mole. It was called {name}, and it has been taken to Far Field in a hat. There will be another one tomorrow.", "The mole has been found, by {you}, with a stick. Everybody else had been using a spade, and shouting."]


def season(village):
    today = village.today()
    return FIRST <= (today.month, today.day) <= LAST


def is_open(village):
    """Not when the ground is like iron, because then he is a long way down, with a blanket."""
    return season(village) and not village.weather["frozen"] and not village.weather["snow"]


def _dice(village, *what):
    return random.Random(f"mole {village.seed} {' '.join(map(str, what))}")


def _path(village, day):
    """Everywhere that he will be today. He never goes back on himself, because it is one-way."""
    dice = _dice(village, "path", day)
    while True:
        path = [(dice.randrange(SIZE), dice.randrange(SIZE))]
        while len(path) < STICKS // STAYS:
            x, y = path[-1]
            ways = [(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + a < SIZE and 0 <= y + b < SIZE and (x + a, y + b) not in path]
            if not ways:
                break
            path.append(dice.choice(ways))
        if len(path) == STICKS // STAYS:
            return path


def _far(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _today(village):
    """Today's go, whether or not you have begun it."""
    book, day = village.mole, village.minute // DAY
    return dict(book["now"]) if book and book["now"]["day"] == day else dict(day=day, sticks=[], asked=False, found=False)


def _over(now):
    return now["found"] or len(now["sticks"]) >= STICKS


def _might_be(now):
    """Every square that he could be in by now, going by all that has been heard and seen."""
    squares = {(x, y) for x in range(SIZE) for y in range(SIZE)}
    for k, (x, y, far) in enumerate(now["sticks"]):
        squares = {s for s in squares if _far(s, (x, y)) == far}
        if k % STAYS == STAYS - 1:
            a, b = now["hills"][k // STAYS]
            squares = {(a + dx, b + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= a + dx < SIZE and 0 <= b + dy < SIZE and [a + dx, b + dy] not in now["hills"]}
    return sorted(squares)


def _seen(village, now):
    """The molehills that he has put up while you have been listening."""
    return [list(spot) for spot in _path(village, now["day"])[:(len(now["sticks"]) - now["found"]) // STAYS]]


def listen(village, x, y):
    if not is_open(village):
        raise ValueError("there is nobody down there today")
    if type(x) is not int or type(y) is not int or not (0 <= x < SIZE and 0 <= y < SIZE):
        raise ValueError("that isn’t on the green")
    now = _today(village)
    if _over(now):
        raise ValueError("he has gone. There will be another one in the morning")
    turn = len(now["sticks"])
    far = _far(_path(village, now["day"])[turn // STAYS], (x, y))
    now["sticks"] = now["sticks"] + [[x, y, far]]
    now["found"] = far == 0
    book = dict(village.mole or dict(caught=0, best=0, star=False, last=-99, met=[], told=-99))
    book["now"] = now
    said, dice = "", _dice(village, "said", now["day"])
    if now["found"]:
        name = dice.choice([n for n in NAMES if n not in book["met"][:MOST_MET]])
        tries = turn + 1
        book.update(caught=book["caught"] + 1, best=min(book["best"] or 99, tries), star=book["star"] or tries <= GOOD and not now["asked"], last=now["day"], met=([name] + book["met"])[:MOST_MET])
        now["name"] = name
        said = f"{dice.choice(FOUND)} {dice.choice(TAKEN)}".format(name=name)
        if now["day"] - book["told"] >= 7:
            book["told"] = now["day"]
            you = village.people[village.you["id"]] if village.you else None
            village.tell(dice.choice(NEWS).format(you=you.name if you else "a visitor", name=name), "nature", 4, [you] if you else [])
    elif _over(now):
        said = dice.choice(GONE)
    village.mole = book
    return dict(ok=True, said=said)


def ask(village):
    """Somebody who is good at sums will show you where he could be."""
    now = _today(village)
    if not is_open(village) or _over(now):
        raise ValueError("there is nobody to look for")
    if not now["sticks"]:
        raise ValueError("he could be anywhere. Try a stick first")
    now["asked"] = True
    village.mole = dict(village.mole, now=now)
    return dict(ok=True, said="")


def page(village):
    book, now = village.mole or dict(caught=0, best=0, star=False, met=[]), _today(village)
    now["hills"] = _seen(village, now)
    over = _over(now)
    return dict(open=is_open(village), season=season(village), size=SIZE, most=STICKS, sticks=now["sticks"], hills=now["hills"], found=now["found"], over=over, name=now.get("name", ""), asked=now["asked"],
                might=_might_be(now) if now["asked"] and not over else [], at=list(_path(village, now["day"])[(len(now["sticks"]) - 1) // STAYS]) if over else None,
                caught=book["caught"], best=book["best"], star=book["star"], good=GOOD, met=book["met"])


# -- on the map -------------------------------------------------------------------------------
def _spots(village):
    """Six places on the green for the molehills, which are the same all year."""
    rows, green, pond = village.map.rows(), village.map.places["green"], village.map.places["pond"]
    grass = [(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile == "g" and abs(x - green["x"]) + abs(y - green["y"]) < 13 
             and (abs(x - pond["x"]) > 5 or abs(y - pond["y"] + 2) > 3) and not (-1 <= x - green["x"] <= 4 and -2 <= y - green["y"] <= 2)]              # the pond, and the bench
    dice, found = _dice(village, "spots"), []
    dice.shuffle(grass)
    for spot in grass:
        if any(_far(spot, other) < 3 for other in tin.taken(village)):
            continue
        if len(found) < MOST_HILLS and all(_far(spot, other) > 2 for other in found):
            found.append(spot)
    return found


def on_the_map(village):
    """One more every morning, until somebody finds him. After that they are raked flat."""
    if not season(village) or village.weather["snow"]:
        return []
    today = village.today()
    since = (today - date(today.year, *FIRST)).days + 1
    if village.mole:
        since = min(since, village.minute // DAY - village.mole["last"])
    return [list(spot) for spot in _spots(village)[:max(0, min(MOST_HILLS, since))]]
