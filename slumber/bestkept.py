"""
The Best Kept Village competition, which is judged on the second Wednesday in June.

For nine days beforehand there are things lying about that ought not to be, and six jobs
that need somebody to do them. The things can be picked up off the map. The jobs go to
whoever you ask, and some people are a good deal better at them than others. On the last
night, the village over the hill comes and helps.

The judge walks round between ten and one o'clock, and writes down whatever can be seen
from the way. Anything that has gone by the time the judge gets there was never there.

It uses dice of its own, so that nothing else depends on it.
"""
import random
from datetime import date, timedelta

from . import words

DAY = 1440
READY = 9                      # how many days there are to get ready
STARTS, ENDS, ANSWER = 10 * 60, 13 * 60, 17 * 60
TRAIL = 24                     # how many squares back the map needs to know about, to draw the walk
SEES = 5                       # how many squares away the judge can see a crisp packet
FIRST, EACH_DAY, RIVALS = 14, 2, 5
MOST_PAST = 12
STOPS = ("shop", "pub", "church", "school", "green", "pond", "allotments", "hall")

# What there is lying about: what it is called, and what is thought when it is picked up.
MESS = {
    "crisps": ("a crisp packet", ["It is prawn cocktail. The best before date is a year that you remember quite well.", "Somebody has folded it into a very small triangle, and then dropped it."]),
    "paper": ("a page of the Gazette", ["It is the crossword. Every answer is “duck”.", "It is the page with the small advertisements. Somebody has put a ring round the trombone."]),
    "bottle": ("a ginger beer bottle", ["There is a message in it. The message is “please recycle”.", "There is a wasp in it. There was a wasp in it."]),
    "boot": ("one boot", ["It is a left one. It has been across the marsh, and did not enjoy it.", "Somebody will be hopping."]),
    "cone": ("a traffic cone", ["Nobody has dug a hole here since the drains. You look for the hole anyway.", "It has a face drawn on it. You feel a bit bad about this."]),
    "brolly": ("a broken umbrella", ["It has given up in every direction at once.", "It turns itself inside out again, as a goodbye."]),
    "sock": ("a sock", ["It has ducks on it. Somebody, somewhere, is wearing the other one, and wondering.", "It is still warm. You decide not to think about it."]),
    "balloon": ("a burst balloon", ["It says HAPPY, and then a hole.", "It says 7 TODAY. That was in March."]),
    "gnome": ("a gnome that isn’t from here", ["It is holding a small flag with somebody else’s village on it.", "It has been turned to face the church. It is not facing it respectfully."]),
    "trolley": ("a shopping trolley, in the pond", ["The nearest shop with trolleys is eleven miles away. It comes out with a duck in the child seat.", "One wheel goes the wrong way. You find out which."]),
}
LITTER = ("crisps", "paper", "bottle", "boot", "cone", "brolly", "sock", "balloon")
BOTHERS = {
    "crisps": "Last year’s report mentions crisp packets four times, and once in capitals.", "paper": "The judge has written a book about waste paper. It is a long one.", "bottle": "The judge once sat on a bottle, and has never let it go.",
    "boot": "The judge says that a single boot is the saddest thing in the world.", "cone": "The judge used to work for the council, and can’t look at a traffic cone.", "brolly": "The judge is said to take broken umbrellas personally.",
    "sock": "The judge marked another village down to last, over a sock.", "balloon": "The judge does not care for balloons, or for the sort of people who have them.",
}

# What needs doing: how it is put, the hobbies and traits that help, the traits that don't, and how it turns out, from best to worst. The last is if nobody did it.
JOBS = {
    "bench": ("Paint the bench on the green", ("painting", "model trains"), ("tidy",), ("daring", "dreamy"),
              ["{a} painted the bench, and did the underneath as well.", "{a} painted the bench. It has a WET PAINT sign on it, painted.", "{a} painted the bench, and then sat on it, to see.", "The bench has more moss on it than bench."]),
    "hedge": ("Clip the hedge by the church", ("vegetables", "birdwatching"), ("early", "tidy"), ("proud", "nightowl"),
              ["{a} clipped the hedge so straight that people have been setting clocks by it.", "{a} clipped the hedge, and most of it is the same height.", "{a} clipped the hedge into the shape of {a}. It is not a good likeness.", "The hedge has reached the notice about the hedge."]),
    "pond": ("Get the weed out of the pond", ("fishing", "metal detecting"), ("daring",), ("shy", "grumpy"),
             ["{a} cleared the pond, and the ducks can see one another for the first time.", "{a} got most of the weed out, and one duck, which was put back.", "{a} fell in, and came out wearing the weed.", "Something in the pond has begun to hum."]),
    "baskets": ("See to the hanging baskets", ("baking", "knitting"), ("kind", "early"), ("dreamy", "chatty"),
                ["{a} has got the baskets so full of flowers that the shop has a bee queue.", "{a} watered the baskets, and a postman.", "{a} talked to the baskets every day, and forgot to water them.", "There is one hanging basket, and it has a pigeon in it."]),
    "sign": ("Straighten the village sign, and clean it", ("bell-ringing", "poetry", "darts"), ("honest", "tidy"), ("daring", "nosy"),
             ["{a} cleaned the sign, and it turns out that there is a pig on it.", "{a} straightened the sign. It now leans the other way, but less.", "{a} took the sign down to clean it, and it is still in the bath.", "The sign says {village}, if you put your head on one side."]),
    "guide": ("Show the judge round", ("cribbage", "bell-ringing"), ("kind", "chatty"), ("grumpy", "honest", "shy"),
              ["{a} showed the judge round, and they have promised to write to each other.", "{a} showed the judge round, and only mentioned the drains once.", "{a} showed the judge round the drains.", "Nobody met the judge, who was barked at."]),
}
TITLES = ["Mrs Clementine Prout", "Major Basil Wetherby-Stokes", "Miss Hermione Flagg", "Mr Osbert Tring", "Dame Winifred Latch", "Canon Peregrine Moss", "Mrs Ottoline Spratt", "Mr Lionel Furbelow"]
PASSED = ["The judge has written “very nice” and underlined “very”.", "The judge is looking at a wall. It is a good wall.", "The judge has tried a gate, twice, and written down that it shuts.", "The judge has counted the ducks, and seems content.", "The judge has smelled a rose. The rose was thorough about it."]
NUMBER = ["", "first", "second", "third", "fourth", "fifth"]


# -- when it is ----------------------------------------------------------------------------
def judging(year):
    """The second Wednesday in June."""
    first = date(year, 6, 1)
    return first + timedelta(days=(2 - first.weekday()) % 7 + 7)


def _dice(village, what):
    return random.Random(f"best kept {village.seed} {what}")


def current(village):
    """This year's, from the morning that the letter comes until the day after the answer. Looking changes nothing."""
    show = village.bestkept and village.bestkept["now"]
    return show if show and show["day"] >= village.minute // DAY else None


def judge_about(village):
    show = current(village)
    return bool(show) and show["day"] == village.minute // DAY and STARTS <= village.minute % DAY < ENDS


def _way(village):
    """The judge's walk: over the bridge, round everything, and back."""
    places, here = village.map.places, tuple(village.map.places["bridge"]["door"])
    way = [here]
    for stop in STOPS + ("bridge",):
        if stop not in places:
            continue
        steps, there = village.map.directions_to(places[stop]["door"]), tuple(places[stop]["door"])
        while here != there and here in steps:
            here = steps[here]
            way.append(here)
    return way


def _where(village, now=None):
    """Which square the judge is on, and how far round that is."""
    way = _way(village)
    far = min(len(way) - 1, max(0, ((village.minute % DAY if now is None else now) - STARTS) * len(way) // (ENDS - STARTS - 5)))
    return way, far


# -- making a mess -------------------------------------------------------------------------
def _drop(village, show, kinds, dice):
    """Leave things lying about, on the grass and the road, mostly where the judge will go."""
    way, pond = _way(village), village.map.places["pond"]
    near = sorted({(x + dx, y + dy) for x, y in way for dx in range(-7, 8) for dy in range(-4, 5) if village.map.get(x + dx, y + dy) in (".", "g", "#", ",")
                   and all(village.map.get(x + dx + e, y + dy + f) not in ("B", "T", "~", None) for e in (-1, 0, 1) for f in (0, 1, 2))
                   and ((x + dx - pond["x"]) / 5) ** 2 + ((y + dy - pond["y"] + 1.5) / 3) ** 2 > 1})
    for kind in kinds:
        for _ in range(40):
            x, y = dice.choice(near)
            if all(abs(x - m["x"]) + abs(y - m["y"]) > 2 for m in show["mess"] if not m["gone"]):
                break
        show["mess"].append(dict(what=kind, x=round(x + dice.uniform(.2, .8), 2), y=round(y + dice.uniform(.3, .8), 2), gone="", seen=False, note=dice.randrange(2)))


def _volunteers(village, dice):
    """Four people for every job, and nobody up for two of them. At least one of the four would be good at it."""
    free = sorted((p for p in village.living() if village.is_adult(p) and not (p.guest or p.visiting or p.you) and p.age(village.today()) < 80), key=lambda p: p.id)
    dice.shuffle(free)
    jobs = []
    for key in JOBS:
        best = max(free, key=lambda p: _knack(p, key), default=None)
        some = [best] if best else []
        some += [p for p in free if p is not best][:3]
        free = [p for p in free if p not in some]
        dice.shuffle(some)
        jobs.append(dict(key=key, asked=[p.id for p in some], who="", how=None))
    return jobs


def _knack(person, key):
    _, hobbies, good, bad, _ = JOBS[key]
    return 2 * (person.hobby in hobbies) + sum(t in good for t in person.traits) - 2 * sum(t in bad for t in person.traits)


def quality(person, key):
    """0 is the best, and 2 is the worst."""
    knack = _knack(person, key)
    return 0 if knack >= 1 else 1 if knack == 0 else 2


def _open(village, day):
    record = village.bestkept
    dice = _dice(village, day.year)
    bother = dice.choice(LITTER)
    show = record["now"] = dict(day=village.minute // DAY + (judging(day.year) - day).days, year=day.year, judge=dice.choice(TITLES), bother=bother, rival=dice.choice(words.RIVALS), mess=[], jobs=_volunteers(village, dice), daily=village.minute // DAY, raided=False, score=None)
    kinds = [bother, bother] + [dice.choice(LITTER) for _ in range(FIRST - 3)] + ["trolley"]
    _drop(village, show, kinds[:-1], dice)
    pond = village.map.places["pond"]
    show["mess"].append(dict(what="trolley", x=pond["x"] + 2.1, y=pond["y"] - 1.2, gone="", seen=False, note=dice.randrange(2)))
    village.tell(f"The Best Kept Village competition is on {judging(day.year):%A} {judging(day.year).day} June. Nobody is meant to know that, but the envelope came open. The judge is {show['judge']}.", "village", 7)


def watch(village):
    """Called every minute, but there is hardly ever anything to do."""
    now, day = village.minute % DAY, village.minute // DAY
    show = current(village)
    if not show:
        if now == 7 * 60:
            today = village.today()
            if today.month in (5, 6) and 0 < (judging(today.year) - today).days <= READY:
                if village.bestkept is None:
                    village.bestkept = dict(now=None, past=[], plaque="")
                _open(village, today)
        return
    if now == 6 * 60 and show["daily"] != day:
        show["daily"] = day
        dice = _dice(village, day)
        left = [m for m in show["mess"] if not m["gone"]]
        if day < show["day"]:
            _drop(village, show, [dice.choice(LITTER) for _ in range(EACH_DAY)], dice)
            helpers = [p for p in village.living() if "tidy" in p.traits and village.is_adult(p) and not p.guest and not p.you]
            if helpers and left:
                one = dice.choice([m for m in left if m["what"] != "trolley"] or left)
                one["gone"] = dice.choice(helpers).id
        else:
            _drop(village, show, ["gnome", "gnome", "cone"] + [show["bother"]] * (RIVALS - 3), dice)
            show["raided"] = True
            for job in show["jobs"]:             # a few people will have got on with it without being asked
                able = [i for i in job["asked"] if village.people[i].alive]
                if not job["who"] and able and dice.random() < .6:
                    job["who"] = dice.choice(able)
            village.tell(f"Somebody has been in the night, and has left things all over the village. There were tyre marks, and they went towards {show['rival']}. The judge comes at ten.", "village", 7)
    if judge_about(village):
        way, far = _where(village)
        _, before = _where(village, now - 1)
        for x, y in way[before:far + 1]:
            for m in show["mess"]:
                if not m["gone"] and not m["seen"] and abs(m["x"] - x) + abs(m["y"] - y) <= SEES:
                    m["seen"] = True
    if show["day"] == day and now == ENDS:
        for job in show["jobs"]:
            person = village.people.get(job["who"])
            job["how"] = quality(person, job["key"]) if person and person.alive else 3
    if show["day"] == day and now == ANSWER and show["score"] is None:
        _answer(village, show)


# -- what you can do about it --------------------------------------------------------------
def tidy(village, number):
    """Pick something up."""
    show = current(village)
    if not show or show["score"] is not None or type(number) is not int or not 0 <= number < len(show["mess"]):
        raise ValueError("there is nothing there")
    mess = show["mess"][number]
    if mess["gone"]:
        raise ValueError("somebody has already picked that up")
    mess["gone"] = "you"
    name, notes = MESS[mess["what"]]
    return dict(note=f"You have picked up {name}. {notes[mess['note']]}" + (" The judge had already written it down." if mess["seen"] else ""), left=len(_left(show)))


def ask(village, key, who):
    """Give somebody a job, or, with nobody, change your mind."""
    show = current(village)
    if not show:
        raise ValueError("there is nothing that needs doing")
    if show["day"] == village.minute // DAY and village.minute % DAY >= STARTS:
        raise ValueError("the judge is here, and it is too late now")
    job = next((j for j in show["jobs"] if j["key"] == key), None)
    if not job or who and (type(who) is not str or who not in job["asked"]):
        raise ValueError("they never said that they would")
    if who and not village.people[who].alive:
        raise ValueError("they are past being asked")
    job["who"] = who or ""


def _left(show):
    return [m for m in show["mess"] if not m["gone"]]


# -- the answer ----------------------------------------------------------------------------
def _answer(village, show):
    record, people = village.bestkept, village.people
    seen = [m for m in show["mess"] if m["seen"]]
    tidiness = max(0, 40 - sum(4 if m["what"] == show["bother"] else 2 for m in seen))
    marks = {job["key"]: [10, 7, 2, 0][job["how"] if job["how"] is not None else 3] for job in show["jobs"]}
    show["score"] = score = tidiness + sum(marks.values())
    dice, home = _dice(village, f"marks {show['year']}"), village.names["village"]
    others = [show["rival"]] + dice.sample([r for r in words.RIVALS if r != show["rival"]], 3)
    table = [[name, dice.randint(38, 84)] for name in others] + [[home, score]]
    table.sort(key=lambda row: (-row[1], row[0] != home))
    place = [row[0] for row in table].index(home) + 1
    said = []
    for job in show["jobs"]:
        person = people.get(job["who"])
        how = job["how"] if job["how"] is not None else 3
        said.append(JOBS[job["key"]][4][how].format(a=person.first if person else "", village=home))
        if person and person.alive:
            person.mood += [10, 4, -4, 0][how]
    record["plaque"] = str(show["year"]) if place == 1 else ""
    counts = {}
    for m in seen:
        counts[m["what"]] = counts.get(m["what"], 0) + 1
    record["past"] = (record["past"] + [dict(year=show["year"], judge=show["judge"], score=score, place=place, table=table, tidiness=tidiness, seen=[[MESS[k][0], n] for k, n in counts.items()], said=said, picked=sum(m["gone"] == "you" for m in show["mess"]))])[-MOST_PAST:]
    if place == 1:
        text = f"{home} is the Best Kept Village, with {score} marks out of a hundred! There is to be a plaque on the green, and {show['rival']} has asked to see the workings."
    else:
        text = f"{home} came {NUMBER[place]} in the Best Kept Village competition, with {score} marks out of a hundred. {table[0][0]} won. " + ("Nobody minds. Several people have said so, loudly." if place < 5 else "There are only five villages in it.")
    village.tell(text, "village", 9 if place == 1 else 6)


# -- what you can see ----------------------------------------------------------------------
def on_the_map(village):
    show, found = current(village), dict(mess=[], judge=None, plaque=(village.bestkept or {}).get("plaque", ""), on=False)
    if show:
        found["on"] = show["score"] is None
        if show["score"] is None:
            found["mess"] = [[n, m["what"], m["x"], m["y"], m["seen"]] for n, m in enumerate(show["mess"]) if not m["gone"]]
        if judge_about(village):
            way, far = _where(village)
            found["judge"] = [way[far][0], way[far][1], PASSED[far * len(PASSED) // len(way)], far, [list(at) for at in way[max(0, far - TRAIL):far + 1]]]
    return found


def _near(village, m):
    """Roughly where something is."""
    places = [p for p in village.map.places.values() if p["kind"] in ("shop", "pub", "church", "school", "green", "pond", "allotments", "hall", "bakery", "surgery", "bridge", "wood", "farm")]
    return min(places, key=lambda p: (p["door"][0] - m["x"]) ** 2 + (p["door"][1] - m["y"]) ** 2)["name"]


def page(village):
    show, people = current(village), village.people
    today = village.today()
    day = judging(today.year)
    if day < today or show and show["score"] is not None:
        day = judging(today.year + 1)
    record = village.bestkept or {}
    found = dict(on=False, day=f"{day:%A} {day.day} {day:%B} {day.year}", village=village.names["village"], plaque=record.get("plaque", ""), past=list(reversed(record.get("past", []))))
    if show and show["score"] is None:
        left, near = _left(show), {}
        for m in left:
            place = _near(village, m)
            near[place] = near.get(place, 0) + 1
        about = judge_about(village)
        gone = village.minute // DAY == show["day"] and village.minute % DAY >= ENDS
        found.update(on=True, ahead=show["day"] - village.minute // DAY, about=about, gone=gone, judge=show["judge"], bother=BOTHERS[show["bother"]], left=len(left), mine=sum(m["gone"] == "you" for m in show["mess"]), seen=sum(m["seen"] for m in show["mess"]),
                     near=sorted(near.items(), key=lambda row: (-row[1], row[0])),
                     jobs=[dict(key=j["key"], name=JOBS[j["key"]][0], who=j["who"], asked=[dict(id=i, name=people[i].name, first=people[i].first, hobby=people[i].hobby, traits=people[i].traits) for i in j["asked"] if i in people and people[i].alive]) for j in show["jobs"]])
    return found
