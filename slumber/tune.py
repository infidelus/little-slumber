"""
The tune.

One morning in March somebody hears an advertisement on the wireless, and can't get it out
of their head. They hum it. Whoever they talk to may go away with it, and hum it to
somebody else. Nobody is given it by dice alone: it only goes from one person to another
when those two really are having a conversation.

It goes slightly wrong on the way. Each time that it is passed on, one note or one word may
change, and never more than one. So two people with nearly the same version got it from
nearly the same place, and that is how it can be followed back to whoever started it. Some
people remember where they got it. Others are sure that they have always known it.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import resident
from .people import JOBS

DAY = 1440
FIRST, LAST = 1, 8                      # March
LASTS = 10                              # days
OVER_IT = 4 * DAY                       # how long somebody goes on giving it to other people
CATCHING = ((5, .22), (12, .07), (99, .04))      # how likely one conversation is to do it, while fewer people than this have it. It is freshest at the start
SLIPS = .8
FORGETS, EARLY = .45, .85               # how many people can’t remember where they got it, and how many of those who had it first-hand
NOTES, HIGHEST = 8, 7
WHERE = {"green": "on the green", "pond": "by the pond", "wood": "in the wood", "bridge": "on the bridge", "field": "in Far Field", "allotments": "at the allotments", "churchyard": "in the churchyard", "church": "in church", "pub": "in the pub", "shop": "in the shop",
         "bakery": "in the bakery", "school": "at school", "hall": "in the hall", "surgery": "in the waiting room", "farm": "at the farm"}

# What it was an advertisement for, and how each bit of it can be misheard. What was really sung comes first.
SONGS = [
    dict(about="custard powder", slots=[["Barker’s", "Parker’s", "Barking", "Marcus’s", "Darker"], ["custard", "mustard", "buzzard", "bustard", "clusters"], ["thick", "sick", "quick", "brick", "tick"], ["and hot,", "and shot,", "a lot,", "or not,", "in a pot,"], ["on the spot", "in a knot", "off the cot", "in the slot", "on a yacht"]]),
    dict(about="furniture polish", slots=[["Kendal’s", "Wendy’s", "Candle", "Handle", "Randall’s"], ["polish", "porridge", "college", "knowledge", "cottage"], ["makes", "shakes", "bakes", "takes", "rakes"], ["it shine,", "it mine,", "the swine,", "a line,", "the pine,"], ["every time", "in the wine", "on the Tyne", "under nine", "half past nine"]]),
    dict(about="slippers", slots=[["Norman’s", "Doorman’s", "Gorman’s", "Walkman", "Norma’s"], ["slippers", "kippers", "flippers", "clippers", "skippers"], ["warm", "swarm", "storm", "adorn", "form"], ["your toes,", "your nose,", "your clothes,", "the rows,", "the crows,"], ["when it snows", "goodness knows", "in the rose", "I suppose", "when he goes"]]),
]
FORGOT = ["I don’t know. I’ve always known it, haven’t I?", "Nobody gave it to me. I woke up with it.", "Do you know, I’ve no idea. It was just there, like damp.", "I made it up. I’m almost sure that I made it up.", "I’d rather not think about it. I’d nearly stopped."]
TALK = [["What’s that you’re humming, {b}?", "I’m not humming.", "You are, {a}. I mean, I am. Oh, no."],
        ["{b}, do you know the one that goes dum, dum, de dum?", "Don’t. I’d only just got rid of it.", "How does it end?", "It doesn’t, {a}. That’s the trouble."],
        ["You’ve got the words wrong, {b}.", "I haven’t. You have.", "Mine make sense, {a}.", "Do they?"]]


def sung(song, version):
    return " ".join(slot[n] for slot, n in zip(SONGS[song]["slots"], version["words"]))


def apart(one, other):
    """How many notes and words are different."""
    return sum(a != b for a, b in zip(one["notes"] + one["words"], other["notes"] + other["words"]))


def _slip(dice, version):
    """The same again, with one thing wrong with it."""
    new = dict(notes=version["notes"][:], words=version["words"][:])
    if dice.random() < .55:
        n = dice.randrange(len(new["words"]))
        new["words"][n] = dice.choice([w for w in range(5) if w != new["words"][n]])
    else:
        n = dice.randrange(NOTES)
        new["notes"][n] = dice.choice([p for p in range(max(0, new["notes"][n] - 2), min(HIGHEST, new["notes"][n] + 2) + 1) if p != new["notes"][n]])
    return new


def _compose(dice):
    notes = [dice.choice([0, 2, 4])]
    while len(notes) < NOTES - 1:
        step = dice.choice([-2, -1, -1, 0, 1, 1, 2, 3])
        if 0 <= notes[-1] + step <= HIGHEST:
            notes.append(notes[-1] + step)
    return notes + [dice.choice([0, 0, 4, 7])]


def current(village):
    return village.tune["now"] if village.tune else None


def _may_have_it(village, p):
    return village.is_adult(p) and not (p.you or p.guest or p.visiting)


def watch(village):
    """Every ten minutes."""
    now, today, time = current(village), village.today(), village.minute % DAY
    if now and village.minute >= now["ends"]:
        return _worn_off(village)
    if now or today.month != 3 or (village.tune and village.tune["year"] == today.year) or not 8 * 60 <= time < 11 * 60:
        return None
    dice = random.Random(f"tune {village.seed} {today.year}")
    if not dice.randint(FIRST, LAST) <= today.day <= LAST + 3:
        return None
    # Somebody who sees a lot of people.
    sociable = ("shop", "pub", "bakery", "rounds", "school", "surgery")
    ready = [p for p in sorted(village.living(), key=lambda p: p.id) if _may_have_it(village, p) and p.place and p.activity != "asleep"]
    ready = [p for p in ready if p.job and JOBS[p.job][1] in sociable] or ready
    if not ready:
        return None
    first, version = dice.choice(ready), dict(notes=_compose(dice), words=[0] * 5)
    village.tune = village.tune or dict(now=None, year=0, past=[])
    village.tune.update(year=today.year, now=dict(year=today.year, song=today.year % len(SONGS), first=first.id, ends=(village.minute // DAY + LASTS) * DAY + 9 * 60, told=[], asked=[], found=False,
                                                  sung={first.id: dict(version, source="", t=village.minute, place=first.place)}))
    village.tell("Somebody in the village has got a tune stuck in their head, and is humming it.", "tune", 5)


def overheard(village, a, b):
    """Two people are talking. One of them may be humming, and then there are two."""
    now = current(village)
    if not now or (a.id in now["sung"]) == (b.id in now["sung"]):
        return
    giver, other = (a, b) if a.id in now["sung"] else (b, a)
    had = now["sung"][giver.id]
    if not _may_have_it(village, other) or village.minute - had["t"] > OVER_IT or village.minute - had["t"] < 60:
        return
    dice = random.Random(f"hum {village.seed} {village.minute} {giver.id} {other.id}")
    if dice.random() > next(chance for many, chance in CATCHING if len(now["sung"]) < many or many == 99) * (1.5 if "chatty" in giver.traits else 1):
        return
    version = dict(notes=had["notes"][:], words=had["words"][:])
    if dice.random() < SLIPS:
        version = _slip(dice, version)
    now["sung"][other.id] = dict(version, source=giver.id, t=village.minute, place=giver.place)
    if set(other.traits) & {"grumpy", "tidy"}:
        village.recall(other, giver, -5, f"{giver.first} gave {other.first} that tune")
    many = len(now["sung"])
    for number, text in ((10, "Ten people are now humming the same tune, or they say that it is the same. No two of them agree about the words."),
                         (22, f"More than twenty people have got the tune now. {other.name} was the latest, and is not pleased.")):
        if many >= number and number not in now["told"]:
            now["told"].append(number)
            village.tell(text, "tune", 6, [other] if number > 10 else [])


def _worst(village, now):
    """Whoever has got furthest from what was on the wireless, with the words counting for most."""
    start = now["sung"][now["first"]]
    return max((i for i in now["sung"]), key=lambda i: (sum(now["sung"][i]["words"][n] != w for n, w in enumerate(start["words"])), apart(start, now["sung"][i]), i))


def _worn_off(village):
    now = current(village)
    many, versions = len(now["sung"]), len({(*v["notes"], *v["words"]) for v in now["sung"].values()})
    worst = village.people[_worst(village, now)]
    village.tell(f"The tune has worn off. At the last count {many} {'people were' if many != 1 else 'person was'} humming it, {f'in {versions} different versions' if versions > 1 else 'and nobody had joined in' if many == 1 else 'and all of them had it the same'}. {worst.name} had it as \u201c{sung(now['song'], now['sung'][worst.id])}\u201d, and could not say what that meant.", "tune", 6, [worst])
    village.tune["past"].append(dict(year=now["year"], many=many, versions=versions, first=village.people[now["first"]].name if now["found"] else "", asked=len(now["asked"]), line=sung(now["song"], now["sung"][worst.id])))
    del village.tune["past"][:-20]
    village.tune["now"] = None


def talk(village):
    now = current(village)
    return TALK if now and len(now["sung"]) >= 6 else []


# -- finding out where it came from ----------------------------------------------------------
def _forgetful(village, now, person):
    if person == now["first"]:
        return False
    chance = EARLY if now["sung"][person]["source"] == now["first"] else FORGETS
    return random.Random(f"forgets {village.seed} {now['year']} {person}").random() < chance


def _answer(village, now, person):
    """What somebody says when you ask them where they got it."""
    one = now["sung"][person]
    if person == now["first"]:
        return dict(who=person, kind="first", said=f"All right. It was me. It was on the wireless, and it’s for {SONGS[now['song']]['about']}. I only sang it once.")
    if _forgetful(village, now, person):
        return dict(who=person, kind="forgot", said=random.Random(f"says {village.seed} {person}").choice(FORGOT))
    giver = village.people[one["source"]]
    return dict(who=person, kind="from", source=giver.id, said=f"I got it from {giver.first}, {WHERE.get(one['place'], 'at ' + village.place_name(one['place']))}, on {village.date_of(one['t']):%A}. I was perfectly all right until then.")


def ask(village, person):
    now = current(village)
    if not now:
        raise ValueError("nobody is humming anything")
    if type(person) is not str or person not in now["sung"]:
        raise ValueError("they haven’t got it, and it would be unkind to give it to them")
    if now["found"]:
        raise ValueError("you know who it was already")
    if person not in now["asked"]:
        now["asked"].append(person)
    if person == now["first"]:
        now["found"] = True
        asked, first = len(now["asked"]), village.people[person]
        resident.noticed(village, first, -6 if set(first.traits) & {"proud", "grumpy"} else 6, f"{{me}} told everybody that it was {first.first} who had started the tune")
        village.tell(f"It was {first.name} who started the tune. It turns out to be an advertisement for {SONGS[now['song']]['about']}, and it went \u201c{sung(now['song'], now['sung'][person])}\u201d. Nobody else had it quite right.".replace(" Nobody else had it quite right.", "" if any(i != person and apart(now["sung"][person], v) == 0 for i, v in now["sung"].items()) else " Nobody else had it quite right."),
                     "tune", 7, [first])
        return f"You have found out who started it, after asking {asked} {'people' if asked != 1 else 'person'}."
    return ""


# -- for the browser -------------------------------------------------------------------------
def on_the_map(village):
    """Who is humming at the moment."""
    now = current(village)
    return [i for i, v in now["sung"].items() if village.people[i].alive and village.minute - v["t"] < OVER_IT] if now else []


def page(village):
    now, book = current(village), village.tune or {}
    found = dict(on=bool(now), past=book.get("past", [])[::-1])
    if not now:
        return found
    people = []
    for i, v in sorted(now["sung"].items(), key=lambda item: (village.people[item[0]].first, item[0])):
        p = village.people[i]
        people.append(dict(id=i, name=p.name, first=p.first, notes=v["notes"], words=[slot[n] for slot, n in zip(SONGS[now["song"]]["slots"], v["words"])], here=p.alive))
    found.update(people=people, answers=[_answer(village, now, i) for i in now["asked"]], found=now["found"], tree=None)
    if now["found"]:
        found["tree"] = [dict(id=i, source=v["source"], apart=apart(now["sung"][now["first"]], v)) for i, v in sorted(now["sung"].items(), key=lambda item: item[1]["t"])]
        found["worst"] = _worst(village, now)
    return found
