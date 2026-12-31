"""
The post. You may write to anybody, and they will write back.

A letter goes off at once and the answer comes with the next morning's post,
though never on a Sunday or on Christmas Day. What people say is true: how they
are, whom they are not speaking to, and what they have not forgotten. It is
worked out when the answer is written, so a good deal can change overnight.

The words are chosen with dice of their own, so that a village nobody writes to
goes on exactly as it always would have.

Now and then somebody writes to you first. All of that is in penfriends.py.
"""
import random
import re

from . import penfriends, words

DAY = 1440
ROUND = 8 * 60 + 30            # when the post comes
STAMPS = 3                     # how many letters may be on their way at once
KEPT = 40


def current(village):
    if village.post is None:
        village.post = dict(next=1, letters=[], written={})
    return village.post


def _find(village, number):
    return next((l for l in current(village)["letters"] if l["id"] == number), None)


def waiting(village):
    """Letters that nobody has answered yet."""
    return [l for l in village.post["letters"] if not l["answer"]] if village.post else []


def unread(village):
    return sum(bool(l["answer"]) and not l["read"] for l in village.post["letters"]) if village.post else 0


def why_not(village, person):
    """The reason somebody cannot be written to, or nothing if they can."""
    if not person.alive:
        return f"{person.first} is not here to read it"
    if person.you:
        return "you would only be talking to yourself"
    if person.age(village.today()) < 5:
        return f"{person.first} would eat it"
    if any(l["to"] == person.id for l in waiting(village)):
        return f"{person.first} has not answered your last one yet"
    if len(waiting(village)) >= STAMPS:
        return "you have run out of stamps until the next post"
    return ""


def next_post(village):
    """The minute of the next delivery that a letter posted now could be answered by."""
    day = village.minute // DAY + 1
    while True:
        date = village.date_of(day * DAY)
        if date.weekday() != 6 and (date.month, date.day) != (12, 25):
            return day * DAY + ROUND
        day += 1


def write(village, person, topic, about=None):
    if topic not in words.POST_TOPICS:
        raise ValueError("that is not something one can put in a letter")
    problem = why_not(village, person)
    if problem:
        raise ValueError(problem)
    if topic == "neighbour" and (about is None or about is person or not about.alive):
        raise ValueError("you will have to say who you mean")
    box = current(village)
    letter = dict(id=box["next"], to=person.id, topic=topic, about=about.id if topic == "neighbour" else "", sent=village.minute,
                  due=next_post(village), answer=None, came=0, read=False)
    box["next"] += 1
    box["letters"].append(letter)
    _tidy(box)
    return letter


def _tidy(box):
    """Old ones go in the drawer, and then the drawer is cleared out."""
    while len(box["letters"]) > KEPT and box["letters"][0]["answer"]:
        box["letters"].pop(0)


def watch(village):
    """Called every ten minutes. The post comes once a day."""
    for letter in waiting(village):
        if village.minute >= letter["due"]:
            _answer(village, letter)
    if village.minute % DAY == ROUND and next_post_day(village) and penfriends.knows_you(village):
        _from_somebody(village)


def next_post_day(village):
    """Whether there's any post today."""
    date = village.today()
    return date.weekday() != 6 and (date.month, date.day) != (12, 25)


def _from_somebody(village):
    """Somebody may have written to you, without being asked."""
    box = current(village)
    found = penfriends.watch(village, box)
    if not found:
        return
    person, kind, sort, lines, dice = found
    before = box["written"].get(person.id, 0)
    letter = dict(id=box["next"], to=person.id, topic="first", about=sort, kind=kind, sent=village.minute, due=village.minute, came=village.minute, read=False, replied="")
    letter["answer"] = _sheet(village, person, before, lines, dice)
    box["next"] += 1
    box["written"][person.id] = before + 1
    box["letters"].append(letter)
    _tidy(box)


def reply(village, number, what):
    """Send something back to somebody who wrote to you first. It doesn't need one of your stamps: they put one in."""
    letter = _find(village, number)
    if not letter or letter["topic"] != "first":
        raise ValueError("there is no such letter")
    if letter["replied"]:
        raise ValueError("you have already answered that one")
    if what not in penfriends.replies(letter["about"]):
        raise ValueError("that is not something one can put in a letter")
    box, letter["replied"], letter["read"] = current(village), what, True
    box["letters"].append(dict(id=box["next"], to=letter["to"], topic="reply", about=what, sent=village.minute, due=next_post(village), answer=None, came=0, read=False))
    box["next"] += 1


def _answer(village, letter):
    person = village.people[letter["to"]]
    letter["came"] = village.minute
    if not person.alive:
        letter["answer"] = dict(returned=True, lines=[f"Returned to sender. {'Gone ' + person.moved if person.moved else 'Not known at this address, any more'}."])
        return
    box = current(village)
    before = box["written"].get(person.id, 0)
    letter["answer"] = _compose(village, letter, person, before)
    box["written"][person.id] = before + 1
    if letter["topic"] == "reply":
        well, me = penfriends.goes_down_well(person, letter["about"]), village.people[village.you["id"]] if village.you else None
        person.mood += 5 if well else -4
        if me and me.alive:
            village.adjust(person, me, 8 if well else -5)
        return
    person.mood += {"admire": 6, "how": 3, "complain": -4}.get(letter["topic"], 1)
    if not before:
        village.tell(f"{person.name} has had a letter, and has read out {'the best of it' if letter['topic'] != 'complain' else 'all of it, twice,'} to anybody who would stand still.", "post", 2, [person])


# ---------------------------------------------------------------------------
# Writing back
# ---------------------------------------------------------------------------
def in_my_words(person, what):
    """Turn a memory about somebody into one of their own: "when Percy fell" becomes "when I fell"."""
    name = re.escape(person.first)
    what = re.sub(rf"\b{name}['\u2019]s\b", "my", what)
    what = re.sub(rf"\b(when|that|time|which) {name}\b", r"\1 I", what)
    return re.sub(rf"\b{name}\b", "me", what)


def _memories(village, person, other=None, good=None):
    """What they remember, strongest first, leaving out anything that would come out wrong."""
    found = []
    for when, who, amount, what in person.memories:
        if (other and who != other.id) or (good is not None and (amount > 0) != good) or " they " in what:
            continue
        found.append((abs(amount) / (1 + (village.minute - when) / (30 * DAY)), in_my_words(person, what)))
    return [what for _, what in sorted(found, reverse=True)]


def _bond(village, person, kind):
    for key, bond in village.bonds.items():
        pair = key.split("|")
        if person.id in pair and bond["kind"] == kind:
            other = village.people[pair[pair[0] == person.id]]
            if other.alive:
                return other, in_my_words(person, bond.get("cause", ""))
    return None, ""


def _mood(person):
    return "good" if person.mood > 6 else "middling" if person.mood > -3 else "bad"


def _compose(village, letter, person, before):
    dice = random.Random(f"letter {village.seed} {letter['id']} {person.id}")
    small = person.age(village.today()) < 11
    lines = []
    if letter["topic"] == "reply":
        lines.append(penfriends.answer_to(village, letter, person, dice))
        if not small and dice.random() < .5:
            lines += [news for news in [_news(village, person, dice)] if news]
    elif small:
        lines += _from_a_child(village, letter, person, dice)
    elif person.guest and not person.visiting:
        lines.append(dice.choice(words.LETTER_STRANGER))
    else:
        lines.append(_on_the_subject(village, letter, person, dice))
        news = _news(village, person, dice, skip=letter["about"])
        if news:
            lines.append(news)
    return _sheet(village, person, before, lines, dice)


def _sheet(village, person, before, lines, dice):
    """What they've got to say, with everything that goes round it."""
    you, small = village.people[village.you["id"]] if village.you else None, person.age(village.today()) < 11
    dear = f"Dear {you.first}" if you and you.alive else dice.choice(words.LETTER_DEAR["again" if before else "first"])
    hand = "child" if small else dice.choice(person.traits) if person.traits else "kind"
    close = words.LETTER_CLOSE["child"] if small else words.LETTER_CLOSE["warm" if before > 1 else "known" if before else "new"]
    # A postscript is a matter of character.
    ps = "" if small or person.guest else words.LETTER_PS.get(hand, "")
    return dict(returned=False, dear=dear + ",", lines=lines, close=dice.choice(close), sign=person.first if before or small else person.name,
                ps=ps if dice.random() < 0.7 else "")


def _on_the_subject(village, letter, person, dice):
    topic = letter["topic"]
    if topic == "neighbour":
        return _on_a_neighbour(village, person, village.people[letter["about"]], dice)
    if topic in penfriends.HERE:
        return penfriends.on(village, topic, person, dice)
    if topic == "how":
        mood = _mood(person)
        said = dice.choice(words.LETTER_HOW[mood])
        reason = _memories(village, person, good=mood == "good") if mood != "middling" else []
        return said + (f" It will be {reason[0]} that did it." if reason else "")
    if topic == "admire":
        return dice.choice(words.LETTER_THANKS) + " " + words.LETTER_HOBBY[person.hobby]
    if topic == "advice":
        return dice.choice([words.LETTER_ADVICE[t] for t in person.traits if t in words.LETTER_ADVICE] or [words.LETTER_ADVICE["kind"]])
    return dice.choice(words.LETTER_COMPLAINT["grumpy" if "grumpy" in person.traits else "kind" if "kind" in person.traits else "other"])


def _on_a_neighbour(village, person, other, dice):
    if not other.alive:
        return f"You asked about {other.first}, who has gone. It is quieter. I find I don't like it."
    if person.partner == other.id:
        return f"You ask what I think of {other.first}. I live with {other.them}. {other.first} is reading this over my shoulder. {other.first} is wonderful."
    if village.related(person, other):
        return f"{other.first} is family, so I am not allowed an opinion, and I would need more paper for it than this."
    score = person.relations.get(other.id, 0)
    sort = "love" if score > 45 else "like" if score > 12 else "loathe" if score < -45 else "dislike" if score < -12 else "neither"
    said = dice.choice(words.LETTER_OPINION[sort]).format(first=other.first, them=other.them, name=other.name)
    memory = _memories(village, person, other, good=score > 0) if sort != "neither" else []
    if memory:
        said += f" I have not forgotten {memory[0]}."
    return said


def _news(village, person, dice, skip=""):
    """One thing that is really going on in their life."""
    options = []
    for kind in ("engaged", "courting", "feud"):
        other, cause = _bond(village, person, kind)
        if other and other.id != skip:
            text = dice.choice(words.LETTER_NEWS[kind]).format(first=other.first, them=other.them)
            if kind == "feud" and cause:
                text += f" It was over {cause}."
            options += [text] * 2
    if person.dog:
        options.append(f"{person.dog} sends regards, and has walked on this page. You can see where.")
    if person.job in words.LETTER_JOB:
        options.append(words.LETTER_JOB[person.job])
    told = [m for m in _memories(village, person)[:4]]
    if told:
        options.append(f"I keep thinking about {dice.choice(told)}. I dare say nobody else does.")
    if village.weather["snow"] > 2:
        options.append("We have had snow, as you will have seen. I have measured it. It was cold, so I measured it quickly.")
    return dice.choice(options) if options else ""


def _from_a_child(village, letter, person, dice):
    lines = [dice.choice(words.LETTER_CHILD[letter["topic"]])]
    if letter["about"]:
        other = village.people[letter["about"]]
        lines = [f"{other.first} is {'nice' if person.relations.get(other.id, 0) >= 0 else 'not nice'}. "
                 + dice.choice(["I drew them but it went wrong.", f"{other.first} has a good hat.", "That is all I know."])]
    if letter["topic"] in penfriends.HERE:
        lines += [said for said in [penfriends.on(village, letter["topic"], person, dice)] if said]
    lines.append(dice.choice([f"I am {person.age(village.today())}.", "I can nearly do joined up.", "This is a duck."]))
    return lines


# ---------------------------------------------------------------------------
# For the browser
# ---------------------------------------------------------------------------
def pile(village):
    """Every letter, newest first, and who may be written to."""
    letters = []
    for l in reversed(current(village)["letters"]):
        to = village.people[l["to"]]
        letters.append(dict(id=l["id"], to=dict(id=to.id, name=to.name), asked=_asked(village, l), mine=penfriends.what_you_put(village, l), hand=to.traits[0] if to.traits else "kind",
                            replies=[dict(key=k, label=penfriends.REPLIES[k]["label"], wrote=penfriends.REPLIES[k]["wrote"]) for k in penfriends.replies(l["about"])] if l["topic"] == "first" and not l["replied"] else [],
                            sent=_when(village, l["sent"]), came=_when(village, l["came"]) if l["answer"] else "", answer=l["answer"], read=l["read"],
                            duck=bool(l["answer"]) and "This is a duck." in l["answer"]["lines"],
                            paws=bool(l["answer"]) and any("has walked on this page" in line for line in l["answer"]["lines"])))
    due = village.date_of(next_post(village))
    postie = next((p for p in village.living() if p.job == "postie"), None)
    people = sorted((p for p in village.living() if not p.you and p.age(village.today()) >= 5), key=lambda p: (p.last, p.first))
    return dict(letters=letters, you=village.people[village.you["id"]].first if village.you else "", topics=[dict(key=k, label=t["label"], text=penfriends.MINE[k]) for k, t in words.POST_TOPICS.items()], next=f"{due:%A}", stamps=STAMPS - len(waiting(village)),
                postie=dict(id=postie.id, name=postie.name) if postie else None,
                people=[dict(id=p.id, name=p.name, first=p.first, hobby=p.hobby, no=why_not(village, p)) for p in people], everybody=[dict(id=p.id, name=p.name) for p in people])


def _asked(village, letter):
    if letter["topic"] == "first":
        return f"You {penfriends.REPLIES[letter['replied']]['past']}." if letter["replied"] else "You haven’t answered this one."
    if letter["topic"] == "reply":
        return f"You {penfriends.REPLIES[letter['about']]['past']}."
    return words.POST_TOPICS[letter["topic"]]["wrote"].format(name=village.people[letter["about"]].first if letter["about"] else "")


def _when(village, minute):
    day = village.date_of(minute)
    return f"{day.day} {day:%B}"


def opened(village, number):
    letter = _find(village, number)
    if not letter or not letter["answer"]:
        raise ValueError("there is no such letter")
    letter["read"] = True
