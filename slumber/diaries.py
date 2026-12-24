"""
Private diaries. About one villager in three keeps one, and you can find out which.

A diary is written up last thing at night, from what really happened to its owner
that day. So this is where you will find out what Amina actually did to the
bluebells, and which of two people who never speak would rather like to.

Reading somebody's diary leaves it very slightly to one side of where it was.
They notice. Do it too often and it will not be there next time.

The diaries use dice of their own, so that nothing else depends on them.
"""
import random

from . import words

DAY = 1440
BEDTIME = 23 * 60 + 50
PAGES = 10                     # how many days are kept
KEEPS_ONE = 0.34
PATIENCE = 3                   # days on which it may be read, in any week, before it is hidden
HIDDEN = 7                     # days


def keeps_one(village, person):
    if not person.alive or person.guest or person.you or person.visiting or person.age(village.today()) < 7:
        return False
    return random.Random(f"keeps a diary {village.seed} {person.id}").random() < KEEPS_ONE


def watch(village):
    """Called every ten minutes. Everybody writes theirs up at the same time, which is why the lights are on."""
    if village.minute % DAY != BEDTIME:
        return
    for pid in [pid for pid in village.diaries if not village.people[pid].alive]:
        del village.diaries[pid]                 # some things are nobody else's business
    for person in village.living():
        if keeps_one(village, person):
            if person.id not in village.diaries:
                taken = [b["where"] for b in village.diaries.values()]
                free = [w for w in words.DIARY_PLACES if w not in taken] or words.DIARY_PLACES
                village.diaries[person.id] = dict(pages=[], read=[], hidden=-1, where=random.Random(f"where {village.seed} {person.id}").choice(free))
            book = village.diaries[person.id]
            book["pages"].append([village.minute, _write_up(village, person, book)])
            del book["pages"][:-PAGES]


# ---------------------------------------------------------------------------
# Writing it
# ---------------------------------------------------------------------------
def _write_up(village, person, book):
    dice, day = random.Random(f"diary {village.seed} {person.id} {village.minute // DAY}"), village.minute // DAY
    before = " ".join(text for _, text in book["pages"])
    child = person.age(village.today()) < 13

    def pick(options, **names):
        """Something that they have not written lately, if there is anything left."""
        ready = [o.format(**names) for o in options]
        return dice.choice([r for r in ready if r not in before] or ready)

    lines = []
    if day in book["read"]:
        book["read"] = [d for d in book["read"] if day - d < 7]
        if len(book["read"]) >= PATIENCE:
            book.update(hidden=day + HIDDEN, read=[])
            return pick(words.DIARY_HIDING)
        lines.append(pick(words.DIARY_SUSPICION[min(len(book["read"]), 2) - 1]))
    lines += _the_day(village, person, day, dice, pick)
    if not child and (guilty(village, person, day) or dice.random() < 0.05):
        lines.append(pick(words.DIARY_GUILT))     # the innocent have things on their minds too
    if not child and len(lines) < 4:
        other = _sweet_on(village, person)
        if other and dice.random() < 0.4:
            lines.append(pick(words.DIARY_FOND, first=other.first, them=other.them))
        else:
            cross = [q for q in village.living() if person.relations.get(q.id, 0) < -25 and q.home != person.home]
            if cross and dice.random() < 0.3:
                lines.append(pick(words.DIARY_CROSS, first=min(cross, key=lambda q: person.relations[q.id]).first))
    if len(lines) < 2 or len(lines) < 4 and dice.random() < 0.4:
        lines.append(pick(words.DIARY_CHILD if child else [t for trait in person.traits for t in words.DIARY_MUSINGS[trait]]))
    if len(lines) < 2:
        lines.insert(0, pick(_weather(village)))
    return " ".join(lines)


def guilty(village, person, day):
    """Whether they were the one who was up in the night, taking something that was not theirs."""
    return any(c["culprit"] == person.id and c["found"] // DAY == day for c in village.cases[-2:])


def _weather(village):
    sky = village.weather
    if sky["snow"] > 2:
        return words.DIARY_WEATHER["snow"]
    for kind in ("storm", "rain", "fog", "drizzle"):
        if kind in (sky["am"], sky["pm"]):
            return words.DIARY_WEATHER[kind]
    return words.DIARY_WEATHER["cold" if sky["temp"] < 4 else "warm" if sky["temp"] > 20 else "nothing"]


def _the_day(village, person, day, dice, pick):
    """What happened to them today, with the most embarrassing first."""
    found = []
    if today_is(village, person):
        found.append(pick(words.DIARY_BIRTHDAY, age=person.age(village.today())))
    for event in village.events:
        if event["key"] == "wedding" and person.id in event.get("pair", []):
            found.append("I got married today. It all went very well, and there was a ham.")
    for story in village.stories:
        if story["who"] != person.id or story.get("invented"):
            continue
        truth = "I " + _wording(story["versions"][0])
        if story["t"] // DAY == day:
            others = [m[3] for m in person.memories if m[0] == story["t"]]
            text = truth + "."
            kind = next((village.people[m[1]].first for m in person.memories if m[0] == story["t"] and " was kind when " in m[3]), "")
            rude = next((village.people[m[1]].first for m in person.memories if m[0] == story["t"] and " laughed when " in m[3]), "")
            if kind:
                text += " " + pick(words.DIARY_KINDNESS, first=kind)
            if rude:
                text += " " + pick(words.DIARY_LAUGHED, first=rude)
            if not others:
                text += " " + pick(words.DIARY_UNSEEN if len(story["heard"]) == 1 else words.DIARY_SEEN)
            found.append(text)
        elif story["confronted"] and any(m[0] // DAY == day and "went about saying that" in m[3] for m in person.memories):
            memory = next(m for m in person.memories[::-1] if m[0] // DAY == day and "went about saying that" in m[3])
            said = memory[3].split("went about saying that ", 1)[1]
            told = f"{village.people[memory[1]].first} has been going about saying that \u201c{said}\u201d."
            if not any(told in f for f in found) and _same(village, story, memory):
                found.append(f"{told} For the record, {truth}. {pick(words.DIARY_RECORD)}")
    for event in village.events:
        if person.id in event.get("going", []) and event["end"] <= BEDTIME and "pair" not in event and event["key"] != "rehearsal":
            name = "tea at the bakery, by invitation" if event["key"] == "tea" else event["name"]
            found.append(f"Went to {name}. {pick([words.DIARY_WENT[t] for t in person.traits])}")
            break
    heard = [s for s in village.stories if s["who"] != person.id and any(v["to"] == person.id and v["t"] // DAY == day for v in s["versions"])]
    if heard and dice.random() < 0.7:
        version = next(v for v in heard[-1]["versions"][::-1] if v["to"] == person.id)
        if version["who"] != person.id:
            wild = version["did"] + version["thing"] + len(version["tails"])
            found.append(f"{dice.choice(words.DIARY_TOLD)} {village.people[version['who']].first} {_wording(version)}. {pick(words.DIARY_HEARD if wild else words.DIARY_DULL)}")
    return found[:2]


def today_is(village, person):
    return person.born[5:] == village.today().isoformat()[5:]


def _wording(version):
    incident = next(i for i in words.INCIDENTS if i["key"] == version["key"])
    return ", ".join([f"{incident['did'][version['did']]} {incident['thing'][version['thing']]}"] + version["tails"])


def _same(village, story, memory):
    """Whether what they were told was a version of this story, and not of some other."""
    return any(_wording(v) in memory[3] for v in story["versions"])


def _sweet_on(village, person):
    """Whoever they would like to know better, if they are free to, and have not already said so."""
    if any(person.id in key.split("|") and bond["kind"] in ("courting", "engaged") for key, bond in village.bonds.items()):
        return None
    able = [q for q in village.living() if q is not person and not q.visiting and person.relations.get(q.id, 0) > 14 and village._might_court(person, q)]
    return max(able, key=lambda q: person.relations[q.id], default=None)


# ---------------------------------------------------------------------------
# Reading it, which you should not
# ---------------------------------------------------------------------------
def _date(village, minute):
    day = village.today() if minute // DAY == village.minute // DAY else village.date_of(minute)
    return f"{day:%A} {day.day} {day:%B}"


def shelf(village):
    """Everybody who keeps one."""
    today, found = village.minute // DAY, []
    for pid, book in village.diaries.items():
        p = village.people[pid]
        if p.alive and book["pages"]:
            found.append(dict(id=pid, name=p.name, where=book["where"],
                              hidden=book["hidden"] > today, risky=len([d for d in book["read"] if today - d < 7]) >= PATIENCE - 1 and today not in book["read"]))
    return dict(books=sorted(found, key=lambda b: b["name"]))


def is_open_to(village, person):
    return person.alive and bool(village.diaries.get(person.id, {}).get("pages"))


def read(village, pid):
    book, day = village.diaries.get(pid), village.minute // DAY
    if not book or not book["pages"] or not village.people[pid].alive:
        raise ValueError("there is no diary. You have looked through all their drawers for nothing")
    if book["hidden"] > day:
        raise ValueError("it is not where it was. They have moved it, and you know why")
    if day not in book["read"]:
        book["read"].append(day)
    person = village.people[pid]
    return dict(id=pid, name=person.name, first=person.first, pages=[dict(date=_date(village, t), text=text) for t, text in book["pages"][::-1]])
