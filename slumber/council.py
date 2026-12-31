"""
The parish council: one motion a month, a vote, and then somebody has to build it.

The council meets on the first Monday of the month. Anybody may put down a
motion, you included, but only one is taken at each meeting. Everybody has an
opinion, which comes from their character, from what they think of whoever
proposed it, and from anything you have said to them. Only those who turn up may
vote. Whatever is approved really is built, and stays until it is voted away.
"""
import random
from datetime import timedelta

from . import almanac, words

DAY = 1440
NOTICE = 10                    # somebody else puts a motion down this many days before the meeting
QUORUM = 4
KINDS = dict(chatty="chatty", nosy="nosy", kind="kind", grumpy="grumpy", shy="shy", proud="proud", dreamy="dreamy", tidy="tidy", daring="daring", honest="honest", early="an early riser", nightowl="a night owl")
SURE = 0.6                     # any less certain than this, and they are wavering

# {motion} always begins with "that the village should"
MOTIONS = ["{name} has put down a motion for the parish council: {motion}.", "{name} has written to the parish council, in capitals. The gist of it is {motion}.", "{name} stood on a chair at the pub, and proposed {motion}. It will go to the council.",
           "There is a new motion before the council, from {name}: {motion}. It’s in two colours of ink.", "{name} is asking {motion}, and has filled in the form.", "{name} has been round with a clipboard. The idea is {motion}, and now the council will have to talk about it."]


def current(village):
    if village.council is None:
        village.council = dict(motion=None, works=[], built=[], minutes=[], word=-1)
    return village.council


def next_meeting(village):
    """The day of the next meeting. This evening counts, until it is over."""
    day = village.today()
    if village.minute % DAY >= 20 * 60 + 30:
        day += timedelta(days=1)
    while not any(e["key"] == "council" for e in almanac.events_on(day)):
        day += timedelta(days=1)
    return day


def _adults(village):
    return [p for p in village.living() if village.is_adult(p) and not p.guest]


def _standing(village):
    now = current(village)
    return {b["key"] for b in now["built"]}, {w["key"] for w in now["works"]}


def possible(village):
    """Every motion that would make sense at the moment, as (key, whether it is to take the thing away)."""
    built, coming = _standing(village)
    return [(key, key in built) for key in words.PROJECTS if key not in coming]


def label(village, key, subject=""):
    text = words.PROJECTS[key]["label"]
    return text.format(name=village.people[subject].name if subject in village.people else "somebody")


def the(name):
    """Once it is there, it is not a swing but the swing."""
    return "the " + (name[2:] if name.startswith("a ") else name)


def wording(village, motion):
    name = label(village, motion["key"], motion["subject"])
    return f"that {the(name)} be taken away" if motion["remove"] else f"that the village should have {name}"


def question(village, motion):
    """The same thing, to go after the word "whether"."""
    name = label(village, motion["key"], motion["subject"])
    return f"{the(name)} should be taken away" if motion["remove"] else f"the village should have {name}"


# ---------------------------------------------------------------------------
# Opinions
# ---------------------------------------------------------------------------
def _taste(village, person, key):
    """What somebody thinks of a thing, before anybody has spoken to them. It never changes."""
    project = words.PROJECTS[key]
    fixed = random.Random(f"council {village.seed} {person.id} {key}").gauss(-0.05, 0.7)
    return fixed + 0.9 * len(set(person.traits) & set(project["likes"])) - 0.9 * len(set(person.traits) & set(project["hates"]))


def opinion(village, person, motion):
    """Above nought is for, below is against."""
    if person.you:
        return 3 * motion["yours"]
    if person.id == motion["by"]:
        return 3
    view = _taste(village, person, motion["key"]) * (-1 if motion["remove"] else 1)
    if motion["subject"] == person.id and not motion["remove"]:
        view += -1 if "shy" in person.traits else 2
    proposer = village.you["id"] if motion["by"] == "you" and village.you else motion["by"]
    return view + person.relations.get(proposer, 0) / 45 + motion["words"].get(person.id, 0)


def because(village, person, motion):
    """Why somebody thinks what they do about it, to go after their name. It's whichever of the reasons counts for most."""
    view, way = opinion(village, person, motion), -1 if motion["remove"] else 1
    project = words.PROJECTS[motion["key"]]
    proposer = village.people.get(village.you["id"] if motion["by"] == "you" and village.you else motion["by"])
    if person is proposer:
        return "thought of it"
    if abs(view) <= SURE and person.id not in motion["words"]:
        return "can see both sides of it"
    name = "you" if motion["by"] == "you" else proposer.first if proposer else "somebody"
    being = [KINDS[t] for t in person.traits if t in project["likes" if (view > 0) == (way > 0) else "hates"]]
    being = f", being {being[0]}" if being else ""
    keep = "would rather keep it" if motion["remove"] else "doesn’t like the idea"
    reasons = [(_taste(village, person, motion["key"]) * way, (f"likes the idea{being}", keep + being)),
               (person.relations.get(proposer.id, 0) / 45 if proposer else 0, (f"likes most things that {name} {'think' if name == 'you' else 'thinks'} of", f"doesn’t like it, because {name} thought of it")),
               (motion["words"].get(person.id, 0), ("has been thinking about what you said", "didn’t like being talked to about it"))]
    if motion["subject"] == person.id and not motion["remove"]:
        reasons.append((-1, ("", "would rather not be a statue")) if "shy" in person.traits else (2, ("would like to be a statue", "")))
    amount, said = max(reasons, key=lambda one: one[0] * (1 if view > 0 else -1))
    return said[0 if view > 0 else 1] if amount else "can see both sides of it"


def saying(village, motion):
    """What the keenest person on each side has been telling everybody in the shop."""
    folk, project, found = [p for p in _adults(village) if not p.you and p.id != motion["by"]], words.PROJECTS[motion["key"]], []
    for way, lines in ((1, project["against" if motion["remove"] else "for"]), (-1, project["for" if motion["remove"] else "against"])):
        keen = max(folk, key=lambda p: (opinion(village, p, motion) * way, p.id), default=None)
        if keen and opinion(village, keen, motion) * way > SURE:
            found.append(dict(id=keen.id, name=keen.name, way=way, text=random.Random(f"saying {village.seed} {motion['t']} {way}").choice(lines)))
    return found


def outlook(village, motion):
    """How it would go if they voted now: how many ought to come, and what they'd say."""
    folk = [p for p in _adults(village) if not p.you]
    coming, leaning = sum(keenness(village, p) for p in folk), sum(keenness(village, p) * (1 if opinion(village, p, motion) > 0 else -1) for p in folk)
    way = leaning / max(1, coming)
    return dict(coming=round(coming), way="It looks like being carried easily." if way > 0.45 else "It ought to be carried, but it isn’t certain." if way > 0.12 else "It could go either way." if way > -0.12 else "It’s probably going to lose." if way > -0.45 else "It hasn’t got a hope, as things are.")


def keenness(village, person):
    """How likely somebody is to turn out for it on a Monday night."""
    motion = current(village)["motion"]
    if person.job == "vicar" or motion and person.id == motion["by"]:
        return 1
    return min(0.85, 0.25 + 0.2 * abs(opinion(village, person, motion))) if motion else 0.2


# ---------------------------------------------------------------------------
# Motions
# ---------------------------------------------------------------------------
def _table(village, key, remove, by, subject=""):
    now = current(village)
    if key == "statue":
        old = next((b["subject"] for b in now["built"] if b["key"] == key), "")
        subject = old if remove else subject or _favourite(village)
    now["motion"] = dict(key=key, remove=remove, by=by, subject=subject, t=village.minute, words={}, yours=1 if by == "you" else 0)
    return now["motion"]


def _favourite(village):
    adults = _adults(village)
    return max(adults, key=lambda p: (sum(q.relations.get(p.id, 0) for q in adults), p.id)).id


def propose(village, key, subject=""):
    """You have put a motion down."""
    now = current(village)
    if now["motion"]:
        raise ValueError("there is already a motion down for the next meeting, and one is as many as anybody can stand")
    options = dict(possible(village))
    if key not in options:
        raise ValueError("the council cannot discuss that at the moment")
    if subject and subject not in {p.id for p in _adults(village)}:
        raise ValueError("there is nobody of that name to make a statue of")
    motion = _table(village, key, options[key], "you", subject)
    name = village.people[village.you["id"]].name if village.you else "Somebody who has not given a name"
    village.tell(f"{name} has put down a motion for the parish council: {wording(village, motion)}.", "council", 5)
    return f"Your motion is down: {wording(village, motion)}. Now you had better talk to people."


def speak(village, pid, argument, side):
    """Have a word with somebody. One a day, and once each, or it becomes a campaign."""
    now = current(village)
    motion, person = now["motion"], village.people.get(pid)
    if not motion:
        raise ValueError("there is nothing to have a word about")
    if person not in _adults(village) or person.you:
        raise ValueError("they do not have a vote")
    if argument not in words.ARGUMENTS or side not in (1, -1) or isinstance(side, bool):
        raise ValueError("that is not an argument")
    if motion["by"] == "you" and side == -1:
        raise ValueError("it would look odd to argue against your own motion")
    if now["word"] == village.minute // DAY:
        raise ValueError("you have had your word for today. Any more would be canvassing")
    if pid in motion["words"]:
        raise ValueError("you have already had a word with them, and they remember it")
    case = words.ARGUMENTS[argument]
    works = len(set(person.traits) & set(case["likes"])) - len(set(person.traits) & set(case["hates"]))
    motion["words"][pid] = side * (1.5 if works > 0 else -1.0 if works < 0 else 0.3)
    motion["yours"], now["word"] = side, village.minute // DAY
    replies = case["yes"] if works > 0 else case["no"] if works < 0 else words.UNMOVED
    return village.rng.choice(replies).format(name=person.first)


def new_day(village):
    now, rng = current(village), village.rng
    for work in [w for w in now["works"] if w["due"] <= village.minute // DAY]:
        now["works"].remove(work)
        _finish(village, work)
    if not now["motion"] and (next_meeting(village) - village.today()).days <= NOTICE:
        adults, options = [p for p in _adults(village) if not p.you], possible(village)
        if adults and options:
            keenest, stale = [], {m["key"] for m in now["minutes"][-2:]}     # some things need a rest
            for person in rng.sample(adults, min(6, len(adults))):
                for key, remove in options:
                    keenest.append((_taste(village, person, key) * (-1 if remove else 1) - 0.6 * remove - 0.9 * (key in stale), person.id, key, remove))
            _, pid, key, remove = max(keenest)
            motion = _table(village, key, remove, pid)
            person = village.people[pid]
            dice = random.Random(f"motion {village.seed} {village.minute} {pid}")
            village.tell(dice.choice(MOTIONS).format(name=person.name, motion=wording(village, motion)), "council", 5, [person])
    if now["built"] and rng.random() < 0.08:
        thing = rng.choice(now["built"])
        adults = [p for p in _adults(village) if p.id != thing["subject"]]
        if adults:
            person = rng.choice(adults)
            village.tell(rng.choice(words.PROJECTS[thing["key"]]["seen"]).format(name=person.name, whom=_whom(village, thing)), "council", 3, [person])


def _whom(village, thing):
    return village.people[thing["subject"]].name if thing["subject"] in village.people else "somebody"


# ---------------------------------------------------------------------------
# The meeting
# ---------------------------------------------------------------------------
def meet(village, there):
    """Half past eight on a Monday. Count the hands."""
    now, rng = current(village), village.rng
    motion = now["motion"]
    there = [p for p in there if village.is_adult(p) and not p.guest]
    if not motion:
        return village.tell("The parish council met, found that it had nothing to discuss, and discussed that.", "council", 3)
    if len(there) < QUORUM:
        return village.tell(f"The parish council could not vote, because only {len(there) or 'none'} of it came. The motion will be taken next month.", "council", 4)
    chair = next((p for p in there if p.job == "vicar"), min(there, key=lambda p: (p.born, p.id)))
    views = {p.id: opinion(village, p, motion) for p in there if p is not chair and not (p.you and not motion["yours"])}
    ayes, noes = [i for i, v in views.items() if v > 0], [i for i, v in views.items() if v <= 0]
    casting = len(ayes) == len(noes)
    passed = len(ayes) > len(noes) or casting and opinion(village, chair, motion) > 0
    project, remarks = words.PROJECTS[motion["key"]], []
    for side, lines in ((ayes, project["against" if motion["remove"] else "for"]), (noes, project["for" if motion["remove"] else "against"])):
        speakers = [i for i in side if not village.people[i].you]
        if speakers:
            who = max(speakers, key=lambda i: (abs(views[i]), i))
            remarks.append(dict(who=who, name=village.people[who].name, text=rng.choice(lines)))
    text = wording(village, motion)
    verdict = f"{'Carried' if passed else 'Lost'}, by {max(len(ayes), len(noes))} to {min(len(ayes), len(noes))}" if not casting else \
        f"{len(ayes)} each, so {chair.name} had the casting vote, and it was {'carried' if passed else 'lost'}"
    by = "you" if motion["by"] == "you" else village.people[motion["by"]].name if motion["by"] in village.people else "somebody who has left"
    now["minutes"].append(dict(t=village.minute, key=motion["key"], remove=motion["remove"], text=text, by=by, ayes=len(ayes), noes=len(noes), hands=dict(ayes=ayes, noes=noes, chair=chair.id), passed=passed, verdict=verdict, chair=chair.name,
                               remarks=remarks, other=rng.choice(words.OTHER_BUSINESS)))
    del now["minutes"][:-12]
    village.tell(f"The parish council voted on the motion {text}. {verdict}.", "council", 6, [chair])
    proposer = village.people.get(motion["by"]) or (village.people[village.you["id"]] if motion["by"] == "you" and village.you else None)
    if proposer:
        proposer.mood += 10 if passed else -8
        for i in rng.sample(noes, min(2, len(noes))):
            if set(village.people[i].traits) & {"proud", "grumpy"}:
                village.recall(village.people[i], proposer, -8, f"{proposer.first} and the parish council did not see eye to eye with {village.people[i].first}")
    if passed:
        now["works"].append(dict(key=motion["key"], remove=motion["remove"], subject=motion["subject"], by=by, due=village.minute // DAY + rng.randint(5, 11)))
    now["motion"] = None


def _finish(village, work):
    now, rng = current(village), village.rng
    name = label(village, work["key"], work["subject"])
    if work["remove"]:
        now["built"] = [b for b in now["built"] if b["key"] != work["key"]]
        return village.tell(f"By order of the parish council, {the(name)} went today. There is a mark on the ground, and already some regret.", "event", 7)
    now["built"].append(dict(key=work["key"], subject=work["subject"], by=work["by"], t=village.minute))
    adults = _adults(village)
    cutter = rng.choice(adults) if adults else None
    who = [cutter] if cutter else []
    village.tell(f"The village now has {name}. {words.PROJECTS[work['key']]['paid']} {words.OPENINGS_BY[village.minute // DAY % len(words.OPENINGS_BY)].format(first=cutter.name) if cutter else ''}".strip(), "event", 7, who)
    subject = village.people.get(work["subject"])
    if subject and subject.alive:
        subject.mood += 15


# ---------------------------------------------------------------------------
# For the browser
# ---------------------------------------------------------------------------
def on_the_map(village):
    return [[b["key"], label(village, b["key"], b["subject"])] for b in current(village)["built"]]


def board(village):
    now, day, today = current(village), next_meeting(village), village.today()
    away = (day - today).days
    found = dict(meets=f"{day:%A} {day.day} {day:%B}", away=away, motion=None, spoken=now["word"] == village.minute // DAY,
                 options=[dict(key=k, remove=r, text=wording(village, dict(key=k, remove=r, subject=_subject(now, k)))) for k, r in possible(village)],
                 people=sorted((dict(id=p.id, name=p.name) for p in _adults(village)), key=lambda p: p["name"]),
                 works=[dict(text=(the if w["remove"] else str)(label(village, w["key"], w["subject"])), key=w["key"], remove=w["remove"], days=max(1, w["due"] - village.minute // DAY)) for w in now["works"]],
                 built=[dict(key=b["key"], text=label(village, b["key"], b["subject"]), by=b["by"], on=_date(village, b["t"])) for b in now["built"]],
                 minutes=[dict(m, on=_date(village, m["t"])) for m in now["minutes"][::-1]])
    motion = now["motion"]
    if motion:
        voters = []
        for p in _adults(village):
            if p.you:
                continue
            view = opinion(village, p, motion)
            voters.append(dict(id=p.id, name=p.name, first=p.first, traits=[KINDS[t] for t in p.traits], leans=1 if view > 0 else -1, why=because(village, p, motion), comes=2 if keenness(village, p) >= 0.8 else 1 if keenness(village, p) >= 0.5 else 0, side="for" if view > SURE else "against" if view < -SURE else "wavering", asked=p.id in motion["words"]))
        proposer = village.people.get(motion["by"])
        found["motion"] = dict(key=motion["key"], remove=motion["remove"], said=saying(village, motion), text=wording(village, motion), mine=motion["by"] == "you", by=dict(id=proposer.id, name=proposer.name) if proposer else None,
                               voters=sorted(voters, key=lambda v: v["name"]), outlook=outlook(village, motion), arguments=[dict(key=k, text=a["text"]) for k, a in words.ARGUMENTS.items()])
    return found


def _subject(now, key):
    return next((b["subject"] for b in now["built"] if b["key"] == key), "")


def _date(village, minute):
    day = village.date_of(minute)
    return f"{day.day} {day:%B %Y}"
