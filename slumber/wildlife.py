"""
Wildlife: who else lives here, and when you might see them.

Each creature has its months, its hours and its favourite ground. Villagers who
happen to be nearby may notice one, and the first swallow of the year is news.
You can keep a notebook of your own by clicking on anything you spot.
"""
from . import words
from .almanac import sun_times

ALL_YEAR = range(1, 13)

# key: name, months, when, where, how many, chance of turning up each hour,
#      what to write in the notebook, and a hint for those who have not seen one.
# "when" is any of: day, dusk (which includes dawn), night.
CREATURES = {
    "robin":      ("a robin", ALL_YEAR, "day", "garden", 2, 0.35,
                   "Sings all winter to tell the other robins to clear off. It only sounds like a carol.", "Gardens, by day, all year round."),
    "squirrel":   ("a squirrel", ALL_YEAR, "day", "wood", 2, 0.3,
                   "Buries hundreds of nuts and forgets most of them. Snoring Wood is the result.", "Among the trees, by day."),
    "rabbit":     ("a rabbit", ALL_YEAR, "dusk", "grass", 4, 0.5,
                   "Never far from the allotments, and never sorry.", "Open grass, at dawn and dusk."),
    "heron":      ("a heron", ALL_YEAR, "day", "bank", 1, 0.2,
                   "Stands by the river like an umbrella somebody has left behind.", "The river bank, by day. It will be standing still."),
    "kingfisher": ("a kingfisher", ALL_YEAR, "day", "bank", 1, 0.05,
                   "A blue spark, gone before you can point at it.", "The river bank, by day. You will have to be lucky."),
    "fox":        ("a fox", ALL_YEAR, "night", "lane", 1, 0.25,
                   "Knows when bin day is better than anybody at the council.", "The lanes, after dark."),
    "owl":        ("a barn owl", ALL_YEAR, "night", "field", 1, 0.3,
                   "Flies without any sound at all, and is responsible for most of the local ghosts.", "Over the fields, after dark."),
    "deer":       ("a roe deer", ALL_YEAR, "dusk", "wood", 2, 0.12,
                   "Steps out, looks at you, and remembers an appointment elsewhere.", "The edge of the wood, at dawn or dusk."),
    "badger":     ("a badger", range(2, 12), "night", "wood", 1, 0.12,
                   "Built like a small settee. Has had the same front door for two hundred years.", "In the wood, at night, though not in midwinter."),
    "frog":       ("a frog", range(3, 7), "day", "pond", 3, 0.4,
                   "Has walked half a mile to be in this particular pond, and will not hear a word against it.", "Around the duck pond, in spring."),
    "hare":       ("a hare", range(2, 10), "dusk", "field", 2, 0.25,
                   "In March they box. It is nearly always the lady who starts it.", "The fields, at dawn or dusk, from February."),
    "hedgehog":   ("a hedgehog", range(4, 11), "night", "garden", 2, 0.35,
                   "Eats slugs, snores, and asks for nothing but a gap under the fence.", "Gardens, at night, from April to October."),
    "swallow":    ("a swallow", range(4, 10), "day", "air", 5, 0.5,
                   "Came six thousand miles from South Africa to nest in the same corner of the same barn.", "Overhead, by day, from April to September."),
    "butterfly":  ("a red admiral", range(5, 10), "day", "garden", 4, 0.45,
                   "Prefers fallen plums, and flies slightly less well after them.", "Gardens, on dry days from May to September."),
    "bat":        ("a pipistrelle bat", range(4, 11), "dusk", "air", 4, 0.45,
                   "Weighs the same as a twenty pence piece, and eats three thousand midges a night.", "Overhead at dusk, from April to October."),
    "geese":      ("a skein of geese", (10, 11, 1, 2), "day", "sky", 1, 0.08,
                   "Heard before they are seen, still arguing about the route.", "Passing over, in autumn and late winter."),
    "stag":       ("the white stag", (11, 12, 1, 2), "night", "wood", 1, 0.006,
                   "There is no white stag. Everybody is agreed about that. Best not to mention it.", "There is nothing else to see. Certainly not on winter nights, in the wood."),
}
AIRBORNE = ("swallow", "bat", "owl", "butterfly", "geese")
GROUND = {"garden": "^.,", "wood": "T.", "grass": ".g", "lane": "#,.g", "field": "f.", "bank": ".", "pond": "g"}


def time_of_day(village):
    rise, down = sun_times(village.today())
    now = village.minute % 1440
    if abs(now - rise) < 55 or abs(now - down) < 55:
        return "dusk"
    return "day" if rise < now < down else "night"


def about_now(village, key):
    """Is this the right month, hour and weather for one of these?"""
    _, months, when, *_ = CREATURES[key]
    sky = village.sky()
    today = village.today()
    if today.month not in months or time_of_day(village) != when or sky == "storm":
        return False
    if len(months) < 12 and today.month == months[0]:
        # Nobody arrives on the first of the month. Some years are early and some are late.
        if today.day < 2 + (today.year * 37 + village.seed * 11 + sum(map(ord, key)) * 7) % 22:
            return False
    return not (key in ("butterfly", "swallow", "bat") and sky in ("rain", "snow", "drizzle"))


def _haunts(village):
    """Lists of squares where each sort of creature can turn up, worked out once per map."""
    m = village.map
    if not hasattr(m, "haunts"):
        cells = {(x, y): c for y, row in enumerate(m.grid) for x, c in enumerate(row)}

        def near(x, y, chars, reach=1):
            return any(cells.get((x + dx, y + dy), "?") in chars for dx in range(-reach, reach + 1) for dy in range(-reach, reach + 1))

        pond = m.places["pond"]
        by_pond = [(x, y) for (x, y), c in cells.items() if abs(x - pond["x"]) < 7 and abs(y - pond["y"] + 2) < 5
                   and c == "g" and near(x, y, "~")]
        m.haunts = {
            "garden": [c for c, k in cells.items() if k == "^"],
            "wood": [(x, y) for (x, y), k in cells.items() if k == "T" and near(x, y, ".")],
            "grass": [(x, y) for (x, y), k in cells.items() if k == "." and not near(x, y, "B#T~", 2)],
            "lane": [c for c, k in cells.items() if k == "#"],
            "field": [c for c, k in cells.items() if k == "f"],
            "bank": [(x, y) for (x, y), k in cells.items() if k == "." and near(x, y, "~")],
            "pond": by_pond,
            "air": list(cells),
            "sky": [(-6, y) for y in range(6, 34)],
        }
    return m.haunts


def stir(village):
    """Called every three minutes: creatures arrive, wander about, and slip away again."""
    rng, now = village.rng, village.minute
    if now % 60 == 0:
        for key, (_, _, _, haunt, most, chance, _, _) in CREATURES.items():
            if about_now(village, key) and rng.random() < chance and not any(w["kind"] == key for w in village.wild):
                places = _haunts(village)[haunt]
                if not places:
                    continue
                home = rng.choice(places)
                for _ in range(rng.randint(1, most)):
                    x, y = home if haunt != "air" else rng.choice(places)
                    village.wild.append(dict(id=village.new_id("creature"), kind=key, x=x, y=y,
                                             until=now + rng.randint(50, 170)))
    people = [(p.x, p.y) for p in village.living() if not p.place or village.map.places[p.place]["outdoors"]] if village.wild else []
    staying = []
    for w in village.wild:
        if now >= w["until"] or w["x"] > 84 or (now % 30 == 0 and not about_now(village, w["kind"])):
            continue
        _wander(village, w, people)
        staying.append(w)
    village.wild = staying
    if now % 15 == 0:
        _be_noticed(village)


def _wander(village, w, people):
    rng, kind = village.rng, w["kind"]
    if kind == "geese":
        w["x"] += 5
        return
    if kind == "heron" and rng.random() < 0.95:
        return
    reach = 6 if kind in ("swallow", "bat") else 3 if kind in AIRBORNE else 1
    if kind == "kingfisher":
        w["x"], w["y"] = rng.choice(_haunts(village)["bank"]) if rng.random() < 0.1 else (w["x"], w["y"])
        return
    x, y = w["x"] + rng.randint(-reach, reach), w["y"] + rng.randint(-reach, reach)
    if kind not in AIRBORNE:
        # Keep out of the way of people, and stay on familiar ground.
        if village.map.get(x, y) not in tuple(GROUND[CREATURES[kind][3]]):
            return
        wx, wy, fright = w["x"], w["y"], 0
        for px, py in people:
            if -6 < px - wx < 6 and -6 < py - wy < 6:
                fright += (abs(px - x) + abs(py - y) < 4) - (abs(px - wx) + abs(py - wy) < 4)
        if fright > 0:
            return
    if village.map.get(x, y) is not None:
        w["x"], w["y"] = x, y


def _be_noticed(village):
    """Anybody out of doors and close by might look up."""
    if not village.wild:
        return
    rng, today = village.rng, village.today()
    outside = [p for p in village.living() if (not p.place or village.map.places[p.place]["outdoors"]) and p.age(today) > 4]
    for w in village.wild:
        name, months = CREATURES[w["kind"]][:2]
        for p in outside:
            if abs(p.x - w["x"]) + abs(p.y - w["y"]) > (9 if w["kind"] in AIRBORNE else 5):
                continue
            if rng.random() > (0.5 if p.hobby == "birdwatching" else 0.1):
                continue
            p.mood += 2
            before = village.seen.get(w["kind"])
            village.nature.append([village.minute, w["kind"], p.id])
            village.seen[w["kind"]] = [today.year, village.minute]
            if w["kind"] == "stag":
                village.tell(f"{p.name} saw something white in the wood, and does not wish to discuss it.", "nature", 7, [p])
            elif len(months) < 12 and w["kind"] != "geese" and today.month - months[0] in (0, 1) and (not before or before[0] != today.year):
                village.tell(f"{p.name} saw the first {name.split(' ', 1)[1]} of the year.", "nature", 4, [p])
            elif w["kind"] in ("kingfisher", "deer", "owl", "geese") and (not before or village.minute - before[1] > 40 * 1440):
                village.tell(words.TWITCHING[village.minute // 10 % len(words.TWITCHING)].format(a=p.name, first=p.first, it=name), "nature", 4, [p])
            break
    del village.nature[:-200]


def notes(village, since):
    """A paragraph or two for the Gazette."""
    week = [n for n in village.nature if n[0] >= since]
    if not week:
        return ["Nothing stirred this week, or nobody looked."]
    counts = {}
    for _, kind, _ in week:
        counts[kind] = counts.get(kind, 0) + 1
    listed = ", ".join(f"{CREATURES[k][0].split(' ', 1)[1]} ({n})" for k, n in sorted(counts.items(), key=lambda c: -c[1]) if k != "stag")
    lines = [f"Reported to us this week: {listed}."] if listed else []
    watchers = [i for _, _, i in week]
    keenest = max(sorted(set(watchers)), key=watchers.count)
    lines.append(f"Sharpest eyes: {village.people[keenest].name}.")
    return lines


def last_seen(village, key):
    """When somebody last saw one of these, and who it was. The stag doesn't count, because they won't admit to it."""
    if key == "stag":
        return None
    return next(((minute, village.people[who]) for minute, kind, who in reversed(village.nature) if kind == key and who in village.people and village.people[who].alive and not village.people[who].left), None)


def keenest(village, since):
    """Whoever has noticed the most."""
    watchers = [who for minute, _, who in village.nature if minute >= since and who in village.people and village.people[who].alive and not village.people[who].left]
    return village.people[max(sorted(set(watchers)), key=watchers.count)] if watchers else None


def spot(village, creature_id):
    """You have clicked on something with a pulse. Write it down."""
    found = next((w for w in village.wild if w["id"] == creature_id), None)
    if not found:
        return None
    new = found["kind"] not in village.notebook
    if new:
        village.notebook[found["kind"]] = village.minute
    return dict(kind=found["kind"], name=CREATURES[found["kind"]][0], new=new)
