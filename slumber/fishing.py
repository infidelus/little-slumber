"""
Fishing from the bridge.

Choose some bait, cast, and wait. When the float goes right under, pull. What
takes the bait depends on the time of year, the time of day, the weather and
what you have put on the hook. Not all of it is fish. The river has been
collecting things for years, and most of them belong to somebody.
"""
import random
import time

from . import words

DAY = 1440
WINDOW = 2.5                   # seconds in which to pull, once the float has gone under
GRACE = 0.6                    # and a little extra, because browsers dawdle
WET = ("drizzle", "rain", "storm")
dice = random.Random()         # the river's own, so that fishing changes nothing else in the village


def current(village):
    """The record book. The villagers have been filling it in since long before you came."""
    if village.angling is None:
        rng = random.Random(f"fishing {village.seed}")
        adults = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you]
        keen = [p for p in adults if p.hobby == "fishing"] or adults
        records = {}
        for kind, fish in words.FISH.items():
            if kind != "bishop" and keen:
                low, high = fish["ounces"]
                who, year = rng.choice(keen), village.start.year - rng.randint(1, 9)
                records[kind] = dict(who=who.id, name=who.name, ounces=round(low + (high - low) * rng.uniform(0.55, 0.85), 1), year=year)
        village.angling = dict(book={}, records=records, found=[], told=-1, casts=0)
    return village.angling


def in_words(ounces):
    pounds, over = divmod(round(ounces), 16)
    if ounces < 1:
        return "under an ounce"
    return " ".join(([f"{pounds} lb"] if pounds else []) + ([f"{over} oz"] if over or not pounds else []))


def chances(village, bait):
    """How likely everything in the river is to take an interest at the moment."""
    now, month, wet = village.minute % DAY / 60, village.today().month, village.sky() in WET
    dim = village.is_dark() or now < 8 or now > 18
    found = {}
    for kind, fish in words.FISH.items():
        odds = fish["common"] * (2.5 if bait in fish["bait"] else 0.5)
        odds *= 1 if month in fish["months"] else 0.15
        odds *= 1.8 if dim == fish["dim"] else 0.7
        found[kind] = odds * (1.4 if wet and fish["wet"] else 1)
    for thing in words.RIVERBED:
        found[thing] = 0.35
    return found


# What somebody who knew about it would say, for each of them. It's worth listening to.
TIPS = {
    "minnow": "It’s all minnows today. You want maggots, and a small frying pan.", "roach": "There’s roach about. Bread does it. It always has.", "perch": "It’s perch weather, this. Put a worm on.",
    "chub": "That’s chub, sulking under the bank. They’ll do anything for cheese.", "grayling": "Can you smell thyme? That’s grayling. Try them with maggots.", "trout": "Something’s rising. That’s trout, and they’ll be wanting a worm.",
    "bream": "There’s a tea tray going round down there, and it’s not a tea tray. Bread, for bream.", "eel": "It’s an eel sort of evening. Put a worm on, and don’t wear anything nice.",
    "barbel": "You see that one with the moustache? It likes cheese.", "bishop": "Don’t lean over. There’s something down there, and it’s longer than you are. My grandad said cheese.",
}
SHADOWS = 4                    # how many of them you can make out from up here


def about(village):
    """Whichever fish are most likely to be there at the moment, whatever's on the hook. The Bishop only ever comes up when it suits him."""
    odds, month = chances(village, None), village.today().month
    order = sorted((k for k in words.FISH if k != "bishop"), key=lambda k: -odds[k])[:SHADOWS]
    return order + (["bishop"] if month in words.FISH["bishop"]["months"] and (village.is_dark() or village.minute % DAY >= 18 * 60) else [])


def tip(village):
    """What to try, from whoever's leaning on the bridge, or else in a note from somebody who usually is."""
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if village.is_adult(p) and not (p.guest or p.you or p.visiting)]
    here = [p for p in folk if p.place == "bridge" and p.activity != "asleep"]
    keen = [p for p in folk if p.hobby == "fishing"]
    if not here and not keen:
        return None
    who = next((p for p in here if p in keen), here[0]) if here else keen[village.minute // DAY % len(keen)]
    seen, book = about(village), current(village)["book"]
    fish = "bishop" if "bishop" in seen and "bishop" not in book else next((k for k in seen if k not in book), seen[0])
    return dict(id=who.id, first=who.first, name=who.name, here=bool(here), says=TIPS[fish])


def cast(village, bait):
    if bait not in words.BAIT:
        raise ValueError("the shop does not sell that")
    book, odds = current(village), chances(village, bait)
    book["casts"] += 1
    kind = dice.choices(list(odds), list(odds.values()))[0]
    ounces = 0
    if kind in words.FISH:
        low, high = words.FISH[kind]["ounces"]
        ounces = round(low + (high - low) * dice.betavariate(1.6, 3.2), 1)
    wait = dice.uniform(3, 9)
    # Now and then something has a nibble first. That is not the moment.
    nibbles = sorted(round(dice.uniform(1, wait - 1), 2) for _ in range(dice.choice([0, 1, 1, 2])))
    village.line = dict(kind=kind, ounces=ounces, due=time.monotonic() + wait)
    return dict(wait=round(wait, 2), window=WINDOW, nibbles=nibbles)


def pull(village):
    """You have pulled. Too soon, too late, or just right?"""
    line, village.line = village.line, None
    if not line:
        raise ValueError("there is nothing on the end of the line, including the line")
    late = time.monotonic() - line["due"]
    if late < -0.15:
        return dict(got=None, said=dice.choice(words.TOO_SOON))
    if late > WINDOW + GRACE:
        return dict(got=None, said=dice.choice(words.TOO_LATE).format(size=dice.choice(["your arm", "a dog", "the vicar", "a canoe"])))
    return _fish(village, line["kind"], line["ounces"]) if line["kind"] in words.FISH else _rubbish(village, line["kind"])


def _tell(village, text, weight, who=()):
    """The village can only take so much news about fish: once a day, unless it is important."""
    book, today = current(village), village.minute // DAY
    if weight >= 6 or book["told"] != today:
        book["told"] = today
        village.tell(text, "fishing", weight, who)


def _you(village):
    return village.people[village.you["id"]].name if village.you else "Somebody fishing from the bridge"


def _fish(village, kind, ounces):
    book, fish, weight = current(village), words.FISH[kind], in_words(ounces)
    page = book["book"].setdefault(kind, dict(n=0, best=0, first=village.minute))
    new, better = not page["n"], ounces > page["best"]
    page["n"] += 1
    page["best"] = max(page["best"], ounces)
    record = book["records"].get(kind)
    said = f"{fish['name'][0].upper() + fish['name'][1:]}, {weight}. {fish['about']}"
    if kind == "bishop":
        said = f"It is the Bishop. {weight[0].upper() + weight[1:]}. You looked at each other for some time, and then you put him back."
        _tell(village, f"{_you(village)} has caught the Bishop, a pike of {weight} whom nobody under sixty believed in. He was put back, and is understood to be furious.", 8)
    elif not record or ounces > record["ounces"]:
        old = village.people.get(record["who"]) if record and record["who"] else None
        book["records"][kind] = dict(who="", name="You", ounces=ounces, year=village.today().year)
        said += " It is a village record."
        if old and old.alive:
            said += f" {old.name} held the last one, and has been told."
            _tell(village, f"{_you(village)} has caught {fish['name']} of {weight}, and broken {old.name}\u2019s record. {old.first} says that {old.they} had wet scales.", 6, [old])
            old.mood -= 6
            if village.you:
                village.recall(old, village.people[village.you["id"]], -8, f"{village.people[village.you['id']].first} broke {old.first}\u2019s fishing record")
    elif new:
        said += " It is your first."
        _tell(village, f"{_you(village)} caught {fish['name']}, and has been showing people how big it was, with both hands.", 3)
    elif better:
        said += " It is your best yet."
    return dict(got=kind, fish=True, weight=weight, size=round(ounces / fish["ounces"][1], 2), said=said)


def _rubbish(village, thing):
    """Nearly everything in the river used to be somebody's."""
    book, item = current(village), words.RIVERBED[thing]
    adults = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you]
    if thing not in book["found"]:
        book["found"].append(thing)
    if not adults:
        return dict(got=thing, fish=False, said=f"{item['name'][0].upper() + item['name'][1:]}.")
    owner = dice.choice(adults)
    owner.mood += 5
    said = item["said"].format(name=owner.name, first=owner.first)
    if village.you:
        village.recall(owner, village.people[village.you["id"]], 6, f"{village.people[village.you['id']].first} got {item['name']} out of the river for {owner.first}")
    _tell(village, f"{_you(village)} pulled {item['name']} out of the river. {said}", 4, [owner])
    return dict(got=thing, fish=False, said=f"{item['name'][0].upper() + item['name'][1:]}. {said}")


def board(village):
    book = current(village)
    month = village.today().month
    pages = []
    for kind, fish in words.FISH.items():
        mine, record = book["book"].get(kind), book["records"].get(kind)
        pages.append(dict(kind=kind, name=fish["short"] if mine or kind != "bishop" else "?", caught=mine["n"] if mine else 0, best=in_words(mine["best"]) if mine else "",
                          season=month in fish["months"], record=dict(name=record["name"], who=record["who"] if record["who"] in village.people else "", weight=in_words(record["ounces"]), year=record["year"]) if record else None,
                          hint=fish["hint"]))
    return dict(bait=[dict(key=k, name=n) for k, n in words.BAIT.items()], pages=pages, casts=book["casts"], dark=village.is_dark(),
                about=about(village), tip=tip(village), bed=[dict(key=t, name=item["name"]) if t in book["found"] else None for t, item in words.RIVERBED.items()])
