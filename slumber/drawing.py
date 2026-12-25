"""
The drawing class, in the village hall on Monday evenings, and the pictures that come out of it.

One person sits still, and five people draw them. Everybody draws the way that they are, so
although the teacher has lost the list, you can work out whose is whose. You may draw the
sitter as well, and have it pinned up in the hall.

The pictures themselves are drawn in web/drawing.js. This decides who goes, and keeps yours.
It uses dice of its own, so that nothing else depends on it.
"""
import random
from datetime import timedelta

from . import almanac, words

DAY = 1440
STARTS, ENDS = 19 * 60, 20 * 60 + 30
ARTISTS = 5
TRIES = 2
WIDTH, HEIGHT = 300, 360                    # of your paper
MOST_LINES, MOST_NUMBERS = 400, 12000       # crayons do not last for ever
THICKNESSES = 3
WALL = 6                                    # how many of yours the hall has room for
CRAYONS = ["#2c2430", "#b8412f", "#d9812b", "#e3b93c", "#4d7a45", "#3d6690", "#79446b", "#e3b18e", "#8a5a35", "#8b8b8b"]
COAT_CRAYON = {"red": 1, "mustard": 3, "green": 4, "blue": 5, "plum": 6, "grey": 9}

# What you would say about each picture, if you were being fair. The key is what the artist is like.
PICTURES = {
    "chatty": "There are words all over it.", "nosy": "Most of it is what was going on outside the window.", "kind": "Nobody has ever looked as nice as this.",
    "grumpy": "The crayon has gone through the paper in two places.", "shy": "It is very small, and down in one corner.", "proud": "The signature is bigger than the sitter.",
    "dreamy": "It has the Moon in it, and the chair has gone.", "tidy": "It has been done with a ruler.", "daring": "Both eyes are on the same side.",
    "honest": "Nothing has been left out, and it might have been.", "early": "It stops halfway across, where somebody dropped off.", "nightowl": "It is on black paper, and is the only one that is.",
}
# What the sitter thinks of yours.
SITTERS = {
    "chatty": "“Oh, that’s lovely, is that my ear? I’ve never seen my ear. I’ll tell everybody.”", "nosy": "“Who else have you drawn? What did they say? Did they pay you?”", "kind": "“I think it’s wonderful. I do, really. I’d like one for the hall.”",
    "grumpy": "“I don’t look like that. If I do, then you should have said.”", "shy": "There is a long pause. “Could you make it a bit smaller?”", "proud": "“You’ve caught something. I shall want it above the fireplace.”",
    "dreamy": "“Is that me? I thought that it was a hill.”", "tidy": "“It isn’t quite in the middle of the paper. I only mention it.”", "daring": "“Do another one, but with me on a horse.”",
    "honest": "“It isn’t very like me. I do like the colours.”", "early": "“Is it finished? Good. I should have been in bed an hour ago.”", "nightowl": "“You should see me at midnight. I’m much better at midnight.”",
}
REMARKS = {
    "brief": "“It’s very brave, to stop there,” says the teacher.", "corner": "“You’ve left yourself a lot of paper,” says the teacher, kindly.", "coat": "“The coat is {coat},” says the teacher, “but I like what you were thinking.”",
    "every": "“You’ve used every crayon in the box,” says the teacher. “Somebody had to.”", "full": "“There is no paper left,” says the teacher. “I mean that as a compliment.”", "good": "“I’d know that coat anywhere,” says the teacher. “That’s {first}, that is.”",
}
AFTERWARDS = ["Five people drew {s} at the drawing class. {s_first} has asked which of them it was that did the nose.", "{s} sat still for an hour and a half at the drawing class, and has pins and needles, and five portraits.",
              "The drawing class drew {s}. The teacher has lost the list of who did which, and nobody is owning up.", "{s} was drawn five times at the drawing class. {s_first} says that they can’t all be right.",
              "The drawing class drew {s}. {one} {s_first} has asked whether anybody would like it.", "{s} sat for the drawing class, and is looking at one of the five. {one}", "Five portraits of {s} have gone up in the hall. People are being polite about four of them. {one}",
              "{s} was asked to look natural for an hour and a half at the drawing class, and it shows in all five pictures.", "The drawing class drew {s}, and one of them has caught the ears. {one}", "{s} sat for the drawing class. “Who did this one?” said {s_first}. {one}"]


def next_day(day):
    while not almanac.is_drawing_day(day):
        day += timedelta(days=1)
    return day


def _able(p):
    return not (p.guest or p.visiting or p.you)


def _artists(people, dice):
    """Five people, and a way of drawing for each of them which none of the other four could have done."""
    for _ in range(200):
        five = dice.sample(people, ARTISTS)
        ways = [[t for t in p.traits if t in PICTURES and sum(t in q.traits for q in five) == 1] for p in five]
        if all(ways):
            return [(p, dice.choice(w)) for p, w in zip(five, ways)]
    return None


def begin(village):
    """It is Monday. The chairs are put out, and last week's pictures are given back."""
    today = village.today()
    dice = random.Random(f"drawing {village.seed} {today.isoformat()}")
    people = sorted((p for p in village.living() if _able(p) and p.age(today) >= 8), key=lambda p: p.id)
    if len(people) < ARTISTS + 1:
        return []
    last = (village.drawing or {}).get("sitter", {}).get("id")
    sitter = dice.choice([p for p in people if p.id != last])
    artists = _artists([p for p in people if p is not sitter and village.is_adult(p)] if sum(village.is_adult(p) for p in people) > ARTISTS + 1 else [p for p in people if p is not sitter], dice)
    if not artists:
        return []
    pictures = [dict(who=p.id, name=p.name, way=way, seed=dice.randrange(1000)) for p, way in artists]
    dice.shuffle(pictures)
    village.drawing = dict(day=village.minute // DAY, sitter=dict(id=sitter.id, name=sitter.name, first=sitter.first, coat=sitter.coat, hat=sitter.hat, height=sitter.height, age=sitter.age(today), way=next(t for t in sitter.traits if t in SITTERS)),
                           pictures=pictures, tries=[], yours=None)
    return going(village)


def going(village):
    book = village.drawing
    if not book or book["day"] != village.minute // DAY:
        return []
    return [i for i in [book["sitter"]["id"]] + [p["who"] for p in book["pictures"]] if i in village.people and village.people[i].alive]


def _since(village):
    """How many minutes it is since the class began."""
    return village.minute - village.drawing["day"] * DAY - STARTS if village.drawing else -1


def started(village):
    return _since(village) >= 0


def pinned_up(village):
    return _since(village) >= ENDS - STARTS


def solved(village):
    book = village.drawing
    return len(book["tries"]) >= TRIES or bool(book["tries"]) and _right(book) == ARTISTS


def _right(book):
    return sum(a == p["who"] for a, p in zip(book["tries"][-1], book["pictures"])) if book["tries"] else 0


def waiting(village):
    """Whether there are pictures on the wall that nobody has put a name to."""
    return pinned_up(village) and not solved(village)


def result(village):
    """Half past eight. The sitter comes round to have a look, which is always a mistake."""
    book, people = village.drawing, village.people
    if not book or book["day"] != village.minute // DAY:
        return None
    sitter = people.get(book["sitter"]["id"])
    for picture in book["pictures"]:
        artist = people.get(picture["who"])
        if sitter and artist and sitter.alive and artist.alive:
            if picture["way"] == "kind":
                village.recall(sitter, artist, 8, f"{artist.first} drew a very flattering picture of {sitter.first}")
            elif picture["way"] in ("honest", "grumpy"):
                village.recall(sitter, artist, -5, f"{artist.first} drew {sitter.first}, and left nothing out")
    text = random.Random(f"drawing {village.seed} {book['day']} after").choice(AFTERWARDS)
    one = PICTURES[random.Random(f"drawing {village.seed} {book['day']} one").choice(book["pictures"])["way"]]
    return text.format(one=one, s=book["sitter"]["name"], s_first=book["sitter"]["first"]), [sitter] if sitter else []


def name_them(village, names):
    """Who you think drew which, in the order that they are on the wall."""
    if not village.drawing or not pinned_up(village):
        raise ValueError("there is nothing on the wall yet")
    if solved(village):
        raise ValueError("the teacher has written the names on by now")
    book = village.drawing
    if type(names) is not list or any(type(n) is not str for n in names) or sorted(names) != sorted(p["who"] for p in book["pictures"]):
        raise ValueError("each of them drew one picture. Somebody is down twice, or not at all")
    before = book["tries"][-1] if book["tries"] else None
    if before and any(b == p["who"] != n for b, p, n in zip(before, book["pictures"], names)):
        raise ValueError("the teacher has already agreed to some of those")
    book["tries"].append(names)
    if _right(book) == ARTISTS:
        village.tell("Somebody has worked out who drew what at the drawing class" + (", first time, and has had first choice of the biscuits." if len(book["tries"]) == 1 else ". The teacher has found the list since, and it was in the teapot."), "village", 4)
    return {}


def _checked(lines):
    if type(lines) is not list or not 1 <= len(lines) <= MOST_LINES:
        raise ValueError("there is nothing on the paper" if lines == [] else "the crayons have run out. Rub a bit of it out")
    numbers = 0
    for line in lines:
        if type(line) is not list or len(line) != 3:
            raise ValueError("somebody has spilt tea on it")
        crayon, thick, points = line
        if type(crayon) is not int or not 0 <= crayon < len(CRAYONS) or type(thick) is not int or not 0 <= thick < THICKNESSES or type(points) is not list or len(points) < 2 or len(points) % 2:
            raise ValueError("somebody has spilt tea on it")
        numbers += len(points)
        if numbers > MOST_NUMBERS:
            raise ValueError("the crayons have run out. Rub a bit of it out")
        if any(type(n) is not int or not 0 <= n <= (HEIGHT if i % 2 else WIDTH) for i, n in enumerate(points)):
            raise ValueError("some of that is on the table")
    return lines


def _look_at(lines, coat):
    """What the teacher notices, which is always something that is true."""
    long, used = 0, {}
    for crayon, _, points in lines:
        far = sum(((points[i] - points[i - 2]) ** 2 + (points[i + 1] - points[i - 1]) ** 2) ** .5 for i in range(2, len(points), 2))
        long += far
        used[crayon] = used.get(crayon, 0) + far
    across, down = [n for line in lines for n in line[2][::2]], [n for line in lines for n in line[2][1::2]]
    if long < 300:
        return "brief"
    if (max(across) - min(across)) * (max(down) - min(down)) < WIDTH * HEIGHT / 8:
        return "corner"
    if len(used) == len(CRAYONS):
        return "every"
    if used.get(COAT_CRAYON.get(coat, 0), 0) < 40:
        return "coat"
    return "full" if long > 14000 else "good"


def pin_up(village, lines):
    """Yours goes on the wall with the rest of them."""
    if not village.drawing or not started(village):
        raise ValueError("nobody is sitting for it yet")
    lines, book = _checked(lines), village.drawing
    sitter, first = book["sitter"], book["yours"] is None
    remark = REMARKS[_look_at(lines, sitter["coat"])].format(coat=sitter["coat"], first=sitter["first"])
    book["yours"] = dict(lines=lines, remark=remark, says=SITTERS[sitter["way"]])
    village.gallery = [g for g in village.gallery if g["day"] != book["day"]][-(WALL - 1):] + [dict(day=book["day"], of=sitter["name"], lines=lines)]
    if first:
        who = village.people.get(sitter["id"])
        village.tell(f"There is a new picture of {sitter['name']} on the wall of the village hall. People have been in to look at it.", "village", 3, [who] if who else [])
    return {}


def take_down(village, day):
    kept = [g for g in village.gallery if g["day"] != day]
    if type(day) is not int or len(kept) == len(village.gallery):
        raise ValueError("there is only a drawing pin there")
    village.gallery = kept
    if village.drawing and village.drawing["day"] == day:
        village.drawing["yours"] = None
    return {}


def in_the_hall(village):
    """For the view through the window."""
    book = village.drawing
    return dict(sitter=book["sitter"]["id"] if book else "", hung=sum(len(g["lines"]) + g["day"] for g in village.gallery))


def page(village):
    book, today = village.drawing, village.today()
    late = village.minute % DAY >= ENDS
    coming = next_day(today + timedelta(days=1 if late else 0))
    found = dict(width=WIDTH, height=HEIGHT, crayons=CRAYONS, most=[MOST_LINES, MOST_NUMBERS], next=f"{coming:%A} {coming.day} {coming:%B}", tonight=coming == today, stage="none", coats=COAT_CRAYON,
                 gallery=[dict(day=g["day"], of=g["of"], lines=g["lines"], on=f"{(d := village.date_of(g['day'] * DAY)).day} {d:%B} {d.year}") for g in reversed(village.gallery)])
    if not book or not started(village):
        return found
    up, done, tried = pinned_up(village), solved(village), book["tries"][-1] if book["tries"] else [None] * ARTISTS
    found.update(stage="drawing" if not up else "done" if done else "wall", id=book["day"], sitter={k: v for k, v in book["sitter"].items() if k != "way"}, yours=book["yours"], tries=len(book["tries"]), right=_right(book), of=TRIES,
                 artists=sorted((dict(id=p["who"], name=p["name"], traits=[words.TRAITS[t] for t in village.people[p["who"]].traits] if p["who"] in village.people else []) for p in book["pictures"]), key=lambda a: a["name"]) if up else [],
                 pictures=[dict(way=p["way"], seed=p["seed"], about=PICTURES[p["way"]], guess=t, right=t == p["who"], who=dict(id=p["who"], name=p["name"]) if done or t == p["who"] else None) for p, t in zip(book["pictures"], tried)] if up else [])
    return found
