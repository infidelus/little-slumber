"""
The village pantomime, in the hall on 29 December.

The village casts it badly, by asking who wants to be in it. You may recast it as
you like until the day. There is a script (see plays.py), but what happens on the
night depends on who is playing whom: what each of them is like, whether they get
on, and whether they are there at all.
"""
from . import plays, resident, words
from .almanac import WET
from .people import compatibility

DAY = 1440
SHOW_DAY = (12, 29)
REHEARSALS = (14, 18, 21, 27, 28)            # days in December
SLOTS = ("hero", "villain", "dame", "front", "back", "fairy")


def cast(village):
    """The ids of everybody in it this year, if it has not happened yet."""
    show = village.show
    return set(show["cast"].values()) if show and show["year"] == village.today().year and not show["done"] else set()


def new_day(village):
    today, show = village.today(), village.show
    if today.month == 12 and 10 <= today.day <= SHOW_DAY[1] and (not show or show["year"] != today.year):
        announce(village)
    elif cast(village):
        _find_replacements(village)


def _could_act(village):
    # Only people who live here: a visitor will have gone home by the night.
    return [p for p in village.living() if p.age(village.today()) >= 10 and not p.guest]


def announce(village):
    rng, today = village.rng, village.today()
    keen = _could_act(village)
    if len(keen) < len(SLOTS):
        return
    # Those who put their hands up are not always those who should have.
    keen.sort(key=lambda p: -(rng.random() + 0.7 * ("proud" in p.traits) + 0.5 * ("chatty" in p.traits) + 0.3 * ("daring" in p.traits) + 0.3 * bool(p.you)))
    chosen = keen[:len(SLOTS)]
    rng.shuffle(chosen)
    title = list(plays.PLAYS)[today.year % len(plays.PLAYS)]
    village.show = dict(year=today.year, play=title, cast={s: p.id for s, p in zip(SLOTS, chosen)}, rehearsed=0, notes=[], script=[],
                        done=False, marks=0, review="", star="")
    village.tell(f"This year's pantomime will be {title}, in the hall on the twenty-ninth. The parts have gone to whoever put "
                 f"their hand up first, which is how it was done last year, and look at last year.", "panto", 7)


def _find_replacements(village):
    """Somebody may have left the village since they were given a part."""
    show = village.show
    for slot, who in show["cast"].items():
        if not village.people[who].alive:
            free = [p for p in _could_act(village) if p.id not in show["cast"].values()]
            if free:
                show["cast"][slot] = village.rng.choice(free).id
                show["notes"].append(f"{village.people[who].name} cannot do it after all, so {village.people[show['cast'][slot]].name} "
                                     f"has been handed a script and pushed.")


def may_cast(village):
    show, today = village.show, village.today()
    return bool(cast(village)) and (today.month, today.day) < SHOW_DAY


def recast(village, slot, person):
    """Give somebody a part. If they had another one already, the two of them swap."""
    show = village.show
    if not may_cast(village) or slot not in SLOTS or person not in _could_act(village):
        raise ValueError("it is too late to change the cast")
    old = show["cast"][slot]
    # Whoever had a part before you began, and whom you have picked: they will want to know about it afterwards.
    show.setdefault("before", list(show["cast"].values()))
    show.setdefault("picked", []).append(person.id)
    for other, who in show["cast"].items():
        if who == person.id:
            show["cast"][other] = old
    show["cast"][slot] = person.id


def choose_play(village, title):
    if not may_cast(village) or title not in plays.PLAYS:
        raise ValueError("it is too late to change the play")
    village.show["play"] = title


def rehearsals(village):
    """Today's rehearsal, if there is one, for the list of events."""
    today = village.today()
    if today.month != 12 or today.day not in REHEARSALS or not cast(village):
        return []
    return [dict(key="rehearsal", name="the pantomime rehearsal", place="hall", start=17 * 60, end=18 * 60 + 15, keen=0, grand=False,
                 going=sorted(cast(village)))]


def rehearse(village):
    """An hour and a quarter in a cold hall, which either brings people together or doesn't."""
    show, rng = village.show, village.rng
    there = [p for p in village.living() if p.place == "hall" and p.id in cast(village)]
    if len(there) < 2:
        return
    show["rehearsed"] += 1
    for a in there:
        for b in there:
            if a is not b:
                village.adjust(a, b, compatibility(a, b) + rng.gauss(0.5, 1))
    a, b = rng.sample(there, 2)
    parts = {who: part_name(show, slot) for slot, who in show["cast"].items()}
    note = rng.choice(plays.REHEARSAL_NOTES).format(a=a.name, b=b.name, a_first=a.first, b_first=b.first, a_part=parts[a.id], b_part=parts[b.id])
    show["notes"].append(note)
    village.tell(f"At the pantomime rehearsal, {note}", "panto", 4, [a, b])


def part_name(show, slot):
    return plays.PLAYS[show["play"]]["parts"][slot]


def _fit(person, slot):
    likes, hates = plays.SUITS[slot]
    return sum(t in likes for t in person.traits) - sum(t in hates for t in person.traits)


def _warmth(a, b):
    return (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2


def curtain_rises(village, event):
    """Work out the whole evening, a line at a time. Each line is [whose, what sort, words]."""
    show, rng = village.show, village.rng
    if not show or show["done"] or show["year"] != village.today().year:
        return
    play, actors, script = plays.PLAYS[show["play"]], {}, []
    for slot in SLOTS:
        person = village.people[show["cast"][slot]]
        actors[slot] = person if person.alive else None
    names = {s: play["parts"][s] for s in SLOTS}

    def note(text, slot=""):
        script.append([slot, "note", text])

    def about(slot, text):
        p = actors[slot]
        note(text.format(name=p.first, full=p.name, part=names[slot], they=p.they, their=p.their, them=p.them, dog=p.dog), slot)

    note(rng.choice(plays.OPENINGS).format(n=len(event["going"]), village=village.names["village"]))
    if village.sky() in WET:
        note(plays.LEAK if village.sky() != "snow" else plays.SNOW)
    # One moment for each of an actor's two traits, spread over the lines they have to say.
    moments = {}
    for slot in SLOTS:
        lines = [i for i, (who, _) in enumerate(play["lines"]) if who == slot]
        if actors[slot]:
            traits = actors[slot].traits[:]
            rng.shuffle(traits)
            for trait, line in zip(traits, rng.sample(lines, min(len(lines), len(traits)))):
                moments[line] = trait
    seen, dogs = set(), [s for s in SLOTS if actors[s] and actors[s].dog]
    dog_at = rng.randrange(5, len(play["lines"]) - 2) if dogs else -1
    for i, (slot, text) in enumerate(play["lines"]):
        if slot in ("boo", "behind", "oh"):
            script.append(["", slot, text.format(**names)])
            continue
        if slot == "scene":
            script.append(["", "scene", text.format(**names)])
            continue
        if slot == "fight":
            note(text.format(**names))
            if actors["hero"] and actors["villain"]:
                warm = _warmth(actors["hero"], actors["villain"])
                pick = plays.FIGHTS[0 if warm < -8 else 2 if warm > 22 else 1]
                note(rng.choice(pick).format(a=actors["hero"].first, b=actors["villain"].first))
            continue
        if slot not in seen:
            seen.add(slot)
            if not actors[slot]:
                note(plays.UNDERSTUDY.format(part=names[slot]), slot)
            if slot == "back" and actors["front"] and actors["back"]:
                warm = _warmth(actors["front"], actors["back"])
                pick = plays.HALVES[0 if warm < -8 else 2 if warm > 22 else 1]
                note(rng.choice(pick).format(front=actors["front"].first, back=actors["back"].first, beast=play["beast"]), "front")
        script.append([slot, "line", text.format(**names)])
        if i in moments and actors[slot]:
            trait = moments[i]
            fitting = plays.TRIUMPHS.get((slot, trait))
            about(slot, fitting if fitting else rng.choice(plays.MOMENTS[trait]))
        if i == dog_at:
            about(dogs[0], plays.DOG)
    here = {s: p for s, p in actors.items() if p}
    marks = 2.6 + 0.35 * sum(_fit(p, s) for s, p in here.items()) + 0.12 * show["rehearsed"] - 0.6 * (len(SLOTS) - len(here)) + rng.gauss(0, 0.45)
    show["marks"] = max(1, min(5, round(marks)))
    show["star"] = max(here.values(), key=lambda p: (_fit(p, next(s for s in here if here[s] is p)), p.id)).id if here else ""
    note(plays.BOWS[show["marks"] - 1])
    show["script"] = script


def curtain_falls(village, event):
    """The audience goes home, and the critic goes home and sharpens a pencil."""
    show = village.show
    if not show or show["done"] or not show["script"]:
        return
    show["done"] = True
    star = village.people.get(show["star"])
    actors = [p for p in (village.people[i] for i in show["cast"].values()) if p.alive]
    show["review"] = village.rng.choice(plays.REVIEWS[show["marks"] - 1]).format(play=show["play"], star=star.name if star else "nobody",
                                                                               first=star.first if star else "nobody")
    for p in village.living():
        if p.place == "hall":
            p.mood += (-3, 1, 5, 9, 14)[show["marks"] - 1]
    for a in actors:
        for b in actors:
            if a is not b and show["marks"] >= 4:
                village.recall(a, b, 9, f"they were in {show['play']} together and it went right")
    picked, before = show.get("picked", []), show.get("before", [])
    for slot, who in show["cast"].items():
        if who in picked and who not in before:
            resident.noticed(village, village.people[who], 8, f"{{me}} gave {village.people[who].first} the part of {part_name(show, slot)}")
    for who in before if picked else []:
        if who not in show["cast"].values():
            resident.noticed(village, village.people[who], -7, f"{{me}} gave away {village.people[who].first}\u2019s part in {show['play']}")
    if show["marks"] <= 1 and star:
        for a in actors:
            village.recall(a, star, -5, f"{star.first} was the only good thing in {show['play']}, and said so")
    village.tell(f"{show['play']} was performed in the hall, and got {_biscuits(show)} out of five. {show['review']}", "panto", 9,
                 [star] if star else [])
    village.annals.append(dict(t=village.minute, kind="panto", text=f"The pantomime was {show['play']}: {_biscuits(show)} out of five."))


def _biscuits(show):
    return f"{words.NUMBERS[show['marks']] if show['marks'] else 'no'} biscuit{'s' * (show['marks'] != 1)}"


def programme(village):
    """For the browser."""
    show = village.show
    if not show:
        return None
    play, today = plays.PLAYS[show["play"]], village.today()

    def entry(slot):
        p = village.people[show["cast"][slot]]
        return dict(slot=slot, part=play["parts"][slot], hint=plays.HINTS[slot], id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height,
                    age=p.age(today), here=p.alive)

    playing = bool(show["script"]) and not show["done"]
    may = may_cast(village)
    return dict(year=show["year"], play=show["play"], plays=list(plays.PLAYS), scenery=play["scenery"], beast=play["beast"], cast=[entry(s) for s in SLOTS],
                may_cast=may, playing=playing, done=show["done"], script=show["script"], notes=show["notes"][-6:], rehearsed=show["rehearsed"],
                marks=show["marks"] if show["done"] else 0, review=show["review"],
                actors=[dict(id=p.id, name=p.name, traits=p.traits, age=p.age(today)) for p in sorted(_could_act(village), key=lambda p: (p.last, p.first))] if may else [])
