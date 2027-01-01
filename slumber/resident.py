"""
Moving in yourself.

You become an ordinary villager. You potter about by yourself like anybody
else, unless you say where you would like to go or whom you would like to talk
to. Nothing here gives you special treatment: the others make friends with you,
fall out with you and talk about you by exactly the same rules as everybody
else. The only favours are that you never die, take a job, get married or rob
the church without being asked.
"""
import re
from datetime import date

from . import christmas, gossip, words
from .people import compatibility

DAY = 1440
PATIENCE = 180                        # how long you will spend looking for somebody
# Somewhere to go: what you do there, and between which hours the door is open.
OUTINGS = {
    "home": ("having a sit down", 0, 24), "green": ("sitting on the bench", 0, 24), "pub": ("having a quiet half", 11, 23),
    "shop": ("buying a few bits", 8.5, 17.5), "bakery": ("choosing a bun", 7, 14), "church": ("looking at the windows", 7, 20), "hall": ("reading the posters", 8, 22),
    "pond": ("feeding the ducks", 0, 24), "bridge": ("leaning on the bridge", 0, 24), "wood": ("walking in the wood", 0, 24),
    "allotments": ("admiring other people's leeks", 0, 24), "churchyard": ("reading the headstones", 0, 24),
}


def you(village):
    return village.people[village.you["id"]] if village.you else None


def noticed(village, person, amount, what):
    """
    Somebody will remember what you have just done to them, for better or worse, if you live here.

    The words are as for Village.recall, with {me} for your first name. Doing the same thing to the same person twice
    makes no difference: they had noticed.
    """
    me = you(village)
    what = what.format(me=me.first) if me else ""
    if me and me.alive and person.alive and not any(m[1] == me.id and m[3] == f"the time {what}" for m in person.memories):
        village.recall(person, me, amount, what)


def at_home(village):
    """You, so long as you are not away staying in somebody else's village."""
    person = you(village)
    if not person or not person.alive:
        raise ValueError("you are away")
    return person


def move_in(village, form):
    """Choose a cottage, or failing that somebody's spare room, and carry the boxes in."""
    if village.you:
        raise ValueError("you live here already")
    first, last = (tidy_name(form[k]) for k in ("first", "last"))
    age = int(form["age"])
    traits = list(dict.fromkeys(form["traits"]))
    if f"{first} {last}" in {p.name for p in village.living()}:
        raise ValueError("there is one of those already")
    if not (18 <= age <= 100 and len(traits) == 2 and set(traits) <= set(words.TRAITS) and form["hobby"] in words.HOBBIES
            and form["coat"] in words.COATS and form["hat"] in words.HATS and form["height"] in words.HEIGHTS
            and form["pronoun"] in ("she", "he", "they")):
        raise ValueError("that did not make sense")
    rng, today, maker = village.rng, village.today(), village._maker()
    crowd = {h: [p for p in village.living() if p.home == h] for h in village.homes()}
    empty = village.empty_homes()
    home = rng.choice(empty) if empty else min(crowd, key=lambda h: (len(crowd[h]), h))
    person = maker.person(today, age, last, home, form["pronoun"] == "she")
    person.turn(age, today)
    person.first, person.traits, person.plural, person.you = first, traits, form["pronoun"] == "they", True
    for key in ("hobby", "coat", "hat", "height"):
        setattr(person, key, form[key])
    maker.set_hours(person, age)
    village.counters["person"] = maker.next_id
    village._settle([person])
    person.activity, person.until = "unpacking boxes", village.minute + 40
    village.you = dict(id=person.id, since=village.minute, errand=None, spoken={})
    christmas.join(village, person)
    where = village.place_name(home)
    if empty:
        text = f"{person.name} has moved into {where}. {rng.choice(words.MOVED_IN)}"
    else:
        host = max(crowd[home], key=lambda p: p.age(today))
        text = f"{person.name} has moved into {where}, as {host.name}'s lodger, there being nowhere else."
    village.tell(text, "arrival", 9, [person])
    return person


def tidy_name(text):
    """Letters, spaces, hyphens and apostrophes, and not too many of them."""
    text = " ".join(str(text).split())
    if not re.fullmatch(r"[^\W\d_][^\W\d_ '\u2019-]*(?:[ '\u2019-][^\W\d_]+)*", text) or len(text) > 20:
        raise ValueError("that is not much of a name")
    return text


def part(village, person):
    """Whoever is left behind is single again."""
    if person.partner:
        village.people[person.partner].partner = person.partner = ""


def move_out(village):
    person = at_home(village)
    village._departs(person, words.GONE_HOME)
    part(village, person)
    person.you, village.you = False, None
    village.tell(f"{person.name} has moved out, {words.GONE_HOME}. {village.rng.choice(words.LEFT_BEHIND)}", "departure", 8, [person])


def get_a_dog(village, name):
    """It will want walking, starting now."""
    person, name = at_home(village), tidy_name(name)
    if person.dog:
        raise ValueError(f"{person.dog} would not like that")
    person.dog = name
    person.mood += 10
    village.tell(f"{person.name} has got a dog, called {name}. {village.rng.choice(words.NEW_DOG)}", "resident", 6, [person])
    walk_the_dog(village)


def walk_the_dog(village):
    person = at_home(village)
    if not person.dog:
        raise ValueError("there is no dog")
    village.you["errand"] = None
    place = village.rng.choice([p for p in ("green", "wood", "field", "pond") if p != person.place])
    village._send(person, place, f"walking {person.dog}", 60)
    return f"{person.dog} got to the door before you did."


def go(village, place):
    """Set off somewhere."""
    person = at_home(village)
    doing, opens, shuts = OUTINGS[place]
    hour = village.minute % DAY / 60
    if not opens <= hour < shuts:
        return f"The {'pub' if place == 'pub' else place} is shut."
    village.you["errand"] = None
    village._because(person, "told")
    village._send(person, person.home if place == "home" else place, doing, 90)
    return "Off you go, then." if not person.place else "You are there already."


def may_talk(village, person):
    """Once a day with any one person is plenty."""
    return you(village).alive and person.id != village.you["id"] and village.you["spoken"].get(person.id) != village.minute // DAY


def talk(village, person, how):
    """Go and find somebody, and say something to them."""
    if how not in words.OPENINGS or not person.alive or person.age(village.today()) < 5:
        raise ValueError("no")
    if not may_talk(village, person):
        return f"You have said enough to {person.first} for one day."
    if person.activity == "asleep":
        return f"{person.first} is asleep. It will have to wait."
    village.you["errand"] = dict(to=person.id, how=how, since=village.minute)
    you(village).until = village.minute + PATIENCE + 60
    return watch(village) or f"You have gone to find {person.first}."


def watch(village):
    """Called every minute. If you are looking for somebody, carry on looking."""
    errand = village.you and village.you["errand"]
    if not errand or not you(village).alive:
        return None
    me, other = you(village), village.people[errand["to"]]
    if not other.alive or other.activity == "asleep" or village.minute - errand["since"] > PATIENCE:
        village.you["errand"], me.until = None, village.minute
        village.tell(f"{me.name} went looking for {other.name}, without success.", "resident", 4, [me])
        return None
    together = me.place and me.place == other.place
    passing = not me.place and not other.place and abs(me.x - other.x) + abs(me.y - other.y) <= 3
    if together or passing:
        village.you["errand"] = None
        me.until = village.minute + 15
        if errand["how"] == "favour":
            from . import favours                    # which has to know all about this file already
            return favours.hand_over(village, other)
        return _say(village, me, other, errand["how"])
    if other.place and other.place not in (me.place, me.going):
        village._send(me, other.place, f"looking for {other.first}", PATIENCE + 60)
    return None


def _say(village, me, other, how):
    """How it goes down depends on who they are, and on what they think of you already."""
    rng, opening = village.rng, words.OPENINGS[how]
    village.you["spoken"][other.id] = village.minute // DAY
    luck = rng.gauss(0.1, 0.8) + compatibility(me, other) * 0.25 + other.relations.get(me.id, 0) / 60
    luck += sum(t in opening["likes"] for t in other.traits) * 1.3 - sum(t in opening["hates"] for t in other.traits) * 1.6
    result = 2 if luck > 1 else 1 if luck > -0.6 else 0
    reply = rng.choice(opening["replies"][result])
    text = f"{me.name} {opening['did']} {other.name}. {reply.format(name=other.first)}"
    text += _brought_up(village, me, other, result)
    if result == 1:
        village.adjust(other, me, 3)
    else:
        amount = 12 if result else -11
        village.recall(other, me, amount, f"{me.first} {opening['did']} {other.first}")
        village.adjust(me, other, amount / 2)
    other.mood += (-5, 1, 6)[result]
    if how == "news" and result:
        text += " " + _hear(village, me, other)
    village.chats.append([village.minute, me.id, other.id])
    village.tell(text, "resident", 5, [me, other])
    village._check_bond(me, other)
    return text


def _brought_up(village, me, other, result):
    """If it goes well or badly, they may say what it is about you. They only say so once, and never about small talk."""
    raised = village.you.setdefault("raised", [])
    held = [m[3] for m in other.memories if m[1] == me.id and (m[2] > 4 if result == 2 else m[2] < -4) and [other.id, m[3]] not in raised
            and not m[3].endswith((".", "?", "!")) and not any(f" {o['did']} " in m[3] for o in words.OPENINGS.values())] if result != 1 else []
    if not held:
        return ""
    raised.append([other.id, held[-1]])
    del raised[:-60]
    lines = words.FONDLY if result else words.DARKLY
    return " " + lines[len(raised) % len(lines)].format(first=other.first, what=held[-1])


def _hear(village, me, other):
    """The most interesting thing they know that you do not."""
    fresh = [s for s in village.stories if other.id in s["heard"] and me.id not in s["heard"]
             and village.minute - s["t"] < gossip.SHELF_LIFE and s["who"] != other.id]
    if not fresh:
        return "There was nothing you didn't know already."
    story = max(fresh, key=lambda s: gossip.how_wrong(s["versions"][s["heard"][other.id]]))
    version = story["heard"][other.id]
    story["heard"][me.id] = version
    return f"\u201cYou didn't hear it from me,\u201d said {other.first}, \u201cbut {gossip.wording(village.people, story['versions'][version])}.\u201d"


# Where you stand with people, from the fondest down: what they have to think of you, and what to call that.
REGARD = [(40, "Would do anything for you"), (15, "Like you"), (5, "Nod to you in the road"), (-6, "Haven’t made up their minds"), (-999, "Have suddenly noticed something across the road")]
TALKING = 3                         # anybody younger than this hasn't got a view


def regard(village, views):
    """Everybody who lives here, in the order of what they think of you, and sorted into those."""
    today, out = village.today(), [dict(text=text, who=[]) for _, text in REGARD]
    for view, p in views:
        if not (p.guest or p.visiting) and p.age(today) >= TALKING:
            out[next(n for n, (least, _) in enumerate(REGARD) if view >= least)]["who"].append(dict(id=p.id, name=p.name))
    return [band for band in out if band["who"]]


def standing(village):
    """For the browser: how you are getting on."""
    if not village.you:
        return None
    me = you(village)
    views = sorted(((p.relations.get(me.id, 0), p) for p in village.living() if p is not me), key=lambda v: -v[0])

    def named(p):
        return dict(id=p.id, name=p.name)

    average = sum(v for v, _ in views) / max(1, len(views))
    talk_of_you = []
    for story in village.stories[::-1]:
        about = {}
        for hearer, index in story["heard"].items():
            if story["versions"][index]["who"] == me.id and hearer != me.id:
                about[index] = about.get(index, 0) + 1
        if about:
            index = max(about, key=lambda i: (gossip.how_wrong(story["versions"][i]), i))
            innocent = story["who"] != me.id or story.get("invented", False)
            talk_of_you.append(dict(text=gossip.wording(village.people, story["versions"][index]), believe=sum(about.values()), innocent=innocent,
                                    true=index == 0 and not innocent))
    recalled = sorted(((t, p, what, amount) for p in village.living() for t, who, amount, what in p.memories if who == me.id),
                      key=lambda m: -m[0])
    since = village.date_of(village.you["since"])
    errand = village.you["errand"]
    return dict(id=me.id, name=me.name, away=not me.alive, home=village.place_name(me.home), days=(village.today() - since).days,
                local=date(since.year + 25, 1, 1).year, rank=next(text for limit, text in words.STANDING if average >= limit),
                doing=me.activity, dog=me.dog, place=village.place_name(me.place, me) if me.place else "", looking=village.people[errand["to"]].name if errand else "",
                regard=regard(village, views),
                gossip=talk_of_you[:6], memories=[dict(by=named(p), text=what, good=amount > 0) for t, p, what, amount in recalled[:8]],
                outings=[dict(place=k, name="Home" if k == "home" else village.place_name(k)) for k in OUTINGS])
