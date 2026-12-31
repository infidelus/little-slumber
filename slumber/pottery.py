"""
The potter's wheel, in the back room of the hall.

You're given a lump of clay, and it goes round. If you squeeze it, it gets taller, because
there's only so much of it. Then it can have a handle, or a spout, and a glaze, and it goes
in the kiln. What it's supposed to be is worked out from its shape, by whoever takes the
class, who has to say something about it. You can keep it on the shelf or give it away, and
you'll be told what they use it for.

A pot is twenty rings, from the bottom to the top, and each is how far it is from the middle
to the edge. How tall it is depends upon how much clay that leaves.
"""
import random

from . import resident

RINGS, CLAY = 20, 73984                              # and this much clay is a lump 68 across and 64 high
THIN, WIDE, STEP, TALLEST = 8, 62, 11, 172           # the least and most for any ring, how much two together can differ, and how high it will go
EXTRAS = {"none": "Nothing", "handle": "A handle", "ears": "Two handles", "spout": "A handle and a spout"}
GLAZES = {"white": ("white", "#f4efe2"), "blue": ("blue", "#3b6a9c"), "green": ("green", "#4f8a63"), "honey": ("honey", "#c98a35"), "red": ("red", "#a8402f"), "black": ("black", "#3b3734"), "sky": ("sky blue", "#a5cfdc"), "pink": ("pink", "#dc9aa0")}
WAYS = {"plain": "Plain", "dipped": "Dipped", "bands": "Bands", "spots": "Spots", "drips": "Drips", "leaves": "Leaves"}
KINDS = {
    "plate": ("a plate", ["“It’s a plate. It’s nearly flat, and that’s the hard part.”", "“You could put a biscuit on that. One would roll off.”"]),
    "bowl": ("a bowl", ["“That’s a bowl, that is. There’s an inside and everything.”", "“Everybody makes a bowl. Not everybody means to.”"]),
    "beaker": ("a beaker", ["“It’s a beaker. In two thousand years they’ll name a whole people after it.”", "“You could drink out of that. I’d let somebody else go first.”"]),
    "flowerpot": ("a flowerpot", ["“Is it a flowerpot?” It’s a flowerpot now.", "“It only wants a hole in the bottom. Give it time.”"]),
    "vase": ("a vase", ["“Oh, that’s a vase. That’s got a waist.”", "“It’s lovely. It leans, but so do flowers.”"]),
    "bottle": ("a bottle", ["“It’s a bottle. You won’t get the brush in to clean it.”", "“How did you get the neck like that? Don’t tell me. You don’t know.”"]),
    "mug": ("a mug", ["“It’s a mug, and the handle is on the outside. That’s two things right.”", "“You’ll get a good inch of tea in that.”"]),
    "jug": ("a jug", ["“That’s a jug. It’ll pour, and some of it will go in the glass.”", "“You’ve a gift for jugs. I don’t say that to everybody. I say it to most people.”"]),
    "teapot": ("a teapot", ["“It’s a teapot.” Everybody has come over to look.", "“The lid fits. I’ve been doing this for thirty years, and the lid has never fitted.”"]),
    "trophy": ("a trophy", ["“It’s a trophy. What’s it for?” “Pottery.”", "“Two handles. One each, if there’s an argument.”"]),
}
ALL = len(KINDS)
USES = {
    "plate": ["It’s on the wall. They thought that it was a picture.", "The cat eats off it, and nobody else is allowed to."], "bowl": ["It’s for keys. There are eleven keys in it, and nobody knows what nine of them are for.", "It’s under the leak in the back bedroom, and has never been so useful."],
    "beaker": ["It’s for toothbrushes, and there’s a waiting list.", "They keep pens in it. None of them work."], "flowerpot": ["There’s a geranium in it. The geranium looks surprised.", "It’s upside down in the garden, and a toad has moved in."],
    "vase": ["It’s in the window, where you can see it from the road. You were meant to.", "It’s holding the door open."], "bottle": ["There’s a candle in it, and they’ve started having people round.", "It’s full of something that they made from elderflowers. Don’t."],
    "mug": ["It has been used every day since. It’s “the good one”.", "It’s at the back of the cupboard, for when the plumber comes."], "jug": ["It’s for gravy, on Sundays, and is spoken of during the week.", "They’ve put wooden spoons in it, and it looks like a magazine."],
    "teapot": ["It does two cups, or one and a half and a tablecloth.", "It’s too good to use. It has a doily."], "trophy": ["They’ve had their name put on it.", "It’s for the best marrow. They grow the only marrow."],
}
# What people come round and ask for, and why.
WANTS = {
    "plate": ["the cat has got the other one, and won’t give it back", "it’s for one biscuit at a time, and that’s been agreed"], "bowl": ["the last one is on the head of a snowman, or it was", "there’s a tortoise coming to stay"],
    "beaker": ["it’s for teeth, and that’s all that anybody’s saying", "it’s for measuring, and it doesn’t matter what"], "flowerpot": ["something has come up in a wellington, and it can’t stay there", "there’s a cactus that’s outgrown the egg cup"],
    "vase": ["somebody might bring flowers, and it’s as well to be ready", "there’s a mark on the windowsill, and something’s got to stand on it"], "bottle": ["it’s for the elderflower, which has already got out of two others", "it’s for a ship, if one can be got in"],
    "mug": ["the good one has been dropped, and nobody’s owned up", "it’s got to hold more than the last one, but look as if it doesn’t"], "jug": ["it’s for custard, and there’s a lot of custard", "there are people coming, and you can’t put a carton on the table"],
    "teapot": ["the old one pours backwards", "there are five people coming, and four of them don’t like coffee"], "trophy": ["it’s for the runner-up, and they’re planning on being the runner-up", "nobody’s ever given them one, so they’ll see to it themselves"],
}
WAITS = 4                                            # how many days somebody will wait for it
SHELF = 12                                           # how many of them there's room for, and how many that you gave away are remembered


def height(rings):
    """There's only so much clay, so a narrow pot is a tall one."""
    return CLAY / sum(r * r for r in rings) * RINGS


def kind(rings, extra):
    tall, widest, top = height(rings), max(rings), rings[-1]
    waist = min(rings[RINGS // 2:])
    if extra == "spout":
        return "teapot"
    if extra == "ears":
        return "trophy"
    if extra == "handle":
        return "jug" if tall >= 100 or waist < widest * .7 else "mug"
    if tall < 34:
        return "plate"
    if waist < widest * .72:
        return "bottle" if tall >= 105 and waist <= 17 else "vase"
    if tall < widest * 1.7:
        return "bowl"
    return "flowerpot" if top >= rings[0] * 1.15 else "beaker"


def wanted(village):
    """Somebody who'd like a pot, and what sort. It's a different person every few days, and nobody asks again if they've got one of yours."""
    turn, had = village.minute // 1440 // WAITS, {one["id"] for one in _book(village)["given"]}
    book = _book(village)
    if book.get("filled") == turn:
        return None
    people = [p for p in village.living() if village.is_adult(p) and p.home and not p.guest and not p.you and not p.visiting]
    if not people:
        return None
    # Everybody has a number of their own, so that somebody else being born doesn't change whose turn it is.
    who = min(people, key=lambda p: (p.id in had, random.Random(f"wants {village.seed} {turn} {p.id}").random()))
    dice = random.Random(f"a pot {village.seed} {turn}")
    what, glaze = dice.choice(list(KINDS)), dice.choice(list(GLAZES))
    return dict(id=who.id, first=who.first, name=who.name, kind=what, one=glaze, pot=KINDS[what][0], glaze=GLAZES[glaze][0], why=dice.choice(WANTS[what]), left=WAITS - village.minute // 1440 % WAITS)


def _just_right(want, pot, who):
    return bool(want and want["id"] == who and pot["kind"] == want["kind"] and pot["one"] == want["one"])


def _tidy(pot):
    if type(pot) is not dict or type(pot.get("rings")) is not list or len(pot["rings"]) != RINGS or any(type(r) is not int or not THIN <= r <= WIDE for r in pot["rings"]):
        raise ValueError("that isn’t a pot")
    rings = pot["rings"]
    if any(abs(a - b) > STEP + 1 for a, b in zip(rings, rings[1:])) or height(rings) > TALLEST + 6:
        raise ValueError("it fell over on the way to the kiln")
    found = dict(rings=list(rings))
    for part, choices in (("extra", EXTRAS), ("one", GLAZES), ("two", GLAZES), ("way", WAYS)):
        if type(pot.get(part)) is not str or pot[part] not in choices:
            raise ValueError("there isn’t any of that in the back room")
        found[part] = pot[part]
    return found


def _book(village):
    return village.pots or dict(number=0, shelf=[], given=[], made=[])


def teacher(village):
    """Whoever takes the class. It's the same person for as long as they're here."""
    people = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting]
    return min(people, key=lambda p: random.Random(f"potter {village.seed} {p.id}").random())


def fire(village, pot):
    """Into the kiln. It comes out again, which isn't always so."""
    pot, book = _tidy(pot), _book(village)
    if len(book["shelf"]) >= SHELF:
        raise ValueError("the shelf is full, so you’ll have to give one of them away first")
    what, number = kind(pot["rings"], pot["extra"]), book["number"] + 1
    dice = random.Random(f"pot {village.seed} {number}")
    today = village.today()
    new = what not in book["made"]
    made = book["made"] + [what] if new else book["made"]
    shelf = [dict(pot, n=number, kind=what, when=f"{today.day} {today:%B %Y}")] + book["shelf"]
    village.pots = dict(book, number=number, shelf=shelf, made=made)
    said = f"{teacher(village).first} opens the kiln. {dice.choice(KINDS[what][1])}"
    if new and len(made) == ALL:
        said += " That’s one of everything. There’s nothing left that a pot can be."
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} has made one of everything that a pot can be, in the back room of the hall.", "village", 4, [me] if me else [])
    return said


def give(village, number, who):
    """To anybody you like. They have to say that they like it, and then they have to find a use for it."""
    book = _book(village)
    pot = next((p for p in book["shelf"] if type(number) is int and p["n"] == number), None)
    if not pot:
        raise ValueError("that isn’t on the shelf")
    person = village.people.get(who) if type(who) is str else None
    if not person or not person.alive or person.you or person not in village.living():
        raise ValueError("there’s nobody of that name to give it to")
    asked = _just_right(wanted(village), pot, who)
    use = random.Random(f"use {village.seed} {number} {who}").choice(USES[pot["kind"]])
    what = KINDS[pot["kind"]][0]
    book = dict(book, shelf=[p for p in book["shelf"] if p is not pot], given=([dict(pot, id=person.id, who=person.name, use=use)] + book["given"])[:SHELF])
    if asked:
        book = dict(book, filled=village.minute // 1440 // WAITS, orders=book.get("orders", 0) + 1)
    village.pots = book
    resident.noticed(village, person, 18 if asked else 8, f"{{me}} made them {what}" + (", when they’d asked for one" if asked else ""))
    if asked:
        return f"{person.first} turns it round, twice, and doesn’t say anything for a bit. Then {person.first} says that it’s exactly what they meant, and that nobody’s ever got it right before."
    return f"{person.first} says that it’s just what they wanted, and asks which way up it goes."


def on_show(village):
    """What's standing on whose windowsill, by house. There's room on one for three."""
    book, me = _book(village), resident.you(village) if village.you else None
    out = {}
    if me and me.alive and book["shelf"]:
        out[me.home] = book["shelf"][:3]
    for pot in book["given"]:
        person = village.people.get(pot["id"])
        if person and person.alive and person.home and len(out.get(person.home, [])) < 3:
            out[person.home] = out.get(person.home, []) + [pot]
    return {home: [{part: pot[part] for part in ("rings", "extra", "one", "two", "way")} for pot in pots] for home, pots in out.items()}


def tally(village):
    book = _book(village)
    return book["number"], len(book["made"]) == ALL


def _house(village, who):
    """Where to look for it, if they still live here."""
    p = village.people.get(who)
    return dict(id=p.home) if p and p.alive and p.home else None


def page(village):
    book = _book(village)
    want = wanted(village)
    return dict(want=want, orders=book.get("orders", 0), shelf=[dict(p, name=KINDS[p["kind"]][0], wanted=bool(want) and _just_right(want, p, want["id"])) for p in book["shelf"]], given=[dict(p, name=KINDS[p["kind"]][0], here=p["id"] in village.people, house=_house(village, p["id"])) for p in book["given"]], full=len(book["shelf"]) >= SHELF, teacher=teacher(village).first,
                kinds=[dict(key=key, name=name, made=key in book["made"]) for key, (name, _) in KINDS.items()], extras=EXTRAS, glazes={key: name for key, (name, _) in GLAZES.items()}, ways=WAYS,
                people=sorted(([p.id, p.name] for p in village.living() if not p.you), key=lambda who: who[1]))
