"""
A bench of your own, with a plaque on it. You may put up three.

You choose where it goes, what sort it is, and what it says. After that it belongs to everybody.
When it's fine, people with nothing to do will walk there and sit on it, for real, and some of them
will come back. Now and then two people find that they're on the same one. Whether they're friends
or not, that tends to help.
"""
import random

from .villagesign import SPELLING

DAY = 1440
MOST, LONGEST, KEEPS = 3, 60, 10
# Where it could go: what it's near, how far off to start looking for some grass, what it's called, and what you can see.
SPOTS = {
    "pond": ("pond", (0, -5), "by the pond", "You can see the ducks, and they can see your sandwich."),
    "river": ("bridge", (-3, 5), "by the river", "There’s nothing to look at but water. People can look at it for hours."),
    "wood": ("wood", (8, 1), "at the edge of the wood", "It’s in the shade, and something always rustles."),
    "churchyard": ("churchyard", (12, 3), "behind the church", "It’s very quiet, considering how many people there are."),
    "allotments": ("allotments", (-1, 6), "at the end of the allotments", "You can watch other people digging. There’s nothing like it."),
    "field": ("field", (-5, -4), "above Far Field", "It’s a long walk, and it’s worth it. There’s a view of the whole village."),
    "top": ("green", (-3, -24), "at the top of the lane", "The sun gets there first. So does the wind."),
    "south": ("green", (4, 17), "at the quiet end", "Hardly anybody goes down there. That’s what it’s for."),
}
SHAPES = {"plank": "A plank on two blocks", "slats": "Slats, with a back to it", "iron": "Curly iron ends", "log": "Half a tree"}
PAINTS = {"wood": "Left as it is", "green": "Park green", "blue": "Boat blue", "red": "Postbox red", "yellow": "Custard", "white": "White, for now", "black": "Black", "pink": "Seaside pink"}
IDEAS = ["For anybody who’s tired", "She said that she’d only be a minute", "He hated it here, and came every day", "Sit down. It’ll still be there", "For Biscuit, who wasn’t allowed on it", "In memory of a very good sandwich",
         "Reserved for people who aren’t sure", "This bench is not dedicated to Kenneth", "Shove up", "You’ve walked far enough", "Best seen from here", "For the two of them"]
ALONE = {
    "chatty": ["told a duck about the bins", "talked to the plaque, and says that it’s a good listener"], "nosy": ["could see right into three gardens", "wrote something down, looked round, and crossed it out"],
    "kind": ["brushed the leaves off it, for the next person", "left half a flapjack on it for whoever wanted one"], "grumpy": ["said that it was hard, and stayed for an hour", "came to complain about it, and forgot"],
    "shy": ["had it all to themselves, and smiled at nobody in particular", "read a book, or held one, anyway"], "proud": ["sat right in the middle of it", "sat as if somebody was painting a picture"],
    "dreamy": ["watched one cloud all the way across", "forgot to go home for lunch"], "tidy": ["polished the plaque with a sleeve", "straightened it. It was straight before"],
    "daring": ["stood on it, to see better", "jumped over the back of it, nearly"], "honest": ["says that it’s a good bench, but the plaque’s a bit much", "says that the view’s all right, for a view"],
    "early": ["had seen the sun come up from it, and told everybody", "was there before the dew had gone, and has a wet coat"], "nightowl": ["had a sleep on it", "yawned, and set off everybody who walked past"]}
FRIENDS = ["{a} and {b} sat on it together, and put the world to rights", "{a} saved a place for {b}, with a hat", "{a} and {b} shared a flask, and didn’t say much. They didn’t need to", "{a} and {b} laughed so hard that a heron left"]
NODDING = ["{a} said “Is anybody sitting here?”, and {b} moved up", "{a} and {b} talked about the weather until there wasn’t any left", "{a} read the plaque out loud, and {b} said “I know. I’ve been wondering too”", "{a} and {b} found out that they both can’t stand coleslaw"]
THAWED = ["{a} and {b} sat at either end of it, not speaking. Then one of them had a toffee, and there were two in the bag", "{a} and {b} both pretended to be reading the plaque. It’s only a short plaque. In the end they had to talk"]
FROSTY = ["{a} and {b} sat at either end of it, and looked in different directions", "{a} sat down, saw that it was {b}, and stayed there, so as not to be the one who moved"]
WHERE = {}                                      # worked out once for each map


def _spots(village):
    """Some grass, near enough to where we'd like it, that people can get to, with nothing in the way on either side."""
    world = village.map
    if village.seed not in WHERE:
        reachable, found = world.directions_to(world.places["pub"]["door"]), {}
        for key, (place, (across, down), _, _) in SPOTS.items():
            x0, y0 = world.places[place]["x"] + across, world.places[place]["y"] + down
            grass = [(x, y) for x in range(2, len(world.grid[0]) - 2) for y in range(2, len(world.grid) - 2)
                     if (x, y) in reachable and (x, y) not in found.values() and all(world.get(x + a, y + b) in ("." if place != "pond" else ".g") for a in (-1, 0, 1) for b in (-1, 0, 1))]
            found[key] = min(grass, key=lambda c: ((c[0] - x0) ** 2 + (c[1] - y0) ** 2, c))
        WHERE.clear()
        WHERE[village.seed] = found
    return WHERE[village.seed]


def _doing(spot):
    return f"sitting on the new bench {SPOTS[spot][2]}"


def _all(village):
    return village.benches or []


def _tidy(design):
    if type(design) is not dict:
        raise ValueError("that isn’t a bench")
    found = {}
    for part, choices in (("spot", SPOTS), ("shape", SHAPES), ("paint", PAINTS)):
        if type(design.get(part)) is not str or design[part] not in choices:
            raise ValueError("they don’t make them like that")
        found[part] = design[part]
    said = design.get("words")
    if type(said) is not str or len(said) > LONGEST * 3:
        raise ValueError("that’s too long to go on a plaque")
    said = " ".join(said.split())
    if len(said) > LONGEST:
        raise ValueError("that’s too long to go on a plaque")
    if not said:
        raise ValueError("it has to say something, or it’s only a bench")
    if not all(letter.isalnum() or letter in SPELLING for letter in said):
        raise ValueError("the engraver can’t do one of those letters")
    return dict(found, words=said)


def put(village, design):
    """Put one up; or, if there's one there already, change it, and everybody who's sat on it is still remembered."""
    design, benches = _tidy(design), _all(village)
    old = next((b for b in benches if b["spot"] == design["spot"]), None)
    if old:
        if all(old[k] == design[k] for k in design):
            raise ValueError("that’s just how it is now")
        village.benches = [dict(b, **design) if b is old else b for b in benches]
        return "It’s been done. There’s a sign on it that says WET PAINT, and a handprint."
    if len(benches) >= MOST:
        raise ValueError("three’s as many as the parish council will allow. You could take one of them away")
    village.benches = benches + [dict(design, since=village.minute, on=[], sat=0, log=[], often={})]
    where = SPOTS[design["spot"]][2]
    village.tell(f"There’s a new bench {where}. The plaque says “{design['words']}”, and people have been trying to work out who it means.", "village", 4, [village.people[village.you["id"]]] if village.you else [])
    return f"It’s there now, {where}. Give people a day or two to find it."


def take_away(village, spot):
    if type(spot) is not str or not any(b["spot"] == spot for b in _all(village)):
        raise ValueError("there isn’t a bench there")
    for p in village.living():
        if p.activity == _doing(spot):
            p.until = village.minute
    village.benches = [b for b in _all(village) if b["spot"] != spot] or None
    return "Two people have carried it away. One of them was walking backwards."


# -- and then people sit on them --------------------------------------------------------------
def _heading(village, spot, but=None):
    return [q for q in village.living() if q is not but and q.activity == _doing(spot)]


def tempting(village, p):
    """Another thing for somebody to do who hasn't got anything to do. Everybody has a favourite."""
    if not village.benches or village.is_dark() or village.sky() not in ("clear", "cloud") or village.weather["temp"] < 6 or p.age(village.today()) < 5:
        return []
    found = []
    for b in village.benches:
        there = _heading(village, b["spot"], p)
        if len(there) > 1 or any(q["who"] == p.id and q["t"] // DAY == village.minute // DAY for q in b["log"]):   # once a day is plenty
            continue
        much = random.Random(f"favourite {village.seed} {p.id} {b['spot']}").choice((.1, .2, .4, 1.6))
        if there:
            liking = p.relations.get(there[0].id, 0)
            much *= 2.5 if liking > 40 else .5 if liking < -10 else 1
        found.append((much, SPOTS[b["spot"]][0], _doing(b["spot"])))
    return found


def join(village, p, doing):
    """They go to the bench itself, and not only somewhere near it."""
    spot = next((b["spot"] for b in _all(village) if doing == _doing(b["spot"])), None)
    if spot:
        if p.place:
            p.place, p.going = "", p.place
        p.spot = list(_spots(village)[spot])


def _sitting(village, b):
    """Whoever's on it now, with the one who has been there longest first."""
    here = {p.id for p in _heading(village, b["spot"]) if p.place and (p.x, p.y) == _spots(village)[b["spot"]]}
    return [i for i in b["on"] if i in here] + sorted(here - set(b["on"]))


def _fresh(lines, log, dice):
    """Something that hasn't just happened, if there is anything."""
    words = lambda line: line.replace("{a}", "").replace("{b}", "|").split("|")
    return dice.choice([t for t in lines if not any(all(w in q["text"] for w in words(t)) for q in log)] or lines)


def _together(village, a, b, dice, log):
    """Two people on one bench. It does some good, mostly."""
    liking = min(a.relations.get(b.id, 0), b.relations.get(a.id, 0))
    if liking < -10:
        thawed = dice.random() < .5
        for one, two in ((a, b), (b, a)):
            village.adjust(one, two, 14 if thawed else 1)
        return _fresh(THAWED if thawed else FROSTY, log, dice), thawed
    for one, two in ((a, b), (b, a)):
        village.adjust(one, two, 3)
    return _fresh(FRIENDS if liking > 30 else NODDING, log, dice), False


def watch(village):
    """See who has sat down since we last looked."""
    for b in _all(village):
        now = _sitting(village, b)
        for who in now:
            if who in b["on"]:
                continue
            p, dice = village.people[who], random.Random(f"bench {village.seed} {village.minute} {who}")
            others = [village.people[i] for i in now if i != who and i in b["on"]]
            b["sat"] += 1
            b["often"][who] = b["often"].get(who, 0) + 1
            p.mood += 2
            if others:
                text, news = _together(village, p, others[0], dice, b["log"])
                text = text.format(a=p.first, b=others[0].first)
                if news:
                    village.tell(f"On the bench {SPOTS[b['spot']][2]}, {text}.", "friendship", 4, [p, others[0]])
            else:
                text = f"{p.first} {_fresh([t for trait in p.traits for t in ALONE[trait]], b['log'], dice)}"
            b["log"] = ([dict(t=village.minute, who=who, text=text)] + b["log"])[:KEEPS]
        b["on"] = now


def on_the_map(village):
    return [dict(at=_spots(village)[b["spot"]], shape=b["shape"], paint=b["paint"], words=b["words"], where=SPOTS[b["spot"]][2], spot=b["spot"], look=[village.map.places[SPOTS[b["spot"]][0]][k] for k in "xy"], on=_sitting(village, b), doing=_doing(b["spot"])) for b in _all(village)]


def tally(village):
    """How many times somebody has sat on one of them, and whether that's a hundred."""
    many = sum(b["sat"] for b in _all(village))
    return many, many >= 100


def page(village):
    found = []
    for b in _all(village):
        since, most = village.date_of(b["since"]), max(((n, i) for i, n in b["often"].items() if i in village.people and village.people[i].alive), default=(0, ""), key=lambda q: q[0])
        found.append(dict(spot=b["spot"], shape=b["shape"], paint=b["paint"], words=b["words"], where=SPOTS[b["spot"]][2], since=f"{since.day} {since:%B %Y}", sat=b["sat"], on=[dict(id=i, name=village.people[i].name) for i in _sitting(village, b)],
                          most=dict(id=most[1], name=village.people[most[1]].name, times=most[0]) if most[0] > 2 else None, log=[dict(on=f"{(day := village.date_of(q['t'])):%A} {day.day} {day:%B}", text=q["text"]) for q in b["log"]]))
    return dict(benches=found, most=MOST, longest=LONGEST, spots={k: dict(where=v[2], view=v[3]) for k, v in SPOTS.items()}, shapes=SHAPES, paints=PAINTS, ideas=IDEAS)
