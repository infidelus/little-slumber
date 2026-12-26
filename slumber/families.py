"""The family trees at the back of the parish register.

Everybody knows who their parents are, so all this has to do is to put them together: it starts with the
people whose own parents nobody here ever met, and works down. Nothing is saved, as nothing is made up.
"""


def _children(village):
    """Who had whom: parent id -> the other parent's id -> the children, eldest first."""
    found = {}
    for p in sorted(village.people.values(), key=lambda p: (p.born, int(p.id[1:]))):
        for one in p.parents:
            other = next((i for i in p.parents if i != one), "")
            found.setdefault(one, {}).setdefault(other, []).append(p.id)
    return found


def _about(village, p):
    """Somebody's line in the tree: when they were born, and what has become of them."""
    from . import visiting
    here = p.alive or p.id in visiting.away(village)
    line = dict(id=p.id, name=p.name, here=here, coat=p.coat, hat=p.hat, height=p.height, job=p.job if here else "")
    born = p.born[:4]
    if here:
        return dict(line, age=p.age(village.today()), text=village.place_name(p.home))
    year = village.date_of(p.left).year
    line["age"] = p.age(village.date_of(p.left))
    return dict(line, text=f"{year}: went {p.moved}" if p.moved else f"{born} to {year}", gone=not p.moved)


def _branch(village, pid, had, seen):
    """Somebody, whoever they had children with (or live with), and then everybody below."""
    p = village.people[pid]
    seen.add(pid)
    unions = [(other, children) for other, children in had.get(pid, {}).items()]
    if p.partner and p.partner in village.people and p.partner not in [other for other, _ in unions]:
        unions.append((p.partner, []))
    with_whom = []
    for other, children in unions:
        if other:
            seen.add(other)
        with_whom.append(dict(who=_about(village, village.people[other]) if other else None,
                              children=[_branch(village, child, had, seen) for child in children]))
    return dict(who=_about(village, p), unions=with_whom)


def _depth(branch):
    return 1 + max((_depth(child) for union in branch["unions"] for child in union["children"]), default=0)


def _everyone(branch):
    yield branch["who"]
    for union in branch["unions"]:
        if union["who"]:
            yield union["who"]
        for child in union["children"]:
            yield from _everyone(child)


def page(village):
    """Every family with at least one child in it and somebody still here, the longest first."""
    had, trees = _children(village), []
    first = [i for i in had if not village.people[i].parents]
    for pid in first:
        seen = set()
        trees.append((_branch(village, pid, had, seen), seen))
    # Both halves of a couple would head the same tree, so whichever shows the most people is kept.
    trees.sort(key=lambda t: (-_depth(t[0]), -len(t[1]), t[0]["who"]["id"]))
    kept, shown = [], []
    for tree, seen in trees:
        if not any(seen <= other for other in shown):
            shown.append(seen)
            kept.append(tree)
    found = []
    for tree in kept:
        people = {q["id"]: q for q in _everyone(tree)}
        here = sum(q["here"] for q in people.values())
        if here:
            found.append(dict(name=tree["who"]["name"].split(" ")[-1], depth=_depth(tree), people=len(people), here=here, tree=tree))
    return found


def has_one(person, village):
    """Whether somebody is worth looking up here: they are a parent, or a child, or have married one."""
    if person.guest or person.visiting:
        return False
    parents = {i for p in village.people.values() for i in p.parents}
    return bool(person.parents or {person.id, person.partner} & parents or (person.partner and village.people[person.partner].parents))
