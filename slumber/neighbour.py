"""Somebody that you know: put your friends and family into the village, and see how they get on.

You say what they are like, and where they are going to live. After that they are like anybody else, with a job, and
opinions, and a place in the gossip. If you do not say otherwise, then nothing big ever happens to them. They do not
marry, or have babies, or move away, and they never die, because they might be somebody's mother.
"""

import random

from . import resident, visiting, words
from .people import JOBS

ROOM = 6                    # as many as will go into one cottage
FULL = 70                   # and into one village
SKINS, HAIRS = 6, 8         # how many of each there are to choose from (see web/neighbour.js)
WAYS = ("friend", "partner", "child", "parent")
GONE = "home, to wherever you know them from"


def _book(village):
    return {"who": [], "big": False, "looks": {}, **(village.brought or {})}


def left_alone(village, person):
    """Whether this is somebody that nothing big should ever happen to."""
    book = village.brought
    return bool(book) and not book["big"] and person.id in book["who"]


def brought(village, person):
    return person.id in _book(village)["who"]


def _known(village):
    """The people here that you know: the ones that you have brought, and you."""
    me, ids = resident.you(village), _book(village)["who"]
    return ([me] if me and me.alive else []) + [village.people[i] for i in ids if village.people[i].alive]


def _crowds(village):
    """Who lives where, counting those who are only away for a few days."""
    away, crowds = visiting.away(village), {home: [] for home in village.homes()}
    for p in village.people.values():
        if (p.alive or p.id in away) and p.home in crowds:
            crowds[p.home].append(p)
    return crowds


def _names(people):
    return people[0].name if len(people) == 1 else f"the {people[0].last}s" if len({p.last for p in people}) == 1 and people[0].last[-1] not in "szx" else " and ".join(p.name for p in people[:2]) + (" and family" if len(people) > 2 else "")


def homes(village):
    """Everywhere that they could live: {what the page sends back: (which part of the list it goes in, what it says)}."""
    crowds, out = _crowds(village), {}
    for home, people in crowds.items():
        if not people:
            out[f"home {home}"] = ("In a cottage of their own", village.place_name(home))
    for p in _known(village):
        if len(crowds.get(p.home, [])) >= ROOM:
            continue
        me, name = p.you, "you" if p.you else p.first
        out[f"friend {p.id}"] = ("With somebody you know", f"With {name}, at {village.place_name(p.home)}")
        if village.is_adult(p) and not p.partner:
            out[f"partner {p.id}"] = ("With somebody you know", f"With {name}, and they’re married")
        if village.is_adult(p):
            out[f"child {p.id}"] = ("With somebody you know", f"With {name}, as {'your' if me else p.first + '’s'} son or daughter")
        if len(p.parents) < 2:
            out[f"parent {p.id}"] = ("With somebody you know", f"With {name}, as {'your' if me else p.first + '’s'} mum or dad")
    theirs = {p.home for p in _known(village)}
    for home, people in sorted(crowds.items(), key=lambda one: (len(one[1]), one[0])):
        if people and home not in theirs and len(people) <= 2 and all(p.alive for p in people) and any(village.is_adult(p) for p in people):
            out[f"lodge {home}"] = ("In somebody’s spare room", f"{' and '.join(p.first for p in people)} {people[0].last}, at {village.place_name(home)}")
    for home, people in sorted(crowds.items(), key=lambda one: (len(one[1]), one[0])):
        if people and home not in theirs and all(p.alive and p.job != "vicar" and village._free_to_go(p) for p in people):
            out[f"instead {home}"] = ("Instead of somebody, who’d move away", f"{village.place_name(home)}, instead of {_names(people)}")
    return out


def jobs(village):
    """What there is for them to do: {job: what it says}. Whoever is doing it at the moment will not mind very much."""
    away, out = visiting.away(village), {}
    held = {p.job: p for p in village.people.values() if p.job and (p.alive or p.id in away)}
    for job, (title, *_) in JOBS.items():
        now = held.get(job)
        if not now:
            out[job] = title[0].upper() + title[1:]
        elif now.alive and not now.you:
            out[job] = f"{title[0].upper()}{title[1:]}, instead of {now.name}"
    return out


def page(village):
    book, today = _book(village), village.today()
    people = [village.people[i] for i in book["who"] if village.people[i].alive]
    rows = [dict(id=p.id, name=p.name, first=p.first, title=p.title(today), age=p.age(today), home=village.place_name(p.home)) for p in people]
    return dict(colours=book["looks"], people=rows, big=book["big"], full=len(village.living()) >= FULL, homes=[dict(value=k, part=part, text=text) for k, (part, text) in homes(village).items()],
                jobs=[dict(value=k, text=text) for k, text in jobs(village).items()], traits=[[t, d] for t, d in words.TRAITS.items()],
                hobbies=list(words.HOBBIES), coats=list(words.COATS), hats=words.HATS, heights=words.HEIGHTS)


def looks(form):
    """The colours that were picked, as [skin, hair], or None if nobody picked any."""
    if form.get("skin") is None and form.get("hair") is None:
        return None
    skin, hair = int(form["skin"]), int(form["hair"])
    if not (0 <= skin < SKINS and 0 <= hair < HAIRS):
        raise ValueError("that did not make sense")
    return [skin, hair]


def looking_like(village, person, picked):
    """Remember what colour somebody is. Everybody else is whatever colour their number makes them."""
    if picked:
        book = _book(village)
        village.brought = dict(book, looks={**book["looks"], person.id: picked})


def may_dress(village, person):
    """You can choose what you look like, and what anybody that you have brought looks like, and nobody else."""
    return person.alive and (person.you or brought(village, person))


def new_clothes(village, who, form):
    person, picked = village.people.get(who) if isinstance(who, str) else None, looks(form)
    if not person or not may_dress(village, person):
        raise ValueError("they would rather choose for themselves")
    if not (picked and form["coat"] in words.COATS and form["hat"] in words.HATS and form["height"] in words.HEIGHTS):
        raise ValueError("that did not make sense")
    for key in ("coat", "hat", "height"):
        setattr(person, key, form[key])
    looking_like(village, person, picked)
    return "Very smart. It will be round the village by teatime."


def bring(village, form):
    """Carry their boxes in. Returns what to say about it."""
    first, last = (resident.tidy_name(form[k]) for k in ("first", "last"))
    dog = resident.tidy_name(form["dog"]) if str(form.get("dog") or "").strip() else ""
    age, traits, job, picked = int(form["age"]), list(dict.fromkeys(form["traits"])), form["job"], looks(form)
    if not (0 <= age <= 105 and len(traits) == 2 and set(traits) <= set(words.TRAITS) and form["hobby"] in words.HOBBIES and form["coat"] in words.COATS
            and form["hat"] in words.HATS and form["height"] in words.HEIGHTS and form["pronoun"] in ("she", "he", "they")):
        raise ValueError("that did not make sense")
    if len(village.living()) >= FULL:
        raise ValueError("the village is full, and people are standing in the pond")
    if f"{first} {last}" in {p.name for p in village.living()}:
        raise ValueError("there is one of those already")
    if form["home"] not in homes(village):
        raise ValueError("somebody else has just moved in there. Choose somewhere else")
    how, which = form["home"].split(" ", 1)
    if job and job not in jobs(village):
        raise ValueError("somebody is already doing that")
    if job and not 19 <= age <= 66:
        raise ValueError("they are the wrong age to have a job")
    today, near = village.today(), village.people[which] if how in WAYS else None
    if age < 18 and how in ("home", "instead"):
        raise ValueError("they are too young to live by themselves")
    if dog and age < 18:
        raise ValueError("it would have to be a grown-up’s dog")
    if how == "partner" and age < 18:
        raise ValueError("they are too young to be married")
    if how == "child" and near.age(today) - age < 16:
        raise ValueError("nobody is going to believe that, at their ages")
    if how == "parent" and age - near.age(today) < 16:
        raise ValueError("nobody is going to believe that, at their ages")

    home, going = near.home if near else which, []
    if how == "instead":
        going, off = [p for p in village.living() if p.home == home], random.Random(f"off {village.seed} {home} {village.minute}").choice([w for w in words.MOVING_AWAY if "grandchildren" not in w])
        for p in going:
            village._departs(p, off)
        village.tell(f"{_names(going)} moved away from {village.place_name(home)}, {off}. It was all very sudden.", "departure", 8, going)
    maker = village._maker()
    person = maker.person(today, age, last, home, form["pronoun"] == "she")
    person.turn(age, today)
    person.first, person.traits, person.plural, person.dog = first, traits, form["pronoun"] == "they", dog
    for key in ("hobby", "coat", "hat", "height"):
        setattr(person, key, form[key])
    instead = next((p for p in village.living() if job and p.job == job), None)
    if instead:
        instead.job = ""
        maker.set_hours(instead, instead.age(today))
    person.job = job
    maker.set_hours(person, age)
    village.counters["person"] = maker.next_id
    village._settle([person])
    person.activity, person.until = "unpacking boxes", village.minute + 40

    if how == "partner":
        near.partner, person.partner = person.id, near.id
        if person.fancies != "either":
            person.fancies = near.they if near.they in ("she", "he") else "either"
        village.bonds = {k: v for k, v in village.bonds.items() if v["kind"] not in ("courting", "engaged") or near.id not in k.split("|")}
    elif how == "child":
        person.parents = [near.id] + ([near.partner] if near.partner and village.people[near.partner].alive else [])
    elif how == "parent":
        near.parents = near.parents + [person.id]
    dice = random.Random(f"neighbour {village.seed} {person.id}")
    for p in _known(village):
        fond = dice.randint(78, 95) if p is near else dice.randint(45, 75)
        person.relations[p.id], p.relations[person.id] = fond, fond
    book = _book(village)
    village.brought = dict(book, who=book["who"] + [person.id])
    looking_like(village, person, picked)

    where = village.place_name(home)
    text = f"{person.name} has moved into {where}{f', with {near.first}' if near else ', in the spare room' if how == 'lodge' else ''}."
    if job:
        text += f" {first} is the new {JOBS[job][0]}." + (f" {instead.first} says that it’s a weight off." if instead else "")
    village.tell(f"{text} {dice.choice(['Everybody has been round already.', 'There has been a cake.', 'They seem nice.', 'Somebody has counted the boxes.'])}", "arrival", 8, [person])
    return f"{first} has moved in. The kettle’s on already."


def send_home(village, who):
    """You may always change your mind."""
    book = _book(village)
    if not isinstance(who, str) or who not in book["who"] or not village.people[who].alive:
        raise ValueError("they are not here")
    person = village.people[who]
    if not village._free_to_go(person):
        raise ValueError("they cannot get away just now. Ask again in a few days")
    at_home = [p for p in village.living() if p.home == person.home and p is not person]
    if any(p.age(village.today()) < 16 for p in at_home) and not any(village.is_adult(p) for p in at_home):
        raise ValueError("there would be nobody to mind the children")
    village._departs(person, GONE)
    resident.part(village, person)
    person.parents = []                     # so that they do not come back by themselves in a few years, as people's children do
    village.brought = dict(book, who=[i for i in book["who"] if i != who])
    village.tell(f"{person.name} has gone {GONE}. The spare key is under the usual pot.", "departure", 7, [person])
    return f"{person.first} has gone home, and has taken the kettle."


def let_it_happen(village, big):
    if not isinstance(big, bool):
        raise ValueError("that did not make sense")
    village.brought = dict(_book(village), big=big)
    return "Anything could happen to them now." if big else "Nothing big will happen to them."
