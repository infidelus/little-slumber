"""Going down into the village on foot, and the nine gnomes who can only be seen from there.

All of the drawing is in web/onfoot.js. This knows where the gnomes have got to, which never changes in any one village,
and which of them you've found.
"""

import random

GNOMES = [                           # what they're called, their hats, and what they say when they've been found
    ("Clive", "red", "I’m not lost. I’m between gardens."),
    ("Big Trevor", "blue", "You haven’t seen me. I haven’t seen you. That’s how it works."),
    ("Maureen", "green", "Eleven years I stood by that rockery. Eleven. Nobody ever asked me about it."),
    ("Little Trevor", "yellow", "Has Big Trevor sent you? Don’t say you’ve seen me."),
    ("Sandra", "purple", "I came out for a breath of air in 1987."),
    ("The Colonel", "red", "Excellent spot, this. You can see everybody’s knees."),
    ("Doreen", "blue", "If it’s about the fishing rod, I was only borrowing it."),
    ("Keith", "green", "I’ve been in this field so long that somebody has watered me."),
    ("Pauline", "yellow", "I was going to see the world. Then it went all white at the edges."),
]
BEHIND = ("church", "pub", "farm", "school")
NEXT_TO = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _reach(village):
    """Everywhere that you can walk to from the green, one square at a time."""
    rows, green = village.map.rows(), village.map.places["green"]
    start = (green["x"], green["y"])
    seen, edge = {start: 0}, [start]
    while edge:
        ahead = []
        for x, y in edge:
            for dx, dy in NEXT_TO:
                spot = x + dx, y + dy
                if spot in seen or not (1 <= spot[0] < len(rows[0]) - 1 and 1 <= spot[1] < len(rows) - 1) or rows[spot[1]][spot[0]] in "~TB":
                    continue
                seen[spot] = seen[(x, y)] + 1
                ahead.append(spot)
        edge = ahead
    return seen, rows


def _places(village):
    seen, rows = _reach(village)
    dice, places, taken, out = random.Random(f"gnomes {village.seed}"), village.map.places, [], []

    def next_to(x, y, what):
        return sum(rows[y + dy][x + dx] == what for dx, dy in NEXT_TO)

    def stand(clue, wanted):
        """Any of the best squares, by how much each is wanted, as long as nobody else is near."""
        free = [spot for spot in sorted(seen) if all(abs(spot[0] - x) + abs(spot[1] - y) > 4 for x, y in taken)]
        best = max(wanted(*spot) for spot in free)
        x, y = dice.choice([spot for spot in free if wanted(*spot) == best])
        taken.append((x, y))
        out.append(dict(x=x + .5, y=y + .5, clue=clue))

    for key in BEHIND:
        place = places[key]
        middle, back = place["x"] + place["w"] / 2, place["y"] - 1
        stand(f"round the back of {place['name']}", lambda x, y: -abs(x + .5 - middle) - 3 * abs(y - back))
    pond, bridge, field = places["pond"], places["bridge"], places["field"]

    def by_the_pond(x, y):
        return next_to(x, y, "~") * (abs(x - pond["x"]) < 8 and abs(y - pond["y"]) < 6)

    def by_the_river(x, y):
        return min(1, next_to(x, y, "~")) * (abs(y - bridge["y"]) > 9 and abs(x - pond["x"]) > 8)

    stand("in among the trees, being a toadstool", lambda x, y: next_to(x, y, "T"))
    stand("by the duck pond, with a fishing rod", by_the_pond)
    stand("on the bank of the river, a good long way from the bridge", by_the_river)
    stand(f"standing about in {field['name']}, like a crop", lambda x, y: (rows[y][x] == "f") * (abs(x - field["x"]) < 7) * (abs(y - field["y"]) < 7))
    stand("at the very edge of the map, a long way from anybody", lambda x, y: seen[(x, y)] if min(x, y, len(rows[0]) - 1 - x, len(rows) - 1 - y) <= 1 else 0)
    return out


def where(village):
    """Worked out once, and kept with the map."""
    if not hasattr(village.map, "gnomes"):
        village.map.gnomes = _places(village)
    return village.map.gnomes


def page(village):
    found = village.gnomes or []
    return dict(gnomes=[dict(n=n, x=spot["x"], y=spot["y"], hat=GNOMES[n][1], clue=spot["clue"], found=n in found, name=GNOMES[n][0] if n in found else "", says=GNOMES[n][2] if n in found else "")
                        for n, spot in enumerate(where(village))])


def find(village, n):
    """You've walked up to one of them."""
    if type(n) is not int or not 0 <= n < len(GNOMES):
        raise ValueError("there isn’t a gnome there")
    found = village.gnomes or []
    if n not in found:
        village.gnomes = found + [n]
        if len(village.gnomes) == len(GNOMES):
            village.tell("All nine of the missing gnomes have been found. None of them wants to come home.", "village", 2, [])
    return dict(name=GNOMES[n][0], says=GNOMES[n][2], left=len(GNOMES) - len(village.gnomes))


def tally(village):
    found = len(village.gnomes or [])
    return found, found == len(GNOMES)
