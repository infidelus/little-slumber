"""
The village museum, which is one glass cabinet at the back of the hall.

Twice a week the curator takes something in. Every exhibit comes from a thing that
really happened, a few days ago. The label, however, gives the best version that was
going round by then, because the curator asked whoever tells it best.

You may point out a mistake, and the label will be put right. Or you may decide that
the village is happier with it as it is.

The museum uses dice of its own, so that nothing else depends on it.
"""
import random
import re
from datetime import date

from . import gossip, resident, words

DAY = 1440
SPACES = 12
OPEN_DAYS = (2, 5)             # Wednesdays and Saturdays
AT = 15 * 60
SETTLED = 2 * DAY              # how long a story is left to go wrong before anybody writes it on a card
STALE = 10 * DAY
KEEPSAKES = 3                  # how many exhibits you may ask the curator never to part with


def watch(village):
    """Called every ten minutes."""
    if not village.museum:
        village.museum = dict(curator="", seen=0, taken=[], shelf=[])
        for drawing, name, label in words.MUSEUM_FIRST:
            _put_out(village, drawing, name, label)
    if village.minute % DAY == AT and village.today().weekday() in OPEN_DAYS:
        _take_something_in(village)


def curator(village):
    """The same person for as long as they will do it."""
    museum = village.museum
    now = village.people.get(museum["curator"])
    if now and now.alive:
        return now
    able = [p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting]
    able.sort(key=lambda p: (-len({"proud", "tidy", "nosy"} & set(p.traits)), p.born, p.id))
    museum["curator"] = able[0].id if able else ""
    return able[0] if able else None


def _put_out(village, drawing, name, label, truth="", who="", key=""):
    museum = village.museum
    if len(museum["shelf"]) >= SPACES:
        old = next(e for e in museum["shelf"] if not e["kept"])
        museum["shelf"].remove(old)
    museum["seen"] += 1
    museum["shelf"].append(dict(id=museum["seen"], drawing=drawing, name=name, label=label, truth=truth, who=who, key=key, t=village.minute, fixed=False, kept=False))


def _best_version(story):
    """The silliest one that anybody still believes."""
    return max((story["versions"][i] for i in sorted(set(story["heard"].values()))), key=gossip.how_wrong)


def _short(name):
    """A teapot, without its history."""
    return re.split(r"[.,]", name[0].lower() + name[1:])[0]


def _sentence(village, version):
    return gossip.wording(village.people, version) + "."


def _take_something_in(village):
    museum, now = village.museum, village.minute
    if not curator(village):
        return
    out = {e["key"] for e in museum["shelf"]}
    for gone in village.thawed[::-1]:
        recent = (village.today() - date.fromisoformat(gone["on"])).days < STALE // DAY
        if recent and gone.get("nose") == "carrot" and "snowman" not in out and f"snowman {gone['on']}" not in museum["taken"]:
            museum["taken"].append(f"snowman {gone['on']}")
            return _announce(village, "carrot", "A carrot", f"All that is left of {gone['name']}, who was a snowman, and well liked.", key="snowman")
    ready = [s for s in village.stories if SETTLED <= now - s["t"] < STALE and s["id"] not in museum["taken"]
             and s["versions"][0]["key"] in words.MUSEUM_OBJECTS and s["versions"][0]["key"] not in out]
    if not ready:
        return
    dice = random.Random(f"museum {village.seed} {now // DAY}")
    # The curator likes a good story, and does not ask where it has been.
    story = max(ready, key=lambda s: (gossip.how_wrong(_best_version(s)) + dice.random() * 3, s["id"]))
    museum["taken"].append(story["id"])
    drawing, name = words.MUSEUM_OBJECTS[story["versions"][0]["key"]]
    told, truth = _sentence(village, _best_version(story)), _sentence(village, story["versions"][0])
    if story.get("invented"):
        truth = "None of this ever happened. Nobody can say where the exhibit came from."
    _announce(village, drawing, name, told, truth if truth != told else "", _best_version(story)["who"], story["versions"][0]["key"])


def _announce(village, drawing, name, label, truth="", who="", key=""):
    del village.museum["taken"][:-40]
    _put_out(village, drawing, name, label, truth, who, key)
    keeper = curator(village)
    village.tell(words.MUSEUM_NEWS[village.museum["seen"] % len(words.MUSEUM_NEWS)].format(name=_short(name), curator=keeper.name), "village", 3, [keeper])


# ---------------------------------------------------------------------------
# Visiting it
# ---------------------------------------------------------------------------
def _exhibit(village, number):
    found = [e for e in (village.museum or {}).get("shelf", []) if e["id"] == number and type(number) is int]
    if not found:
        raise ValueError("that is not here any more. It has been given back, or eaten")
    return found[0]


def speak_up(village, do, number):
    e = _exhibit(village, number)
    keeper = curator(village)
    name = keeper.first if keeper else "Nobody"
    if do == "correct":
        if not e["truth"] or e["fixed"]:
            raise ValueError("there is nothing wrong with that label, as far as anybody knows")
        e["fixed"] = True
        person = village.people.get(e["who"])
        if person and person.alive:
            person.mood += 8
            resident.noticed(village, person, 7, f"{{me}} had the label in the museum put right for {person.first}")
            village.tell(f"The label on {_short(e['name'])} in the museum has been put right. {person.name} says that it is about time.", "village", 3, [person])
        return words.MUSEUM_CORRECTED[e["id"] % len(words.MUSEUM_CORRECTED)].format(first=name)
    if do == "keep":
        if not e["kept"] and sum(x["kept"] for x in village.museum["shelf"]) >= KEEPSAKES:
            raise ValueError(f"{name} will only promise to keep {KEEPSAKES} things. Let one of them go first")
        e["kept"] = not e["kept"]
        return f"{name} has put a small gold star on it. It will not be going anywhere." if e["kept"] else f"{name} has taken the star off, and looked relieved."
    raise ValueError("please do not touch the glass")


def _comments(village):
    """What people have put in the visitors' book this week."""
    week = (village.minute // DAY + village.start.toordinal()) // 7
    dice = random.Random(f"visitors {village.seed} {week}")
    able = [p for p in village.living() if p.age(village.today()) >= 6 and not p.you and p.traits]
    said = []
    for p in dice.sample(able, min(len(able), 12)):
        text = next((words.MUSEUM_COMMENTS[t] for t in p.traits if words.MUSEUM_COMMENTS[t] not in [s["text"] for s in said]), "")
        if text and len(said) < 3:
            said.append(dict(id=p.id, name=p.name, text=text))
    return said


def page(village):
    museum = village.museum
    if not museum:
        return dict(shelf=[], comments=[], curator=None)
    keeper = curator(village)
    return dict(curator=dict(id=keeper.id, name=keeper.name) if keeper else None, spaces=SPACES, comments=_comments(village),
                shelf=[dict(id=e["id"], drawing=e["drawing"], name=e["name"], label=e["truth"] if e["fixed"] else e["label"], legend=e["label"] if e["fixed"] else "",
                            truth="" if e["fixed"] else e["truth"], kept=e["kept"], since=_when(village, e["t"])) for e in museum["shelf"]])


def _when(village, minute):
    day = village.date_of(minute)
    return f"{day.day} {day:%B}"
