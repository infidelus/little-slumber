"""Yesterday, from above: where everybody went, and which way they walked.

It all comes out of the same notes that people keep for the lost property box, so it's true, and nothing has to be saved.
The browser moves everybody about. What's worked out here is who was where, the way between the two, and a few things that
nobody would have noticed unless they'd been watching the whole village at once.
"""
from . import gossip, lostproperty, words

DAY = 1440
UP = 4 * 60                    # where it starts. There's nothing to see before that but bedroom windows
SQUARE = 8                     # how many yards there are to a square
NEAR = 20                      # how many minutes two people can miss each other by, for it to count


def way(village, start, end):
    """The corners of the way from one door to another, and how many squares it is."""
    doors = village.map.places
    here, there = tuple(doors[start]["door"]), tuple(doors[end]["door"])
    steps, path = village.map.directions_to(there), [here]
    while path[-1] != there and path[-1] in steps and len(path) < 400:
        path.append(steps[path[-1]])
    if path[-1] != there:
        path = [here, there]
    corners = [path[0]] + [b for a, b, c in zip(path, path[1:], path[2:]) if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1])] + path[-1:]
    return [list(corner) for corner in corners], len(path) - 1


def _missed(village, days, ways):
    """Two people who like each other, and who'd have met if one of them had been a bit quicker."""
    best = None
    for key, bond in sorted(village.bonds.items()):
        a, b = key.split("|")
        if bond["kind"] not in ("friends", "courting", "engaged") or a not in days or b not in days:
            continue
        away = [[stop for stop in days[one] if not stop[0].startswith("home")] for one in (a, b)]
        if any(p[0] == q[0] and p[1] < q[2] and q[1] < p[2] for p in away[0] for q in away[1]):
            continue                                      # they did see each other, so it doesn't matter
        for one, other, mine, theirs in ((a, b, *away), (b, a, away[1], away[0])):
            for p in mine:
                for q in theirs:
                    gap = q[1] - p[2]
                    if p[0] == q[0] and 1 <= gap <= NEAR and (not best or gap < best[0]):
                        best = (gap, one, other, p[0], p[2])
    return best


def _things(village, days, ways, about):
    """What you'd only know if you'd seen all of it: a list of dict(text, at, who)."""
    out, first, far = [], lambda one: village.people[one].name, {}
    for one, stops in days.items():
        far[one] = sum(ways[f"{a[0]}>{b[0]}"][1] for a, b in zip(stops, stops[1:]))
    if any(far.values()):
        one = max(far, key=lambda i: (far[i], -int(i[1:])))
        miles = far[one] * SQUARE / 1760
        out.append(dict(text=f"{first(one)} walked the furthest, which was about {miles:.1f} miles. {'It’s a round trip.' if days[one][0][0] == days[one][-1][0] else 'That’s one way.'}", at=days[one][0][2], who=one))
    fullest = (0, "", 0)
    for place in sorted(about):
        for at in range(UP, DAY, 15):
            there = sum(1 for stops in days.values() for where, since, until in stops if where == place and since <= at <= until)
            fullest = max(fullest, (there, place, -at))
    if fullest[0] > 2:
        out.append(dict(text=f"The most people in one place was {words.NUMBERS[fullest[0]] if fullest[0] < len(words.NUMBERS) else fullest[0]}, {about[fullest[1]]}, at {village.clock(-fullest[2])}.", at=-fullest[2], who=""))
    miss = _missed(village, days, ways)
    if miss:
        gap, one, other, place, at = miss
        out.append(dict(text=f"{first(other)} got {'to the ' + about[place].split('the ', 1)[1] if 'the ' in about[place] else 'there'} {words.NUMBERS[gap]} minute{'s' if gap > 1 else ''} after {first(one)} had left. They’d have been so pleased to see each other.", at=at, who=other))
    indoors = [one for one, stops in days.items() if all(place == village.people[one].home for place, _, _ in stops)]
    if indoors:
        out.append(dict(text=f"{first(indoors[0])} didn’t go out at all." if len(indoors) == 1 else f"{words.NUMBERS[len(indoors)].capitalize() if len(indoors) < len(words.NUMBERS) else len(indoors)} people didn’t go out at all, and {first(indoors[0])} was one of them.", at=12 * 60, who=indoors[0]))
    empty = [place for place in sorted(about) if not any(where == place for stops in days.values() for where, _, _ in stops)]
    if empty:
        out.append(dict(text=f"Nobody was {about[empty[0]]} all day.", at=12 * 60, who=""))
    return out


def page(village):
    days, start, places = lostproperty.yesterday(village), (village.minute // DAY - 1) * DAY, village.map.places
    if not days:
        return dict(people=[], ways={}, where={}, events=[], things=[], day="", start=UP)
    ways = {}
    for stops in days.values():
        for a, b in zip(stops, stops[1:]):
            key = f"{a[0]}>{b[0]}"
            if key not in ways:
                ways[key] = way(village, a[0], b[0])
    about = {key: lostproperty._where(village, key) for key, place in places.items() if place["kind"] in lostproperty.IN}
    moods, day = {i["key"]: i["mood"] for i in words.INCIDENTS}, village.date_of(start)
    events = [dict(at=s["t"] - start, clock=village.clock(s["t"] - start), who=s["who"], text=gossip.wording(village.people, s["versions"][0]) + ".", good=moods[s["versions"][0]["key"]] > 0)
              for s in village.stories if start <= s["t"] < start + DAY and s["who"] in days and not s.get("invented")]
    return dict(day=f"{day:%A} {day.day} {day:%B}", start=UP, ways={key: corners for key, (corners, _) in ways.items()}, events=sorted(events, key=lambda e: e["at"]), things=_things(village, days, ways, about),
                where={key: about.get(key) or lostproperty._where(village, key) for key in {stop[0] for stops in days.values() for stop in stops}},
                people=[dict(id=one, name=village.people[one].name, first=village.people[one].first, home=village.people[one].home, stops=stops) for one, stops in days.items()])
