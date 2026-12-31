"""
The Review of the Year: a running tally, turned into a page on New Year's Day.

Nothing in it is invented. Everything is counted as it happens, an hour at a
time, and the prizes go to whoever really did spend the most hours at the pond.
"""
import re

from . import gossip

DAY = 1440
KEPT = 12                      # how many old reviews to keep
WORTH_KNOWING = 6              # how much something has to matter before it gets a gold stitch in the blanket
MOST = 40                      # how many of each sort of thing to remember the words of
OLD = 12                       # and how many of them once the year is over
NEAR = 5                       # squares, from a front door, before it might as well have been on the road
LABEL = 125                    # letters, about what happened that day

# place: (the prize, what it was for). Nobody can win a prize for being at work.
PRIZES = {
    "pub": ("The Pewter Tankard", "at the pub, purely for the conversation"), "pond": ("The Golden Duck", "at the duck pond"),
    "allotments": ("The Muddy Boot", "at the allotments"), "church": ("The Hassock", "in church, not all of them awake"),
    "wood": ("The Bent Twig", "in the wood"), "shop": ("The String Bag", "in the shop, choosing"), "bridge": ("The Leaning Elbow", "on the bridge, looking at the river"),
    "churchyard": ("The Quiet Word", "in the churchyard, reading"),
}
COUNTED = {"birth": ("baby", "babies"), "arrival": ("arrival", "arrivals"), "departure": ("departure", "departures"), "farewell": ("sad farewell", "sad farewells"),
           "feud": ("falling out", "fallings out"), "friendship": ("friendship made or mended", "friendships made or mended"), "incident": ("mishap", "mishaps"),
           "gossip": ("awkward conversation", "awkward conversations")}


def blank(village):
    return dict(year=village.today().year, since=village.minute, counts={}, names={}, hours={}, hot=None, cold=None, wet=0, snow=0, days=0, tale=None, rows=[], lines={}, spots={}, places={}, whose={})


def _whereabouts(village, p):
    """The place that somebody's in, or next to."""
    if p.place in village.map.places:
        return p.place
    far, key = min((abs(place["door"][0] - p.x) + abs(place["door"][1] - p.y), key) for key, place in village.map.places.items())
    return key if far <= NEAR else "road"


def note(village, kind, who, text=""):
    """Called whenever anything is written in the village chronicle."""
    year = village.year
    year["counts"][kind] = year["counts"].get(kind, 0) + 1
    for person in who:
        year["names"][person.id] = year["names"].get(person.id, 0) + 1
    if kind in COUNTED:
        _pin(village, kind, who, text)


def _pin(village, kind, who, text):
    """Where it happened, for the map, and whose fault it was."""
    year, p = village.year, next((p for p in who if p.alive), None)
    x, y = (p.x, p.y) if p else (-1, -1)
    lines = year.setdefault("lines", {}).setdefault(kind, [])
    lines.append([village.minute, _short(text), x, y])
    del lines[:-MOST]
    if p:
        year.setdefault("spots", {}).setdefault(kind, []).extend((x, y))
        places, whose = year.setdefault("places", {}).setdefault(kind, {}), year.setdefault("whose", {}).setdefault(kind, {})
        place = _whereabouts(village, p)
        places[place] = places.get(place, 0) + 1
        whose[p.id] = whose.get(p.id, 0) + 1


def _pinned(village, kind, lines):
    """Everything of one sort that there is to say about the year. A village from before there was a map only knows what was said."""
    year = village.year
    lines = lines or [[l["t"], _short(l["text"]), -1, -1] for l in village.chronicle if l["kind"] == kind and l["t"] >= year["since"]][-MOST:]
    places, whose = year.get("places", {}).get(kind, {}), year.get("whose", {}).get(kind, {})
    place = max(places, key=lambda k: (places[k], k), default=None)
    who = max((i for i in whose if i in village.people), key=lambda i: (whose[i], i), default=None)
    return dict(lines=[[f"{village.date_of(t).day} {village.date_of(t):%B}", text, x, y] for t, text, x, y in lines], spots=year.get("spots", {}).get(kind, []),
                place=[village.place_name(place) if place != "road" else "the road", places[place]] if place and places[place] > 1 else None,
                who=[who, village.people[who].name, whose[who]] if who and whose[who] > 1 else None)


def watch(village):
    """Once an hour, look round to see who is where."""
    from .people import JOBS
    hours = village.year["hours"]
    for p in village.people.values():
        if p.alive and not p.guest and p.place in PRIZES and p.activity not in ("at work", "asleep") and not (p.job and JOBS[p.job][1] == p.place):
            there = hours.setdefault(p.place, {})
            there[p.id] = there.get(p.id, 0) + 1


def new_day(village):
    year, sky, yesterday = village.year, village.almanac_log[-1], village.date_of(village.minute - 1)
    year["days"] += 1
    when = f"{yesterday.day} {yesterday:%B}"
    if not year["hot"] or sky["temp"] > year["hot"][0]:
        year["hot"] = [sky["temp"], when]
    if not year["cold"] or sky["temp"] < year["cold"][0]:
        year["cold"] = [sky["temp"], when]
    skies = {sky["am"], sky["pm"]}
    year["wet"] += bool(skies & {"rain", "storm", "drizzle"})
    year["snow"] += "snow" in skies
    year.setdefault("rows", []).append(_row(village, sky, yesterday, skies))
    for story in village.stories:
        top = gossip.wildest(story)
        wrong = gossip.how_wrong(story["versions"][top])
        if wrong and not story.get("invented") and (not year["tale"] or wrong > year["tale"]["wrong"]):
            year["tale"] = dict(wrong=wrong, truth=gossip.wording(village.people, story["versions"][0]), told=gossip.wording(village.people, story["versions"][top]))
    if village.today().year != year["year"]:
        # Too little to say about a village that was only founded last week.
        if year["days"] >= 7:
            done = review(village)
            for figure in done["figures"]:
                figure["lines"] = figure["lines"][-OLD:]
            village.annuals.append(done)
            del village.annuals[:-KEPT]
            village.tell(f"The Review of the Year {year['year']} is out. Several people have turned straight to the back to look for themselves.", "annual", 7)
        village.year = blank(village)
        adults = [p for p in village.living() if village.is_adult(p) and not p.guest]
        star = village.rng.choice(adults)
        village.tell(f"It is {village.year['year']}. {star.name} was in charge of the fireworks on the green, and most of them went upwards. Happy New Year.", "event", 6, [star])


def _short(text):
    """As many whole sentences as will go on a label."""
    said = ""
    for sentence in re.split(r"(?<=[.!?”]) (?=[A-Z“0-9])", text):
        if said and len(said) + len(sentence) > LABEL:
            break
        said = f"{said} {sentence}".strip()
    return said


def _row(village, sky, day, skies):
    """One row of the weather blanket: which day of the year it was, how warm, what fell out of the sky, and the most important thing that happened."""
    since, best = village.minute - DAY, None
    for line in reversed(village.chronicle):
        if line["t"] < since:
            break
        if line["t"] < village.minute and line["weight"] >= WORTH_KNOWING and line["kind"] != "annual" and (not best or line["weight"] >= best["weight"]):
            best = line
    fell = "s" if "snow" in skies else "r" if skies & {"rain", "storm", "drizzle"} else "f" if "fog" in skies else ""
    return [day.timetuple().tm_yday, sky["temp"], fell, _short(best["text"]) if best else ""]


def blankets(village):
    """Every year that somebody has knitted, with the one that isn't finished first. Villages from before there was a blanket haven't got the old ones."""
    years = [dict(year=one["year"], rows=[dict(n=n, t=temp, sky=fell, head=head) for n, temp, fell, head in one.get("rows") or []]) for one in (village.year, *village.annuals[::-1])]
    knitter = min((p for p in village.living() if p.hobby == "knitting" and village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: (p.born, p.id), default=None)
    return dict(years=[one for n, one in enumerate(years) if one["rows"] or not n], knitter=dict(id=knitter.id, name=knitter.name) if knitter else None)


def review(village):
    """The year as it stands, in words."""
    year, people = village.year, village.people
    first, last = village.date_of(year["since"]), village.date_of(max(year["since"], village.minute - 1))
    if last.year != year["year"]:
        last = last.replace(year=year["year"], month=12, day=31)

    def top(table):
        return sorted(((n, people[i]) for i, n in table.items() if i in people), key=lambda x: (-x[0], x[1].name))

    lines = year.get("lines", {})
    figures = [dict(n=year["counts"][kind], what=words[year["counts"][kind] != 1], kind=kind, **_pinned(village, kind, lines.get(kind))) for kind, words in COUNTED.items() if year["counts"].get(kind)]
    # A wedding goes in the register, but so do engagements and umbrellas, so weddings are counted from there.
    weddings = [l for l in village.annals if l["t"] >= year["since"] and l["kind"] == "romance" and "married today" in l["text"]]
    if weddings:
        figures.insert(0, dict(n=len(weddings), what="wedding" if len(weddings) == 1 else "weddings", kind="wedding", lines=[[f"{village.date_of(l['t']).day} {village.date_of(l['t']):%B}", _short(l["text"]), -1, -1] for l in weddings], spots=[], place=None, who=None))
    prizes, taken = [], set()
    for place, (prize, reason) in PRIZES.items():
        # One prize each, or the same three people would have the lot.
        winner = next(((n, p) for n, p in top(year["hours"].get(place, {})) if p.id not in taken and n >= 2), None)
        if winner:
            taken.add(winner[1].id)
            prizes.append(dict(prize=prize, id=winner[1].id, name=winner[1].name, text=f"for {winner[0]} hours {reason}"))
    pairs = {}
    for key, bond in village.bonds.items():
        a, b = (people[i] for i in key.split("|"))
        if bond["since"] >= year["since"] and a.alive and b.alive:
            pairs.setdefault(bond["kind"], []).append((abs(a.relations.get(b.id, 0) + b.relations.get(a.id, 0)), f"{a.name} and {b.name}", bond.get("cause") or ""))
    friends, feud = (max(pairs[kind]) if kind in pairs else None for kind in ("friends", "feud"))
    honours = []
    if village.plots:
        for c in village.plots["honours"]["champions"]:
            season, grown = c["contest"].split()
            if int(grown) + (season == "winter") == year["year"]:
                honours.append(f"{c['name']} grew the heaviest {c['veg']}, at {c['weight']}.")
    if village.show and village.show["done"] and village.show["year"] == year["year"]:
        honours.append(f"{village.show['play']} got {village.show['marks']} out of five, in biscuits. {village.show['review']}")
    honours += [l["text"] for l in village.annals if l["t"] >= year["since"] and l["kind"] == "sport"][-3:]
    talked = [dict(id=p.id, name=p.name, n=n) for n, p in top(year["names"])[:3]]
    return dict(year=year["year"], days=year["days"], since=f"{first.day} {first:%B}", until=f"{last.day} {last:%B}", figures=figures, prizes=prizes, talked=talked,
                friends=friends and dict(names=friends[1], cause=friends[2]), feud=feud and dict(names=feud[1], cause=feud[2]), tale=year["tale"], honours=honours,
                hot=year["hot"], cold=year["cold"], wet=year["wet"], snow=year["snow"], people=len(village.living()), rows=year.get("rows") or [])


def shelf(village):
    """This year so far, and every review that has been published."""
    return dict(now=review(village), old=village.annuals[::-1])
