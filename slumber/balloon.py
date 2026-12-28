"""The Flying Marrow, which is a hot-air balloon.

It can only go up and down. The wind does the rest, and blows a different way at every height, so the way to steer is to
find a wind that's going where you want to go. Somebody has painted a white cross on the grass, and you're meant to come
down on it. The flying is all in web/onfoot.js, and in web/marrow.js for anybody who would sooner see it from above. This decides which way the winds blow, where the cross is, and where
it was that you came down.
"""

import math
import random

from . import onfoot

HEIGHTS = (1.5, 8, 15, 26)           # where each of the three winds starts, and as high as it goes
SPEEDS = (0.8, 1.1, 1.4)             # in squares a second
BANG_ON = 4                          # paces, and there are two paces to a square
TOO_MUCH = {"storm": "there’s a storm, and the balloon’s hiding under a sheet", "wind": "it’s too windy, and the balloon’s leaving without anybody", "fog": "it’s foggy, and you’d never know whether you’d gone up"}
OPEN_GROUND = ".g"
PLACES = {"church": "You came down on the church. The vicar would like it noted that this isn’t the usual way in.", "pub": "You came down on the roof of the pub. Somebody has passed you up a glass.",
          "school": "You came down on the school roof. There are eleven tennis balls up here, and a shoe.", "farm": "You came down on the farmhouse. The cows are pretending that they haven’t seen."}
ROOF = "You came down on the roof of {name}. Somebody has come out to look at their chimney."
WATER = ["You came down in the water. The ducks have moved up.", "You came down in the water. It’s all right, because the basket floats. It’s all right, because it nearly floats."]
TREE = ["You came down in a tree. There’s somebody’s kite here already.", "You came down in a tree, and a pigeon has asked for your ticket."]
CROP = ["You came down in the middle of the crops. By the weekend there’ll be people here from the newspapers.", "You came down in a field, and now there’s a circle in it."]
AWAY = ["You came down in the next parish, and had to walk back. They were very nice about it.", "You came down off the edge of the map. There’s nothing there. It’s quite restful."]
GRASS = ["You came down on the grass, sideways, and got out as though you’d meant to.", "The basket bounced three times, and you said a different word each time.", "A perfect landing, apart from the last bit."]
SPOT_ON = ["Right on the cross! Somebody has gone to fetch the vicar, so that he can see.", "Right on the cross! There’s been some clapping, and it wasn’t only you."]


def _why_not(village):
    return TOO_MUCH.get(village.sky(), "")


def _crosses(village):
    """Every bit of open grass with nothing in the way, a fair distance from the green."""
    if not hasattr(village.map, "crosses"):
        seen, rows = onfoot._reach(village)
        green = village.map.places["green"]
        village.map.crosses = [(x, y) for x, y in sorted(seen) if 12 < math.hypot(x - green["x"], y - green["y"]) < 34 and 3 < x < len(rows[0]) - 4 and 3 < y < len(rows) - 4
                               and all(rows[y + b][x + a] in OPEN_GROUND for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))]
    return village.map.crosses


def page(village):
    had = village.balloon or {}
    return dict(why=_why_not(village), flights=had.get("flights", 0), best=had.get("best"), star=tally(village)[1])


def tally(village):
    """(how many times you have been up, whether you have ever come down on the cross)."""
    had = village.balloon or {}
    return had.get("flights", 0), had.get("best") is not None and had["best"] <= BANG_ON


def up(village):
    """Off you go. The winds are always spread well round the compass, so that there's a way of getting anywhere."""
    why = _why_not(village)
    if why:
        raise ValueError(why)
    had = village.balloon or dict(begun=0, flights=0, best=None)
    dice = random.Random(f"balloon {village.seed} {had['begun']}")
    first, way = dice.random() * 360, dice.choice((-1, 1))
    winds = [dict(low=HEIGHTS[n], pace=SPEEDS[n], way=round((first + way * 120 * n + dice.uniform(-18, 18)) % 360, 1)) for n in range(3)]
    x, y = dice.choice(_crosses(village))
    village.balloon = dict(had, begun=had["begun"] + 1, cross=[x + .5, y + .5])
    return dict(winds=winds, top=HEIGHTS[-1], cross=village.balloon["cross"])


def down(village, x, y):
    """Where you came down, what you came down on, and how far that is from the cross."""
    had = village.balloon or {}
    if not had.get("cross"):
        raise ValueError("you haven’t gone up")
    if not all(type(n) in (int, float) and math.isfinite(n) and -60 <= n <= 160 for n in (x, y)):
        raise ValueError("that isn’t anywhere")
    rows = village.map.rows()
    paces = round(math.hypot(x - had["cross"][0], y - had["cross"][1]) * 2)
    dice = random.Random(f"landing {village.seed} {had['begun']}")
    roof = next((p for p in village.map.places.values() if not p.get("outdoors") and p["x"] <= x < p["x"] + p["w"] and p["y"] <= y < p["y"] + p["h"]), None)
    inside = 0 <= x < len(rows[0]) and 0 <= y < len(rows)
    under = rows[int(y)][int(x)] if inside else ""
    if paces <= BANG_ON:
        says = dice.choice(SPOT_ON)
    elif roof:
        says = PLACES.get(roof["kind"], ROOF).format(name=roof["name"])
    else:
        says = dice.choice(AWAY if not inside else WATER if under == "~" else TREE if under == "T" else CROP if under in "fa" else GRASS)
    record = had["best"] is None or paces < had["best"]
    village.balloon = dict(begun=had["begun"], flights=had["flights"] + 1, best=paces if record else had["best"])
    if village.balloon["flights"] == 1:
        village.tell("The Flying Marrow has been up over the village, and has come down again, which is the part that people were worried about.", "village", 3, [])
    if paces <= BANG_ON and (had["best"] is None or had["best"] > BANG_ON):
        village.tell("The Flying Marrow has landed right on the cross. The cross had been there since Easter, and people had stopped expecting it.", "village", 3, [])
    return dict(says=says, paces=paces, best=village.balloon["best"], record=record, hit=paces <= BANG_ON, flights=village.balloon["flights"])
