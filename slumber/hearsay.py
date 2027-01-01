"""The family tree of a rumour.

The gossip page follows one story back to what really happened. This is all of it: everybody who got it wrong, what they changed,
and who went away believing them. You can go round and put people right, a few a day, if they'll listen.
"""
import random

from . import gossip, resident

A_DAY = 3                    # people to put right in a day. After that you're as bad as they are
DAY = 1440
WHAT = {"who": "got the wrong person", "did": "made it sound a bit worse", "thing": "made it a bit bigger", "tail": "put a bit on the end"}
YES = ["“Oh,” says {a}. “That’s not nearly as good.”", "{a} says that it did sound unlikely.", "{a} thanks you, and looks disappointed.", "“I said that it couldn’t be right,” says {a}, who hadn’t."]
NO = ["{a} says that you’ve obviously only heard half of it.", "“That’s what they want you to think,” says {a}.", "{a} prefers it the other way.", "{a} had it from {b}, and {b} ought to know."]


def _find(village, number):
    story = next((s for s in village.stories if type(number) is int and s["id"] == number), None)
    if not story:
        raise ValueError("everybody’s forgotten about that one")
    return story


def _kind(version, before):
    return "who" if version["who"] != before["who"] else "did" if version["did"] != before["did"] else "thing" if version["thing"] != before["thing"] else "tail"


def _same(people, versions):
    """Some slips don't change a word. For each version, the earliest one up the tree that says the very same thing."""
    same = []
    for n, v in enumerate(versions):
        same.append(same[v["parent"]] if n and gossip.wording(people, v) == gossip.wording(people, versions[v["parent"]]) else n)
    return same


def _left(village):
    """How many more people you can put right today. Each story remembers who you've tried."""
    return A_DAY - sum(day == village.minute // DAY for s in village.stories for _, day in s.get("tried", []))


def _asleep(village, person):
    return person.activity == "asleep"


def _why_not(village, story, person):
    if [person.id, village.minute // DAY] in story.get("tried", []):
        return f"{person.first} has heard enough about it from you for one day"
    return f"{person.first}’s asleep" if _asleep(village, person) else ""


def tree(village, number):
    """Every version there's been, and who believes it."""
    story, people = _find(village, number), village.people
    believe, same = {}, _same(people, story["versions"])
    for who, n in story["heard"].items():
        p = people.get(who)
        if p and p.alive and not (p.left or p.guest):
            believe.setdefault(same[n], []).append(dict(id=p.id, first=p.first, name=p.name, you=bool(p.you), why=_why_not(village, story, p)))
    kept = [n for n in range(len(same)) if same[n] == n]
    versions = []
    for n in kept:
        v = story["versions"][n]
        before = story["versions"][v["parent"]] if n else None
        name = lambda i: dict(id=i, first=people[i].first, name=people[i].name) if i in people else None
        when = village.date_of(v["t"])
        versions.append(dict(n=len(versions), parent=kept.index(same[v["parent"]]) if n else -1, text=gossip.wording(people, v), by=name(v["by"]), to=name(v["to"]), changed="" if not n else WHAT[_kind(v, before)], when=f"{when:%A} at {village.clock(v['t'])}",
                             wrong=gossip.how_wrong(v) + 2 * (v["who"] != story["who"]), believe=believe.get(n, [])))
    left = _left(village)
    return dict(id=story["id"], owner=story["who"], versions=versions, wildest=kept.index(same[gossip.wildest(story)]), invented=bool(story.get("invented")), left=max(0, left), heard=len(story["heard"]), of=len(village.living()))


def put_right(village, number, who):
    """Tell somebody what really happened. They might not thank you for it."""
    story = _find(village, number)
    person = village.people.get(who) if type(who) is str else None
    if not person or not person.alive or person.left or person.guest or person.you or not _same(village.people, story["versions"])[story["heard"].get(who, 0)]:
        raise ValueError("there’s nothing to put right")
    if story.get("invented"):
        raise ValueError("it was you that started it")
    why = _why_not(village, story, person)
    if why:
        raise ValueError(why)
    if _left(village) <= 0:
        raise ValueError("that’s enough for one day. People are starting to talk about you")
    day, version = village.minute // DAY, story["versions"][story["heard"][who]]
    dice = random.Random(f"putting right {village.seed} {number} {who} {day}")
    chance = .65 + .2 * ("honest" in person.traits) + .1 * ("kind" in person.traits) - .2 * ("nosy" in person.traits) - .15 * ("chatty" in person.traits)
    right = dice.random() < chance
    first = not story.get("tried")
    story["tried"] = [*story.get("tried", []), [who, day]]
    teller = village.people.get(version["by"])
    said = dice.choice([line for line in (YES if right else NO) if teller and teller is not person or "{b}" not in line]).format(a=person.first, b=teller.first if teller else "")
    if right:
        story["heard"][who] = 0
        for one in dict.fromkeys((story["who"], version["who"])):              # and anybody who'd been getting the blame
            p = village.people.get(one)
            if p and p.alive and not (p.left or p.you) and (first or one != story["who"]):
                resident.noticed(village, p, 2, "{me} told somebody what had really happened")
    return dict(right=right, text=said)
