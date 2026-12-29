"""
Sunday dinner, which has to be on the table at one o'clock, all of it, and hot.

There are eight dinners. For each dish you choose when it goes on, in tens of minutes from
eleven o'clock. There are only so many shelves and rings, you've only one pair of hands, and
some of the dishes are particular. Everything that's wrong can be seen beforehand, so it's a
puzzle and not a race. The drawing is all in web/roast.js.
"""
import random

from . import resident

TENS = 12                                           # from eleven o'clock until one, in tens of minutes
OVEN, RING = "oven", "ring"


def _dish(name, stages, rest=0, keep=0, note="", rule=""):
    """What it's called, where it cooks and for how long, the least and most that it can stand, and anything odd about it."""
    return dict(name=name, stages=stages, rest=rest, keep=keep, note=note, rule=rule)


DISHES = {
    "beef": _dish("the beef", [(OVEN, 6)], 2, 4), "chicken": _dish("the chicken", [(OVEN, 5)], 1, 3), "lamb": _dish("the lamb", [(OVEN, 4)], 1, 2), "nut": _dish("the nut roast", [(OVEN, 3)], 0, 2),
    "roasties": _dish("the roast potatoes", [(RING, 1), (OVEN, 4)], note="They’re boiled first, and then they go straight in the oven."),
    "yorkies": _dish("the Yorkshire puddings", [(OVEN, 2)], rule="shut", note="Nobody may open the oven while they’re in it. Nothing else can go in, or come out."),
    "parsnips": _dish("the parsnips", [(OVEN, 3)], 0, 1), "stuffing": _dish("the stuffing", [(OVEN, 2)], 0, 2),
    "carrots": _dish("the carrots", [(RING, 2)], 0, 1), "peas": _dish("the peas", [(RING, 1)]), "cabbage": _dish("the cabbage", [(RING, 3)], 0, 3, "Some people would have put it on yesterday."),
    "sprouts": _dish("the sprouts", [(RING, 1)], 0, 1), "swede": _dish("the swede", [(RING, 2)], 0, 2),
    "gravy": _dish("the gravy", [(RING, 1)], 0, 1, "It’s made in the tin, so you can’t start until the roast is out of it.", "after"),
    "crumble": _dish("the crumble", [(OVEN, 3)], 0, 5, "It can wait. It’s the only one of them that likes it."), "custard": _dish("the custard", [(RING, 1)], 0, 1, "It gets a skin, and there are two sorts of people."),
    "pudding": _dish("the steamed pudding", [(RING, 6)], 0, 2), "breadsauce": _dish("the bread sauce", [(RING, 2)], 0, 3),
    "rice": _dish("the rice pudding", [(OVEN, 5)], 0, 4, "It wants a slow oven, so nothing else can be in there with it.", "slow"),
}
ROASTS = ("beef", "chicken", "lamb", "nut")


def _dinner(name, about, dishes, shelves=2, rings=2, hands=1):
    return dict(name=name, about=about, dishes=dishes.split(), shelves=shelves, rings=rings, hands=hands)


DINNERS = [
    _dinner("Just a chicken", "Nothing complicated. That’s what everybody says at eleven o’clock.", "chicken stuffing carrots peas gravy"),
    _dinner("The beef", "There are Yorkshire puddings, so everybody has been told to stay out of the kitchen.", "beef yorkies roasties carrots gravy"),
    _dinner("Lamb, and a crumble", "Somebody has brought rhubarb. They didn’t say that they were going to.", "lamb roasties cabbage peas gravy crumble"),
    _dinner("The missing shelf", "One of the oven shelves has gone. It’s in the garden, and there are seedlings on it.", "lamb cabbage swede gravy pudding custard", shelves=1),
    _dinner("Somebody’s a vegetarian", "They said not to go to any trouble. So there’s a nut roast, and a rice pudding.", "nut cabbage swede sprouts breadsauce gravy rice"),
    _dinner("Only one ring", "Two of the rings have stopped working. The other one makes a noise.", "chicken stuffing parsnips cabbage swede gravy crumble", rings=1),
    _dinner("With some help", "Somebody has come early, and would like to help. So that’s two pairs of hands.", "beef stuffing yorkies roasties cabbage gravy pudding custard", hands=2),
    _dinner("Everything", "They’re all coming. You’ve got somebody to help, and they’ve got opinions.", "beef stuffing yorkies roasties carrots cabbage swede sprouts gravy", hands=2),
]
PRAISE = ["“I couldn’t eat another thing. Is there any more?”", "“It’s all hot. How is it all hot?”", "“You’ve gone to a lot of trouble.” “It was no trouble.” It was.", "“I’ll wash up.” Nobody has moved.", "“That’s the best dinner I’ve had since the last one.”", "“Nobody talk to me. I’m concentrating.”", "“You must give me the recipe.” For which? “All of it.”"]
# What somebody says at the table, for each sort of thing that can go wrong.
GRUMBLES = {
    "late": ["“We could start without {it}.” They do.", "“Is that {it} still coming?” It’s twenty past one."], "early": ["{It} came to the table straight from the oven, and has gone for the tablecloth."],
    "cold": ["“I like {it} cold.” Nobody likes {it} cold.", "“It’s a sort of salad, is it?” It’s {it}."], "shelves": ["You tried to get it all in the oven, and now the door won’t shut. It won’t open, either."],
    "rings": ["There was a pan on top of another pan. It worked for nearly a minute."], "hands": ["You had a pan in each hand, and one on your head. It was very nearly all right."],
    "shut": ["Somebody opened the oven, and the Yorkshire puddings have gone flat. They’re being used as coasters."], "slow": ["The rice pudding was in a hot oven, and it’s now possible to stand on it."],
    "after": ["You made the gravy before there was anything to make it from. It’s hot water. It’s very good hot water."],
}
SPANS = {1: "ten minutes", 2: "twenty minutes", 3: "half an hour", 4: "forty minutes", 5: "fifty minutes", 6: "an hour"}


def at(ten):
    """The time on the kitchen clock."""
    hour = 11 + ten // 6
    return f"{hour if hour < 13 else hour - 12}.{ten % 6}0"


def _are(name):
    return "are" if name.endswith("s") and not name.endswith("roast") else "is"


def _parts(key, start):
    """Where a dish is, and from when until when."""
    found = []
    for where, long in DISHES[key]["stages"]:
        found.append((where, start, start + long))
        start += long
    return found


def _ready(key, start):
    return start + sum(long for _, long in DISHES[key]["stages"])


def wrong(dinner, starts):
    """Everything that would go wrong, as [what sort, which dish, when it starts, when it stops, in words]."""
    found, all_parts = [], [(key, *part) for key in dinner["dishes"] for part in _parts(key, starts[key])]
    for key in dinner["dishes"]:
        dish, end = DISHES[key], _ready(key, starts[key])
        name, stand = dish["name"], TENS - end
        cap = name[0].upper() + name[1:]
        them = "they" if _are(name) == "are" else "it"
        if stand < 0:
            found.append(["late", key, TENS, end, f"{cap} won’t be ready until {at(end)}."])
        elif stand < dish["rest"]:
            found.append(["early", key, end, TENS, f"{cap} {'have' if them == 'they' else 'has'} to stand for {SPANS[dish['rest']]} before you can cut {'them' if them == 'they' else 'it'}."])
        elif stand > dish["keep"]:
            found.append(["cold", key, end + dish["keep"], TENS, f"{cap} would be ready at {at(end)}, and {them}’d be cold by one."])
    for sort, where, most, words in (("shelves", OVEN, dinner["shelves"], ("shelf", "shelves")), ("rings", RING, dinner["rings"], ("ring", "rings"))):
        for ten in range(TENS):
            n = sum(1 for _, w, a, b in all_parts if w == where and a <= ten < b)
            if n > most:
                found.append([sort, "", ten, ten + 1, f"At {at(ten)} you’d need {n} {words[1]}, and there {'is' if most == 1 else 'are'} only {'one' if most == 1 else 'two'}."])
    for ten in range(TENS):
        n = sum(1 for _, _, a, _ in all_parts if a == ten)
        if n > dinner["hands"]:
            found.append(["hands", "", ten, ten + 1, f"At {at(ten)} there are {n} things to put on, and only {'one pair' if dinner['hands'] == 1 else 'two pairs'} of hands."])
    for key, where, a, b in all_parts:
        rule = DISHES[key]["rule"]
        if rule == "after":
            out = next(_ready(k, starts[k]) for k in dinner["dishes"] if k in ROASTS)
            if a < out:
                found.append(["after", key, a, min(out, TENS), f"You can’t start the gravy until the roast is out, and that’s not until {at(out)}." if out <= TENS else "You can’t start the gravy until the roast is out, and that’s far too late."])
        elif rule in ("shut", "slow"):
            for other, w, c, e in all_parts:
                if other == key or w != OVEN:
                    continue
                if rule == "slow" and a < e and c < b:
                    found.append(["slow", key, max(a, c), min(b, e), f"{DISHES[other]['name'][0].upper() + DISHES[other]['name'][1:]} can’t be in the oven with the rice pudding."])
                elif rule == "shut":
                    for when, doing in ((c, "going in"), (e, "coming out")):
                        if a < when < b:
                            found.append(["shut", key, when, when + 1, f"{DISHES[other]['name'][0].upper() + DISHES[other]['name'][1:]} would be {doing} at {at(when)}, with the Yorkshire puddings in there."])
    return found


SOLVED = {}


def answers(n):
    """Every way of getting it right. It's worked out once, and then remembered."""
    if n in SOLVED:
        return SOLVED[n]
    dinner = DINNERS[n]
    order = sorted(dinner["dishes"], key=lambda k: (k not in ROASTS, DISHES[k]["keep"] - DISHES[k]["rest"], k))
    used, hands, spells, found, starts = {OVEN: [0] * TENS, RING: [0] * TENS}, [0] * TENS, [], [], {}
    most = {OVEN: dinner["shelves"], RING: dinner["rings"]}

    def fits(parts, rule):
        for where, a, b in parts:
            if hands[a] >= dinner["hands"] or any(used[where][t] >= most[where] for t in range(a, b)):
                return False
            for c, d, other in spells if where == OVEN else ():
                if "slow" in (rule, other) and a < d and c < b or rule == "shut" and (a < c < b or a < d < b) or other == "shut" and (c < a < d or c < b < d):
                    return False
        return True

    def add(parts, rule, by):
        for where, a, b in parts:
            hands[a] += by
            for t in range(a, b):
                used[where][t] += by
            if where == OVEN:
                spells.append((a, b, rule)) if by > 0 else spells.pop()

    def go(i):
        if i == len(order):
            found.append(dict(starts))
            return
        key, dish = order[i], DISHES[order[i]]
        for stand in range(dish["rest"], dish["keep"] + 1):
            start = TENS - stand - _ready(key, 0)
            parts = _parts(key, start)
            if dish["rule"] == "after" and start < _ready(order[0], starts[order[0]]) or not fits(parts, dish["rule"]):
                continue
            add(parts, dish["rule"], 1)
            starts[key] = start
            go(i + 1)
            del starts[key]
            add(parts, dish["rule"], -1)
    go(0)
    SOLVED[n] = found
    return found


def _book(village):
    return dict(dict(done=[], at=None, starts={}, goes=0), **(village.roast or {}))


def _guests(village, n):
    """The same people come every time, as long as they're still here."""
    dice = random.Random(f"dinner {village.seed} {n}")
    people = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting]
    return dice.sample(people, min(5, len(people)))


def _now(village):
    book = _book(village)
    if book["at"] is None:
        raise ValueError("there’s nothing on the cooker yet")
    return book, DINNERS[book["at"]]


def choose(village, n):
    if type(n) is not int or not 0 <= n < len(DINNERS):
        raise ValueError("that isn’t one of the dinners")
    village.roast = dict(_book(village), at=n, starts={key: 0 for key in DINNERS[n]["dishes"]}, goes=0)
    return ""


def put(village, dish, start):
    book, dinner = _now(village)
    if type(dish) is not str or dish not in dinner["dishes"]:
        raise ValueError("that isn’t for today")
    if type(start) is not int or not 0 <= start < TENS:
        raise ValueError("it has to go on between eleven and one")
    village.roast = dict(book, starts=dict(book["starts"], **{dish: start}))
    return ""


def ask(village):
    """The person who's sitting in the kitchen knows when one of them ought to go on, and they always leave alone what is right."""
    book, dinner = _now(village)
    starts, guest = book["starts"], _guests(village, book["at"])
    who = guest[0].first if guest else "Somebody"
    best = max(answers(book["at"]), key=lambda way: sum(way[k] == starts[k] for k in way))
    off = [key for key in dinner["dishes"] if best[key] != starts[key]]
    if not off:
        return f"{who} says that it’s all right as it is, and could you hurry up?"
    key = min(off, key=lambda k: (DISHES[k]["keep"] - DISHES[k]["rest"], -_ready(k, 0)))
    return f"{who} says that {DISHES[key]['name']} ought to go on at {at(best[key])}. They’ve said nothing else, but they’re looking at the rest of it."


def serve(village):
    """One o'clock. Either it's all there, or somebody will mention it."""
    book, dinner = _now(village)
    n, bad = book["at"], wrong(dinner, book["starts"])
    dice = random.Random(f"served {village.seed} {n} {book['goes']}")
    people = _guests(village, n)
    book = dict(book, goes=book["goes"] + 1)
    if bad:
        said = []
        for sort in dict.fromkeys(line[0] for line in bad):
            key = next(line[1] for line in bad if line[0] == sort)
            it = DISHES[key]["name"] if key else ""
            said.append(dice.choice(GRUMBLES[sort]).format(it=it, It=it[:1].upper() + it[1:]))
        village.roast = book
        return dict(well=False, said=said[:3])
    first = n not in book["done"]
    said = dice.sample(PRAISE, 2)
    if first:
        me = resident.you(village) if village.you else None
        book["done"] = sorted(book["done"] + [n])
        for one in people:
            one.mood += 5
            if me:
                village.recall(one, me, 6, f"{me.first} cooked a Sunday dinner, and all of it was hot")
        if len(book["done"]) in (1, len(DINNERS)):
            village.tell(f"{me.name if me else 'A visitor'} has cooked a Sunday dinner for {len(people)}, and it was all hot, and all of it was ready at one o’clock. Nobody here can remember that happening before.", "village", 4, ([me] if me else []) + people[:1])
    village.roast = book
    return dict(well=True, said=said)


def tally(village):
    done = len(_book(village)["done"])
    return done, done == len(DINNERS)


def _span(dish):
    where = {OVEN: "in the oven", RING: "on a ring"}
    cooks = ", and then ".join(f"{SPANS[long]} {where[place]}" for place, long in dish["stages"])
    rest, keep = dish["rest"], dish["keep"]
    if rest:
        stand = f"It has to stand for {SPANS[rest]} afterwards, and it can stand for {SPANS[keep]}."
    elif keep:
        stand = f"After that {'they' if _are(dish['name']) == 'are' else 'it'} can wait for {SPANS[keep]}, but no longer."
    else:
        stand = f"{'They have' if _are(dish['name']) == 'are' else 'It has'} to be ready at one o’clock exactly."
    return f"{cooks[0].upper() + cooks[1:]}. {stand}{' ' + dish['note'] if dish['note'] else ''}"


def page(village):
    book = _book(village)
    out = dict(dinners=[dict(name=d["name"], about=d["about"], many=len(d["dishes"]), done=n in book["done"]) for n, d in enumerate(DINNERS)], star=tally(village)[1], game=None)
    if book["at"] is not None:
        dinner = DINNERS[book["at"]]
        out["game"] = dict(number=book["at"], tens=TENS, shelves=dinner["shelves"], rings=dinner["rings"], hands=dinner["hands"], wrong=wrong(dinner, book["starts"]),
                           dishes=[dict(key=k, name=DISHES[k]["name"], how=_span(DISHES[k]), rest=DISHES[k]["rest"], keep=DISHES[k]["keep"], stages=DISHES[k]["stages"], start=book["starts"][k]) for k in dinner["dishes"]],
                           who=[dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), height=p.height, coat=p.coat, hat=p.hat) for p in _guests(village, book["at"])])
    return out
