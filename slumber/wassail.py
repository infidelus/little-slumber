"""
The Twelfth Night wassail: singing to three old apple trees, so that they will bear.

You write the verses. Each tree has its own temper, which changes from year to year,
and somebody in the village has an idea what it is. Nothing much seems to come of it
until Apple Day, on the twenty-first of October, when somebody counts the apples.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
EARLY = 15 * 60                # the lanterns go up at three o'clock
STYLES = ("flatter", "threaten", "bribe", "joke")
APPLE_DAY = (10, 21)


def _event(village):
    return next((e for e in village.events if e["key"] == "wassail"), None)


def is_today(village):
    return _event(village) is not None


def is_open(village):
    event = _event(village)
    return bool(event) and EARLY <= village.minute % DAY < event["end"]


def current(village):
    """This year's three trees. Their names stay the same for ever, and their tempers do not."""
    if not is_today(village):
        return None
    year = village.today().year
    if not village.orchard or village.orchard["year"] != year:
        names = random.Random(f"orchard {village.seed}").sample(words.TREE_NAMES, 3)
        dice = random.Random(f"wassail {village.seed} {year}")
        tempers = [dice.choice(STYLES) for _ in names]
        if len(set(tempers)) == 1:
            tempers[2] = dice.choice([s for s in STYLES if s != tempers[0]])
        able = [p for p in village.living() if p.age(village.today()) >= 8 and not p.guest and not p.you]
        asked = dice.sample(able, min(3, len(able)))
        trees = [dict(name=name, temper=temper, hint=dice.choice(words.TREE_HINTS[temper]), by=asked[i].id if i < len(asked) else "", sung=None)
                 for i, (name, temper) in enumerate(zip(names, tempers))]
        village.orchard = dict(year=year, trees=trees, crop=None, past=(village.orchard or {}).get("past", []))
    return village.orchard


def _lines(village, tree):
    """The first and second lines to choose from, shuffled, so that the styles do not give themselves away."""
    verse = words.WASSAIL_VERSES[tree]
    dice = random.Random(f"verses {village.seed} {village.today().year} {tree}")
    return [dice.sample(STYLES, len(STYLES)) for _ in verse]


def sing(village, tree, first, second):
    """Sing two lines to a tree. Which ones they are is given by where they stood in the lists."""
    if not is_open(village):
        raise ValueError("the trees have gone back to sleep")
    if type(tree) is not int or not 0 <= tree < 3 or any(type(n) is not int or not 0 <= n < len(STYLES) for n in (first, second)):
        raise ValueError("nobody knew the words")
    wood = current(village)["trees"][tree]
    if wood["sung"]:
        raise ValueError("it has been sung to, and does not like a fuss")
    orders = _lines(village, tree)
    chosen = [orders[0][first], orders[1][second]]
    liked = sum(style == wood["temper"] for style in chosen)
    wood["sung"] = dict(liked=liked, lines=[words.WASSAIL_VERSES[tree][i][style] for i, style in enumerate(chosen)], you=True)
    return dict(liked=liked, said=words.TREE_ANSWERS[liked].format(name=wood["name"]))


def result(village):
    """The singing is over. Any tree that you left out gets whatever everybody else could remember."""
    orchard = current(village)
    dice = random.Random(f"howling {village.seed} {orchard['year']}")
    yours = [t for t in orchard["trees"] if t["sung"]]
    for i, tree in enumerate(orchard["trees"]):
        if not tree["sung"]:
            chosen = [dice.choice(STYLES) for _ in range(2)]
            tree["sung"] = dict(liked=sum(s == tree["temper"] for s in chosen), lines=[words.WASSAIL_VERSES[i][n][s] for n, s in enumerate(chosen)], you=False)
    orchard["liked"] = sum(t["sung"]["liked"] for t in orchard["trees"])
    if yours:
        best = max(yours, key=lambda t: t["sung"]["liked"])
        return f"The verse for {best['name']} was new this year: \u201c{' '.join(best['sung']['lines'])}\u201d"
    return ""


def watch(village):
    """On Apple Day somebody counts them."""
    orchard, today = village.orchard, village.today()
    if (not orchard or orchard["crop"] is not None or "liked" not in orchard or orchard["year"] != today.year
            or (today.month, today.day) != APPLE_DAY or village.minute % DAY < 10 * 60):
        return
    dice = random.Random(f"apples {village.seed} {today.year}")
    orchard["crop"] = [max(1, 9 + 14 * t["sung"]["liked"] + dice.randint(-5, 6)) for t in orchard["trees"]]
    total, best = sum(orchard["crop"]), max(range(3), key=lambda i: orchard["crop"][i])
    level = 0 if orchard["liked"] <= 1 else 1 if orchard["liked"] <= 3 else 2
    yours = any(t["sung"]["you"] for t in orchard["trees"])
    text = f"It is Apple Day. The three old trees have given {total} baskets, {orchard['crop'][best]} of them from {orchard['trees'][best]['name']}. {words.APPLE_DAY[level]}"
    if yours:
        text += " " + words.APPLE_THANKS[level]
    village.tell(text, "village", 6)
    orchard["past"] = (orchard["past"] + [dict(year=today.year, baskets=total, you=yours)])[-30:]


def page(village):
    orchard = current(village)
    past = (village.orchard or {}).get("past", [])[::-1]
    if not orchard:
        last = village.orchard
        waiting = bool(last) and last["crop"] is None and "liked" in last and last["year"] == village.today().year
        return dict(on=False, past=past, waiting=waiting, trees=[dict(name=t["name"], lines=t["sung"]["lines"]) for t in last["trees"] if t["sung"]] if waiting else [])
    trees = []
    for i, tree in enumerate(orchard["trees"]):
        by, orders = village.people.get(tree["by"]), _lines(village, i)
        trees.append(dict(name=tree["name"], hint=tree["hint"], by=dict(id=by.id, name=by.name) if by else None, sung=tree["sung"],
                          choices=[[words.WASSAIL_VERSES[i][n][style] for style in order] for n, order in enumerate(orders)]))
    return dict(on=True, open=is_open(village), over=village.minute % DAY >= _event(village)["end"], trees=trees, past=past)
