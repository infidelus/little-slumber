"""
The Review of the Year: a running tally, turned into a page on New Year's Day.

Nothing in it is invented. Everything is counted as it happens, an hour at a
time, and the prizes go to whoever really did spend the most hours at the pond.
"""
from . import gossip

DAY = 1440
KEPT = 12                      # how many old reviews to keep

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
    return dict(year=village.today().year, since=village.minute, counts={}, names={}, hours={}, hot=None, cold=None, wet=0, snow=0, days=0, tale=None)


def note(village, kind, who):
    """Called whenever anything is written in the village chronicle."""
    year = village.year
    year["counts"][kind] = year["counts"].get(kind, 0) + 1
    for person in who:
        year["names"][person.id] = year["names"].get(person.id, 0) + 1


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
    for story in village.stories:
        top = gossip.wildest(story)
        wrong = gossip.how_wrong(story["versions"][top])
        if wrong and not story.get("invented") and (not year["tale"] or wrong > year["tale"]["wrong"]):
            year["tale"] = dict(wrong=wrong, truth=gossip.wording(village.people, story["versions"][0]), told=gossip.wording(village.people, story["versions"][top]))
    if village.today().year != year["year"]:
        # Too little to say about a village that was only founded last week.
        if year["days"] >= 7:
            village.annuals.append(review(village))
            del village.annuals[:-KEPT]
            village.tell(f"The Review of the Year {year['year']} is out. Several people have turned straight to the back to look for themselves.", "annual", 7)
        village.year = blank(village)
        adults = [p for p in village.living() if village.is_adult(p) and not p.guest]
        star = village.rng.choice(adults)
        village.tell(f"It is {village.year['year']}. {star.name} was in charge of the fireworks on the green, and most of them went upwards. Happy New Year.", "event", 6, [star])


def review(village):
    """The year as it stands, in words."""
    year, people = village.year, village.people
    first, last = village.date_of(year["since"]), village.date_of(max(year["since"], village.minute - 1))
    if last.year != year["year"]:
        last = last.replace(year=year["year"], month=12, day=31)

    def top(table):
        return sorted(((n, people[i]) for i, n in table.items() if i in people), key=lambda x: (-x[0], x[1].name))

    figures = [dict(n=year["counts"][kind], what=words[year["counts"][kind] != 1]) for kind, words in COUNTED.items() if year["counts"].get(kind)]
    # A wedding goes in the register, but so do engagements and umbrellas, so weddings are counted from there.
    weddings = [l["text"] for l in village.annals if l["t"] >= year["since"] and l["kind"] == "romance" and "married today" in l["text"]]
    if weddings:
        figures.insert(0, dict(n=len(weddings), what="wedding" if len(weddings) == 1 else "weddings"))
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
                hot=year["hot"], cold=year["cold"], wet=year["wet"], snow=year["snow"], people=len(village.living()))


def shelf(village):
    """This year so far, and every review that has been published."""
    return dict(now=review(village), old=village.annuals[::-1])
