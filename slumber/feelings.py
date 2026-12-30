"""What people think of each other, for the page that says who likes whom.

It's all true. Everybody has got a number for everybody else (see relations, in people.py), and those go up and down whenever
two people talk. This puts them into words, and picks out the ones that are worth keeping an eye on.
"""

from .people import compatibility

DAY = 1440
FROM = 5                                 # anybody younger than this likes whoever has got the biscuits
# What one person thinks of another, starting from the top. The first one that's low enough is the one.
VIEWS = [(60, "thinks the world of {b}"), (35, "is very fond of {b}"), (15, "likes {b}"), (5, "gets on with {b}, as far as it goes"), (-5, "hasn’t made up {their} mind about {b}"),
         (-15, "finds {b} a bit much"), (-35, "goes the long way round, so as not to meet {b}"), (-1000, "can’t stand {b}")]
TOGETHER = {"friends": "They’re friends", "feud": "They aren’t speaking", "courting": "They’re courting", "engaged": "They’re going to be married"}


def _talks(village, p):
    return bool(p and p.alive and not (p.left or p.dog or p.guest or p.visiting)) and p.age(village.today()) >= FROM


def view(a, b):
    n = a.relations.get(b.id, 0)
    text = next(words for least, words in VIEWS if n >= least)
    return f"{a.first} {text.format(b=b.first, their=a.their)}."


def _bond(village, a, b):
    return village.bonds.get("|".join(sorted((a.id, b.id))))


def _who(p):
    return dict(id=p.id, name=p.name, first=p.first)


def _long(village, since):
    days = max(0, village.minute - since) // DAY
    return "since this morning" if not days else "since yesterday" if days == 1 else f"for {days} days" if days < 60 else f"for {days // 30} months" if days < 730 else f"for {days // 365} years"


def worth_watching(village):
    """Who has fallen out, who hasn't, and who might be about to do one or the other."""
    folk = sorted((p for p in village.living() if _talks(village, p)), key=lambda p: int(p.id[1:]))
    ties, warming, cooling, lopsided = [], [], [], []
    ids = {p.id: p for p in folk}
    for key, bond in sorted(village.bonds.items(), key=lambda pair: (-pair[1]["since"], pair[0])):
        a, b = (ids.get(one) for one in key.split("|"))
        if a and b:
            ties.append(dict(a=_who(a), b=_who(b), kind=bond["kind"], cause=bond.get("cause") or "", long=_long(village, bond["since"])))
    for n, a in enumerate(folk):
        for b in folk[n + 1:]:
            if village.related(a, b) or _bond(village, a, b) or village.is_adult(a) != village.is_adult(b):
                continue
            one, two = a.relations.get(b.id, 0), b.relations.get(a.id, 0)
            both = (one + two) / 2
            warming.append((both, a, b)) if both >= 35 else cooling.append((-both, a, b)) if both <= -22 else None
            keen, other = (a, b) if one > two else (b, a)
            if max(one, two) >= 20 and min(one, two) <= 4:
                lopsided.append((abs(one - two), keen, other))
    out = dict(ties=ties)
    for name, some in (("warming", warming), ("cooling", cooling), ("lopsided", lopsided)):
        picked, seen = [], set()
        for _, a, b in sorted(some, key=lambda one: (-one[0], int(one[1].id[1:]), int(one[2].id[1:]))):
            if not {a.id, b.id} & seen:                          # nobody is in the same list twice
                seen |= {a.id, b.id}
                picked.append(dict(a=_who(a), b=_who(b), said=f"{view(a, b)} {view(b, a)}"))
        out[name] = picked[:3]
    return out


def between(village, one, other):
    """Everything there is to say about two people."""
    a, b = (village.people.get(key) if isinstance(key, str) else None for key in (one, other))
    if not _talks(village, a) or not _talks(village, b) or a is b:
        raise ValueError("you’ll have to choose two different people")
    bond, lines = _bond(village, a, b), [view(a, b), view(b, a)]
    if a.partner == b.id:
        lines.append("They’re married.")
    elif bond:
        cause = bond.get("cause")
        lines.append(f"{TOGETHER[bond['kind']]}{', ' + _long(village, bond['since']) if bond['kind'] == 'feud' else ''}{'' if not cause else f', because of {cause}' if bond['kind'] == 'feud' else f', and it goes back to {cause}'}.")
    elif a.id in b.parents or b.id in a.parents or set(a.parents) & set(b.parents):
        lines.append("They’re family.")
    elif a.home == b.home:
        lines.append("They live in the same house.")
    else:
        like = compatibility(a, b)
        warm = (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2
        lines.append("They’re each other’s sort of person." if like >= 1.5 else "It’s surprising that they get on at all." if like <= -1.5 and warm > 5 else "They’re very different people." if like <= -1.5 else "There’s nothing going on there, or nobody has noticed it.")
    if a.hobby == b.hobby:
        lines.append(f"They both like {a.hobby}.")
    remembers = []
    for p, q in ((a, b), (b, a)):
        mine = [m for m in p.memories if m[1] == q.id]
        if mine:
            _, _, amount, what = max(mine, key=lambda m: (abs(m[2]), m[0]))
            remembers.append(dict(_who(p), text=f"{'Still smiles about' if amount > 0 else 'Hasn’t forgotten'} {what}."))
    return dict(a=_who(a), b=_who(b), lines=lines, remembers=remembers)
