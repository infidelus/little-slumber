"""
Meddling: the three small ways you can interfere, once per village day.

You can start a rumour, invite two people to tea, or leave a pie on a doorstep.
None of them does anything by magic. The rumour spreads (or doesn't) like any
other, the tea is a real appointment, and the pie sets somebody wondering.
"""
import random

from . import gossip, words

DAY = 1440


def may_meddle(village):
    return village.last_meddle != village.minute // DAY


def _spend(village):
    village.last_meddle = village.minute // DAY


def rumours_about(village, subject):
    """The things you could plausibly say about somebody at this time of year."""
    season = village.season()
    choices = []
    for incident in words.INCIDENTS:
        needs = incident.get("needs", {})
        if season in needs.get("season", [season]) and (not needs.get("adult") or village.is_adult(subject)):
            choices.append(dict(key=incident["key"], text=f"{incident['did'][0]} {incident['thing'][0]}"))
    return choices


def rumours_today(village, subject):
    """Two dozen of them, and a different two dozen tomorrow. Your own (see mine.py) are always there."""
    everything = rumours_about(village, subject)
    yours = [r for r in everything if r["key"].startswith("mine: ")]
    others = [r for r in everything if r not in yours]
    dice = random.Random(f"rumours {village.seed} {village.minute // DAY} {subject.id}")
    picked = [r["key"] for r in dice.sample(others, min(24, len(others)))]
    return yours + [r for r in others if r["key"] in picked]


def whisper(village, listener, subject, key):
    """Tell one person something about another. What happens next is up to them."""
    if not may_meddle(village) or listener is subject or key not in [r["key"] for r in rumours_about(village, subject)]:
        return None
    incident = next(i for i in words.INCIDENTS if i["key"] == key)
    story = gossip.new_story(village, incident, subject, [listener])
    # Unlike a true story, the person it is about has not heard it yet.
    del story["heard"][subject.id]
    story["invented"] = True
    _spend(village)
    return f"You mentioned it to {listener.first}, in passing. Now we wait."


def invite_to_tea(village, a, b):
    """Send two people the same invitation, each apparently from the other."""
    if not may_meddle(village) or a is b or not (village.is_adult(a) and village.is_adult(b)):
        return None
    now, start = village.minute % DAY, 15 * 60 + 30
    day = village.minute // DAY + (0 if now < start - 60 else 1)
    tea = dict(key="tea", name="tea for two", place="bakery", start=start, end=start + 60, keen=0, grand=False,
               going=[a.id, b.id], day=day)
    if day == village.minute // DAY:
        village.events.append(tea)
    else:
        village.invitations.append(tea)
    _spend(village)
    when = "this afternoon" if day == village.minute // DAY else "tomorrow"
    return f"Two notes have been delivered. {a.first} and {b.first} are expected at the bakery at half past three {when}."


def tea_is_over(village, event):
    """An hour is a long time to spend over one teacake."""
    a, b = (village.people[i] for i in event["going"])
    if not (a.alive and b.alive):
        return
    if a.place != event["place"] or b.place != event["place"]:
        late = b if a.place == event["place"] else a
        village.tell(f"A table for two was laid at the bakery, but {late.name} never came.", "tea", 4, [a, b])
        return
    from .people import compatibility
    match = compatibility(a, b) + village.rng.gauss(0.6, 1.5)
    for one, other in ((a, b), (b, a)):
        village.adjust(one, other, match * 5)
        if match > 1.5:
            village.recall(one, other, 6, f"{a.first} and {b.first} had tea and laughed until closing")
        elif match <= -0.8:
            village.recall(one, other, -6, f"{a.first} and {b.first} had that dreadful tea")
    rng = village.rng
    if match > 1.5:
        text = rng.choice(["{a} and {b} had tea together, and stayed until the chairs were put up.",
                           "{a} and {b} had tea together. Somebody laughed so hard that a scone was lost."])
    elif match > -0.8:
        text = rng.choice(["{a} and {b} had tea together. The weather was discussed in full.",
                           "{a} and {b} had tea together. Each thought the other had arranged it."])
    else:
        text = rng.choice(["{a} and {b} had tea together. The silence could have been sliced and buttered.",
                           "{a} and {b} had tea together. Jam before cream was mentioned, and it went downhill from there."])
    village.tell(text.format(a=a.name, b=b.name), "tea", 5, [a, b])
    village._check_bond(a, b)


def leave_a_pie(village, person):
    """A kindness with no name on it. People do like to guess, though."""
    if not may_meddle(village):
        return None
    others = [q for q in village.living() if q.home != person.home and village.is_adult(q)]
    others.sort(key=lambda q: person.relations.get(q.id, 0) + village.rng.uniform(-25, 25))
    guess = others[-1]
    person.mood += 15
    village.adjust(person, guess, 14)
    filling = {"winter": "mince", "spring": "rhubarb", "summer": "gooseberry", "autumn": "blackberry and apple"}
    village.tell(f"{person.name} found a {filling[village.season()]} pie on the doorstep, and is quite sure it was "
                 f"from {guess.name}. {guess.first} knows nothing about any pie, but accepted the thanks.",
                 "pie", 5, [person, guess])
    _spend(village)
    return f"The pie is on the step. {person.first} has drawn conclusions."
