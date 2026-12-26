"""The list on the doormat: ten things to do when you have just moved in.

Somebody has written down how it is done here, and pushed it through your door. Nothing on the list is a game. It is
all ordinary life, and it is ticked off whether or not you were looking at the list at the time, so somebody who has
lived here for years will find that most of it is done already. Each tick brings forward the day when you will be
thought of as local. When there are eight, the village does something about it.

Looking at the list changes nothing. The ticking is done by watch(), every ten minutes.
"""

import random

from . import resident

DAY = 1440
ENOUGH = 8                     # ticks, before you count as having settled in
HELLOS = 3
SOONER = 2                     # years, for every tick

# What it says, what to press, where that goes, and what has been written next to it once it is done.
THINGS = {
    "hello": ("Say something to three different people. It does not much matter what.", "See who is about", "people", "Done. One of them said it back."),
    "pub": ("Be seen in the pub. You needn’t enjoy it.", "Go to the pub", "go pub", "Seen."),
    "shop": ("Buy something small at the shop, and stay too long.", "Go to the shop", "go shop", "They have your measure."),
    "dog": ("Get a dog. People will talk to a dog who would never talk to you.", "", "", "Everybody knows its name. Yours will follow."),
    "heard": ("Hear something about somebody. Ask people if there is any news.", "See who is about", "people", "And you kept a straight face."),
    "talked": ("Be talked about. There is no need to do anything.", "", "", "It was bound to happen."),
    "favour": ("Do somebody a good turn, when they come to the door.", "Look at your mantelpiece", "favours", "That will be all round the village."),
    "post": ("Write to somebody, and read what comes back.", "Write a letter", "letters", "A proper letter, too."),
    "event": ("Turn up to something. There is generally something on, and generally a raffle.", "Go to the hall", "go hall", "You were counted."),
    "friend": ("Make one friend. That is all that anybody really has time for.", "Ask somebody to tea", "company", "There. It wasn’t so hard."),
}
PRESENTS = ["a marrow", "half a fruit cake", "a jar of something that has set", "a cushion with a duck on it", "a map of the parish, with their own house in the middle"]


def _friendly(village, me):
    return any(bond["kind"] != "feud" and me.id in key.split("|") for key, bond in village.bonds.items())


def _at_something(village, me):
    now = village.minute % DAY
    return any(me.place == event["place"] and event["start"] <= now < event["end"] for event in village.events)


def _so(village, me):
    """What there is to show for it at this moment."""
    post = village.post["letters"] if village.post else []
    return dict(hello=len(village.you["spoken"]) >= HELLOS, pub=me.place == "pub", shop=me.place == "shop", dog=bool(me.dog),
                heard=any(me.id in s["heard"] and s["who"] != me.id for s in village.stories),
                talked=any(s["versions"][version]["who"] == me.id and who != me.id for s in village.stories for who, version in s["heard"].items()),
                favour=bool(village.favours and village.favours["you"] == me.id and village.favours["shelf"]),
                post=any(letter["answer"] and letter["read"] for letter in post), event=_at_something(village, me), friend=_friendly(village, me))


def ticked(village):
    """The keys of everything that has been done, whether or not anybody has got round to ticking it."""
    before, me = village.you.get("ticks", []), resident.you(village)
    return before if not me.alive else before + [key for key, done in _so(village, me).items() if done and key not in before]


def is_open(village):
    return bool(village.you) and resident.you(village).alive and "settled" not in village.you


def watch(village):
    """Tick things off, and see whether that is enough."""
    if not village.you or not resident.you(village).alive:
        return
    village.you["ticks"] = ticked(village)
    if len(village.you["ticks"]) < ENOUGH or "settled" in village.you:
        return
    me, dice = resident.you(village), random.Random(f"settled {village.seed} {village.you['id']}")
    near = [p for p in village.living() if village.is_adult(p) and p is not me and not (p.guest or p.visiting)]
    if not near:
        return
    giver = max(near, key=lambda p: (p.relations.get(me.id, 0), p.id))
    village.you["settled"] = dict(t=village.minute, by=giver.id, present=dice.choice(PRESENTS))
    for p in near:
        village.adjust(p, me, 5)
    village.tell(f"{me.name} has settled in. There was no fuss. {giver.name} left {village.you['settled']['present']} on the step, and somebody has stopped saying “the new one”.", "resident", 7, [me, giver])


def about(village):
    """Some people who are up, and who haven't heard from you today, with the nearest first."""
    me, today = resident.you(village), village.today()
    if not me.alive:
        return []
    able = [p for p in village.living() if p is not me and p.age(today) >= 5 and p.activity not in ("asleep", "at school") and resident.may_talk(village, p)]
    able.sort(key=lambda p: (abs(p.x - me.x) + abs(p.y - me.y), p.id))
    return [dict(id=p.id, name=p.name, doing=p.activity, place=village.place_name(p.place) if p.place else "") for p in able[:4]]


def page(village):
    """The list, for the page about you."""
    done, settled = ticked(village), village.you.get("settled")
    rows = []
    for key, (text, see, goes, after) in THINGS.items():
        if key == "hello" and key not in done:
            text += f" ({len(village.you['spoken'])} so far.)" if village.you["spoken"] else ""
        rows.append(dict(key=key, text=text, done=key in done, see="" if key in done else see, goes=goes, after=after if key in done else ""))
    return dict(rows=rows, done=len(done), enough=ENOUGH, sooner=SOONER * len(done),
                settled=dict(by=village.people[settled["by"]].name, id=settled["by"], present=settled["present"]) if settled else None)
