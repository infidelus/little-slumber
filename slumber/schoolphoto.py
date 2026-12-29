"""
The old school photograph.

There's a box of them in the cupboard at the school, and nobody ever wrote the names on the back. Most of the
children in them still live here, and all of them remember something. Between them they remember just enough:
there's never more than one way of putting the names to the faces.

The photographs are of real villagers. How old they are, the colour of their hair and what they were like at
the time are all worked out from what they're like now. They're drawn in web/schoolphoto.js.
"""
import random

from . import people, words

DAY = 1440
SIZES, KEPT, STAR = (6, 8, 8, 10), 6, 4
SMALL, BIG, LONG_AGO = 5, 11, 1900
# What each sort of person was like, even then: the trait, how the others describe them, and how they put it themselves.
THINGS = {
    "frog": ("daring", "the one with the frog", "I had a frog. It wasn’t mine.", "{A} had the frog."),
    "scowl": ("grumpy", "the one who’s scowling", "I’d been told to smile, and I hadn’t.", "{A} is the one who isn’t smiling."),
    "asleep": ("nightowl", "the one who’s asleep", "I was asleep.", "{A} slept through it."),
    "hiding": ("shy", "the one who’s hiding", "I had my hands over my face. I’d do it again.", "{A} hid."),
    "rosette": ("proud", "the one with the rosette", "I’d won something, and I had it on.", "{A} had won a rosette, and wore it for a year."),
    "bird": ("dreamy", "the one with a bird on", "There was a bird on my head. I didn’t notice until the photograph came.", "{A} had a bird on, and nobody liked to say."),
    "bow": ("tidy", "the one with the bow tie", "I had a bow tie on. Nobody had asked me to.", "{A} came in a bow tie."),
    "talking": ("chatty", "the one who’s talking", "I was in the middle of saying something.", "{A} was talking. You can see it."),
    "binoculars": ("nosy", "the one with the binoculars", "I’d brought my binoculars, in case.", "{A} had binoculars, even then."),
    "satchels": ("kind", "the one with two satchels", "I was carrying somebody’s satchel for them. They never came back for it.", "{A} carried everybody’s satchels."),
    "teeth": ("honest", "the one with no front teeth", "I had no teeth at the front, and I’ve never minded who knew.", "{A} had lost two teeth, and had them in a pocket."),
    "clock": ("early", "the one with the alarm clock", "I’d brought my own alarm clock.", "{A} brought an alarm clock to school, every day."),
    "saucepan": ("", "the one with the saucepan on", "I had a saucepan on. It was stuck.", "{A} had got stuck in a saucepan."),
    "balloon": ("", "the one with the balloon", "I had a balloon. I don’t know why, but I was very happy.", "{A} had a balloon."),
    "plaster": ("", "the one with a plaster on", "I had a plaster on my forehead. It was to do with a gate.", "{A} had walked into the gate again, and had a plaster on."),
    "bandage": ("", "the one with an arm in a sling", "I had my arm in a sling. There was nothing wrong with it.", "{A} had a sling on, but it was for a different arm on the Tuesday."),
    "tongue": ("", "the one with a tongue out", "I had my tongue out. I was told that they’d take another one.", "{A} had a tongue out, and they only had the one film."),
}
AWAY = ["went to Canada, and sends a card", "is in charge of a zoo", "moved to the next village, and was never heard of again", "is on the wireless, very early in the morning", "went to sea, and didn’t like it, and stayed", "is something important in Hull", "invented a sort of hinge",
        "went out for some milk once", "drives a train, which is all that was ever talked about", "lives on an island, with a goat", "is a judge", "is believed to be a spy, because of saying so"]
WALLS = ["That one’s gone up in the hall, by the clock.", "There’s been a queue to look at it.", "Three people have asked for a copy, and one has asked for the negative.", "Somebody’s already drawn a moustache on it."]


def _book(village):
    return dict(dict(now=None, done=[], many=0), **(village.schoolphoto or {}))


def _count(n):
    return words.NUMBERS[n] if n < len(words.NUMBERS) else str(n)


# -- where people are stood ---------------------------------------------------------------------
# The back row comes first, from left to right as you look at it, and then the front row. Everybody at the
# back is right behind somebody at the front.
def _holds(fact, at, n):
    """Whether something's true, if this is where everybody is. It's none if that depends on somebody who hasn't been put anywhere yet."""
    kind, half = fact[0], n // 2
    if any(who not in at for who in fact[1]):
        return None
    where, rest = [at[who] for who in fact[1]], fact[2]
    rows = [spot // half for spot in where]
    along = [spot % half for spot in where]
    if kind == "row":
        return rows[0] == rest
    if kind == "end":
        return along[0] in (0, half - 1)
    if kind == "next":
        return rows[0] == rows[1] and abs(along[0] - along[1]) == 1
    if kind == "apart":
        return not (rows[0] == rows[1] and abs(along[0] - along[1]) == 1)
    if kind == "behind":
        return where[1] - where[0] == half
    if kind == "between":
        return rows[0] == rows[1] == rows[2] and {along[1], along[2]} == {along[0] - 1, along[0] + 1}
    if kind == "left":
        return rows[0] == rows[1] and along[0] < along[1]
    if kind == "rows":
        return rows[0] != rows[1]
    if kind == "has":
        return where[0] == rest
    if kind == "by":
        return rest // half == rows[0] and abs(rest % half - along[0]) == 1
    if kind == "behindthat":
        return rest - where[0] == half
    return where[0] - rest == half                 # in front of that


def ways(facts, n, most=2):
    """How many ways there are of standing everybody so that all of it's true, without counting any further than you need to."""
    often = sorted(range(n), key=lambda who: (-sum(who in fact[1] for fact in facts), who))
    about = {who: [fact for fact in facts if who in fact[1]] for who in range(n)}

    def place(i, at, free):
        if i == n:
            return 1
        found = 0
        for spot in free:
            at[often[i]] = spot
            if all(_holds(fact, at, n) is not False for fact in about[often[i]]):
                found += place(i + 1, at, [q for q in free if q != spot])
            del at[often[i]]
            if found >= most:
                break
        return found
    return place(0, {}, list(range(n)))


def _everything(n):
    """Everything that anybody could say, about people who are stood in the order of their numbers."""
    at, half, found = {who: who for who in range(n)}, n // 2, []
    for a in range(n):
        found += [("row", (a,), a // half), ("end", (a,), None), ("has", (a,), a)]
        found += [(kind, (a,), spot) for kind in ("by", "behindthat", "beforethat") for spot in range(n) if spot != a]
        for b in range(n):
            if a != b:
                found += [("behind", (a, b), None), ("left", (a, b), None)]
            if a < b:
                found += [("next", (a, b), None), ("rows", (a, b), None)] + ([("apart", (a, b), None)] if a // half == b // half else [])
        found += [("between", (a, b, c), None) for b in range(n) for c in range(b + 1, n) if a not in (b, c)]
    return [fact for fact in found if _holds(fact, at, n)]


def _enough(dice, n, easy, talkers):
    """A few things to be said, which leave only one way of doing it."""
    pool = [fact for fact in _everything(n) if set(fact[1]) & talkers or dice.random() < .25]
    dice.shuffle(pool)
    heavy = {"has": 1 if easy else 5, "between": 2, "rows": 3, "apart": 3, "left": 4}
    pool.sort(key=lambda fact: dice.random() * 4 + heavy.get(fact[0], 0))
    facts = []
    for fact in pool:                              # say things until there's only one way
        facts.append(fact)
        if len(facts) >= n // 2 and ways(facts, n) == 1:
            break
    for fact in sorted(facts, key=lambda f: (f[0] != "has", dice.random())):       # and then take back whatever wasn't needed
        rest = [f for f in facts if f is not fact]
        if ways(rest, n) == 1:
            facts = rest
    return facts


# -- what they say about it ---------------------------------------------------------------------
def _tail(village, one, other, dice):
    """What's happened between two of them since."""
    if one.partner == other.id:
        return " Neither of us said anything about getting married."
    liking = one.relations.get(other.id, 0)
    if liking > 45:
        return " We’ve been friends ever since, apart from a week in the spring."
    if liking < -20:
        return " I’ve nothing to add to that."
    return ""


def _put(village, kids, fact, talks, dice):
    """One of the facts, the way that somebody would say it."""
    kind, who, rest = fact
    first = lambda i: kids[i]["first"]
    me = who[0] == talks
    if kind == "has":
        return THINGS[kids[rest]["thing"]][2 if me else 3].format(A=first(who[0]))
    A = "I" if me else first(who[0])
    if kind == "row":
        return dice.choice([f"{A} was in the {'front' if rest else 'back'} row.", f"They put {'me' if me else A} in the {'front' if rest else 'back'} row."])
    if kind == "end":
        return dice.choice([f"{A} was on the end of a row.", f"{A} was on the end, and could have got away."])
    if kind in ("by", "behindthat", "beforethat"):
        how = {"by": "next to", "behindthat": "right behind", "beforethat": "right in front of"}[kind]
        return f"{A} was {how} {THINGS[kids[rest]['thing']][1]}."
    if kind == "between":
        two = ["me" if i == talks else first(i) for i in who[1:]]
        two.sort(key=lambda name: name == "me")
        return f"{A} was in between {two[0]} and {two[1]}."
    if talks == who[1]:                            # it's about them, so they put themselves first
        other = first(who[0])
        return {"next": f"I was next to {other}.", "apart": f"I was in the same row as {other}, but they wouldn’t let us stand together.", "rows": f"{other} and I weren’t in the same row.", "behind": f"{other} was right behind me, breathing.",
                "left": f"{other} was in the same row as me, but further to the left."}[kind]
    B = first(who[1])
    return {"next": f"{A} was next to {B}.", "apart": f"I was in the same row as {B}, but they wouldn’t let us stand together." if me else f"{A} and {B} were in the same row, but they weren’t allowed to stand together.", "rows": f"{B} and I weren’t in the same row." if me else f"{A} and {B} weren’t in the same row.",
            "behind": dice.choice([f"{A} was right behind {B}.", f"{A} was right behind {B}, and could see nothing."]), "left": f"I was in the same row as {B}, but further to the left." if me else f"{A} was in the same row as {B}, but further to the left."}[kind]


def _said(village, kids, facts, dice):
    talkers = [i for i, k in enumerate(kids) if k["id"]]
    much, found, tails = dict.fromkeys(talkers, 0), [], set()
    for fact in facts:
        ours = [i for i in fact[1] if i in much] or talkers
        talks = min(ours, key=lambda i: (much[i], dice.random()))
        much[talks] += 1
        text = _put(village, kids, fact, talks, dice)
        others = [i for i in fact[1] if i != talks and kids[i]["id"]]
        if talks in fact[1] and len(others) == 1:
            tail = _tail(village, village.people[kids[talks]["id"]], village.people[kids[others[0]]["id"]], dice)
            if tail and tail not in tails:
                tails.add(tail)
                text += tail
        found.append(dict(id=kids[talks]["id"], name=kids[talks]["name"], text=text))
    dice.shuffle(found)
    found.sort(key=lambda one: one["name"])
    return found


# -- the box in the cupboard --------------------------------------------------------------------
def _grown(village):
    return [p for p in village.living() if not p.guest and not p.visiting and not p.you and village.is_adult(p)]


def _school_year(p, year):
    return SMALL <= year - int(p.born[:4]) <= BIG


def start(village):
    """Get another one out of the box."""
    book = _book(village)
    if book["now"] and not book["now"]["done"]:
        raise ValueError("you’re in the middle of one")
    n = SIZES[book["many"]] if book["many"] < len(SIZES) else SIZES[-1 - book["many"] % 2]
    dice, grown = random.Random(f"school photograph {village.seed} {book['many']}"), _grown(village)
    had = {one["year"] for one in book["done"]}
    many = {year: sum(_school_year(p, year) for p in grown) for year in range(LONG_AGO, village.today().year - 8)}
    best = max(many.values())
    if best < 2:
        raise ValueError("there’s nobody left who’d know")
    years = [year for year in many if many[year] >= min(best, max(3, n // 2))]
    year = dice.choice([y for y in years if y not in had] or years)
    chosen, firsts = [], set()
    pupils = [p for p in grown if _school_year(p, year)]
    dice.shuffle(pupils)
    for p in pupils:
        if len(chosen) < n - 1 and p.first not in firsts:
            firsts.add(p.first)
            chosen.append(dict(id=p.id, name=p.name, first=p.first, she=p.she, face=int(p.id[1:]), age=year - int(p.born[:4]), likes=p.traits))
    taken = {p.first for p in village.people.values()} | firsts
    fates = dice.sample(AWAY, n)
    while len(chosen) < n:
        she = dice.random() < .5
        first = dice.choice([name for name in (words.FEMALE if she else words.MALE) if name not in taken] or [f"Little {name}" for name in words.FEMALE if f"Little {name}" not in taken])
        taken.add(first)
        chosen.append(dict(id="", name=f"{first} {dice.choice(words.SURNAMES)}", first=first, she=she, face=dice.randint(1000, 9999), age=dice.randint(SMALL, BIG), likes=[], away=fates.pop()))
    # Big ones at the back, more or less, and then everybody moves.
    chosen.sort(key=lambda k: -k["age"] + dice.random() * 4)
    kids = dice.sample(chosen[:n // 2], n // 2) + dice.sample(chosen[n // 2:], n - n // 2)
    free = list(THINGS)
    for k in dice.sample(kids, n):
        like = [t for t in free if THINGS[t][0] in k["likes"]]
        k["thing"] = dice.choice(like or [t for t in free if not THINGS[t][0]] or free)
        free.remove(k["thing"])
    for k in kids:
        del k["likes"]
    talkers = {i for i, k in enumerate(kids) if k["id"]}
    facts = _enough(dice, n, book["many"] == 0, talkers)
    book["now"] = dict(year=year, kids=kids, said=_said(village, kids, facts, dice), names={}, done=False, helped=0)
    village.schoolphoto = book


def _people(photo):
    """The names, in order, so that they don't give anything away."""
    return sorted(range(len(photo["kids"])), key=lambda i: photo["kids"][i]["name"])


def _names(photo, names):
    n = len(photo["kids"])
    if type(names) is not dict or len(names) > n or any(type(k) is not str or k not in {str(i) for i in range(n)} or type(w) is not int or not 0 <= w < n for k, w in names.items()) or len(set(names.values())) != len(names):
        raise ValueError("nobody by that name was at school that day")
    return dict(names)


def _open(village):
    book = _book(village)
    if not book["now"] or book["now"]["done"]:
        raise ValueError("you’ll have to get one out of the box")
    return book, book["now"]


def keep(village, names):
    book, photo = _open(village)
    book["now"] = dict(photo, names=_names(photo, names))
    village.schoolphoto = book


def ask(village):
    """Take it round to the retired caretaker, who knows one of them for certain."""
    book, photo = _open(village)
    order, names = _people(photo), dict(photo["names"])
    wrong = [i for i in range(len(order)) if str(i) not in names or order[names[str(i)]] != i]
    if not wrong:
        raise ValueError("you’ve got all of them")
    spot = min(wrong, key=lambda i: (str(i) in names, i))
    names = {k: w for k, w in names.items() if w != order.index(spot)}
    names[str(spot)] = order.index(spot)
    book["now"] = dict(photo, names=names, helped=photo["helped"] + 1)
    village.schoolphoto = book
    return f"You took it round to somebody who used to ring the bell. {photo['kids'][spot]['first']} is {_where(spot, len(order))}. The rest of them are “the little ones”."


def _where(spot, n):
    half, along = n // 2, spot % (n // 2)
    place = "on the left" if along == 0 else "on the right" if along == half - 1 else "in the middle" if half % 2 and along == half // 2 else f"second from the {'left' if along < half / 2 else 'right'}"
    return f"in the {'back' if spot < half else 'front'} row, {place}"


def became(village, k):
    """What's happened to one of them since, as things are today."""
    if not k["id"]:
        return f"{k['first']} {k['away']}."
    p = village.people.get(k["id"])
    if p is None or not p.alive:
        return f"{k['first']} has moved {p.moved}." if p and p.moved.startswith("to ") else f"{k['first']} isn’t here any more. Everybody’s glad that you found this."
    title = people.JOBS[p.job][0] if p.job in people.JOBS else ""
    does = "does something in computers" if p.job == "computers" else f"is the {title}" if title else f"is very keen on {p.hobby}" if p.hobby else "is keeping busy"
    return f"{k['first']} is {p.age(village.today())} now, and {does}."


def _together(village, photo):
    """Something to say about two people who are stood next to each other."""
    kids, half, found = photo["kids"], len(photo["kids"]) // 2, []
    here = lambda k: village.people[k["id"]] if k["id"] in village.people and village.people[k["id"]].alive else None
    for i, k in enumerate(kids):
        for j in ([i + 1] if (i + 1) % half else []) + ([i + half] if i < half else []):
            a, b = here(k), here(kids[j])
            if not a or not b:
                continue
            how = "next to each other" if j == i + 1 else "one behind the other"
            if a.partner == b.id:
                found.append((0, f"{a.first} and {b.first} are {how}, and they’re married now. They both say that the other one looks exactly the same."))
            elif a.relations.get(b.id, 0) < -20:
                found.append((1, f"{a.first} and {b.first} are {how}. They aren’t speaking, so they’ve had to be shown it one at a time."))
            elif a.relations.get(b.id, 0) > 35:
                found.append((2, f"{a.first} and {b.first} are {how}, and they still are, most evenings."))
    return min(found)[1] if found else ""


def check(village, names):
    """Whether you've got them all."""
    book, photo = _open(village)
    names, order = _names(photo, names), _people(photo)
    book["now"] = photo = dict(photo, names=names)
    village.schoolphoto = book
    n = len(order)
    if len(names) < n:
        raise ValueError(f"there {'is' if n - len(names) == 1 else 'are'} still {_count(n - len(names))} with no name on")
    wrong = sum(order[names[str(i)]] != i for i in range(n))
    if wrong:
        raise ValueError(f"that isn’t right. {_count(wrong).capitalize()} of them {'has' if wrong == 1 else 'have'} got the wrong name")
    pair, half, kids = _together(village, photo), n // 2, photo["kids"]
    done = dict(year=photo["year"], kids=kids, helped=photo["helped"], pair=pair, wall=WALLS[book["many"] % len(WALLS)])
    book.update(now=dict(photo, done=True), many=book["many"] + 1, done=([done] + book["done"])[:KEPT])
    here = [village.people[k["id"]] for k in kids if k["id"] in village.people and village.people[k["id"]].alive]
    for p in here:
        p.mood += 5
    for i, k in enumerate(kids):
        if (i + 1) % half:
            a, b = (village.people.get(q["id"]) for q in (k, kids[i + 1]))
            if a in here and b in here:
                for one, other in ((a, b), (b, a)):
                    village.recall(one, other, 4, f"somebody found the old school photograph, with {other.first} in it")
    village.tell(f"A school photograph from {photo['year']} has gone up in the hall, with the names on at last. {here[0].first + ' would like it to be taken down.' if here else 'There’s been a crowd.'}", "village", 4, here[:4])
    return done["wall"]


def tally(village):
    book = _book(village)
    return book["many"], book["many"] >= STAR


def _look(village, k):
    """Somebody on the list of names, as they are today."""
    p = village.people.get(k["id"]) if k["id"] else None
    looks = dict(coat=p.coat, hat=p.hat, height=p.height, now=p.age(village.today())) if p and p.alive else {}
    return dict(name=k["name"], first=k["first"], age=k["age"], face=k["face"], id=k["id"], **looks)


def page(village):
    book = _book(village)
    now, photo = None, book["now"]
    if photo and not photo["done"]:
        kids, n = photo["kids"], len(photo["kids"])
        now = dict(year=photo["year"], kids=[dict(face=k["face"], she=k["she"], age=k["age"], thing=k["thing"], place=_where(i, n), what=THINGS[k["thing"]][1]) for i, k in enumerate(kids)],
                   people=[_look(village, kids[i]) for i in _people(photo)], said=photo["said"], names=photo["names"])
    done = [dict(year=d["year"], wall=d["wall"], pair=d["pair"], kids=[dict(face=k["face"], she=k["she"], age=k["age"], thing=k["thing"], first=k["first"], place=_where(i, len(d["kids"])), today=became(village, k), **{q: w for q, w in _look(village, k).items() if q in ("id", "name", "coat", "hat", "height", "now")}) for i, k in enumerate(d["kids"])]) for d in book["done"]]
    return dict(now=now, done=done, many=book["many"], star=book["many"] >= STAR, of=STAR)
