"""
Introductions. Somebody here could do with a friend, and you know everybody.

You choose who they ought to meet, and then you sit between the two of them. Four times nobody can think of
anything to say, and you've got to bring something up. What goes down well depends on what they're really like,
which is written underneath them, and so does whether they'd ever have got on in the first place.

That part isn't made up for the occasion. It's the same sum that the village does whenever two people meet in the
lane (see compatibility, in people.py), so whatever becomes of them afterwards is up to them.
"""
import random

from . import resident, words
from .people import compatibility

SILENCES, CHOICES, CANDIDATES, ASKING = 4, 3, 6, 3
ENOUGH, KEEPS = 4, 30                    # how many friendships there are in a gold star, and how many meetings are remembered
FRIENDS, WARM, POLITE = 4.5, 2.5, .6       # how well it has to go
# What you could bring up: who likes it, who can't bear it, and what each of them says.
SUBJECTS = {
    "bins": ("somebody else’s bins", ("nosy", "tidy"), ("shy", "dreamy"), "Eleven bottles! And that was only the Tuesday. I’ve got a list.", "I don’t think we ought to look in there."),
    "cloud": ("what that cloud looks like", ("dreamy", "kind"), ("grumpy", "honest"), "It’s a horse. No, it’s a horse that’s sorry about something.", "It looks like a cloud."),
    "cup": ("the silver cup", ("proud", "chatty"), ("honest", "shy"), "I’m glad that you’ve asked. It was a warm day in 1998.", "They gave one to everybody that year."),
    "dawn": ("five o’clock in the morning", ("early", "dreamy"), ("nightowl", "grumpy"), "You get the whole lane to yourself, and all the best of the light.", "There isn’t one. I’ve never seen any proof."),
    "owls": ("staying up with the owls", ("nightowl", "daring"), ("early", "tidy"), "They get going at about one. You should come.", "I’m in bed by nine, with the curtains straight."),
    "bus": ("what’s wrong with the bus", ("grumpy", "honest"), ("kind", "dreamy"), "How long have you got? I’ll begin with the seats.", "I’m sure that it’s doing its best."),
    "quiet": ("how nice it is when nobody talks", ("shy", "grumpy"), ("chatty", "nosy"), "…", "Is it? Why? Since when? Who told you that?"),
    "river": ("the deepest part of the river", ("daring", "proud"), ("tidy", "kind"), "I’ve touched the bottom. There’s a pram.", "Somebody could get hurt. Or damp."),
    "seen": ("who’s been seen with whom", ("nosy", "chatty"), ("shy", "honest"), "Sit closer. You didn’t hear this from me.", "I’d sooner ask them than guess."),
    "sheet": ("the right way to fold a sheet", ("tidy", "early"), ("daring", "nightowl"), "In thirds. Thank you! In thirds! I’ve been saying so for years.", "You’re supposed to fold them?"),
    "hedgehog": ("a hedgehog that isn’t very well", ("kind", "shy"), ("proud", "daring"), "Oh, the poor thing. Has it got a box? I’ve got a box.", "I had a much bigger hedgehog than that."),
    "hat": ("whether that hat suits the vicar", ("honest", "nosy"), ("kind", "proud"), "It doesn’t. Somebody had to say it.", "I gave the vicar that hat."),
    "tuesday": ("everything that’s happened since Tuesday", ("chatty", "proud"), ("grumpy", "early"), "Well! So on the Tuesday, first thing, before I’d even got my coat on…", "Is there much more of this?"),
    "pantry": ("what’s in the pantry at midnight", ("nightowl", "kind"), ("early", "proud"), "Half a pie, and nobody to tell you not to. There’s enough for two.", "Certainly nothing that I’ve been eating."),
}
HOBBIES = {
    "vegetables": ("leeks", "You’ve got to talk to them. Nothing rude, and nothing about soup."), "fishing": ("not catching any fish", "It isn’t about the fish. Although it would be nice to see one."),
    "birdwatching": ("a chaffinch", "Where? Don’t point! Where?"), "bell-ringing": ("the church bells", "It’s only counting, with a rope. You could have a go."), "darts": ("double top", "You don’t throw it. You just stop holding it."),
    "painting": ("painting the pond", "I’ve done it forty times, and it still won’t keep still."), "knitting": ("something long in mustard wool", "It was going to be a sock. It could still be a sock."),
    "baking": ("why sponges sink", "Somebody has opened the oven door. Somebody always has."), "model trains": ("the 4.15 to Paddington", "It left on time! There’s a very small man who waves a flag."),
    "metal detecting": ("ring-pulls", "I’ve got nine hundred. One of them could be Roman."), "poetry": ("a rhyme for “duckweed”", "“Truck, he’d”. I’m not proud of it."), "cribbage": ("cribbage", "Fifteen two, fifteen four, and a pair is six. I could go on."),
}
SHRUGS = ["Hm.", "I see.", "Is that right?", "Well, there we are.", "I suppose so.", "Fancy that."]
# What they say about what they'd like, taken from the list of who gets on with whom.
AFTER = {"chatty": "who’ll keep talking", "nosy": "who wants to know everything", "kind": "who’s kind", "shy": "who’s a bit quiet", "dreamy": "who looks at clouds", "tidy": "who’s tidy", "daring": "who’d try anything",
         "early": "who’s up as early as I am", "nightowl": "who’s still awake at midnight", "honest": "who’ll tell me the truth", "grumpy": "who’ll have a good moan with me", "proud": "who’s got something to be proud of"}
AVOID = {"chatty": "who never stops talking", "shy": "I’ve got to drag it out of", "grumpy": "who’s cross all the time", "proud": "who’s always winning things", "honest": "who’ll tell me what’s wrong with me", "nosy": "who’ll look in my cupboards",
         "early": "who’s up before it’s light", "nightowl": "who’s up half the night", "tidy": "who’ll straighten my cushions", "dreamy": "who’s got their head in the clouds", "daring": "who’ll want me to jump off things"}
WHERE = {"vegetables": "allotments", "fishing": "bridge", "birdwatching": "wood", "bell-ringing": "church", "darts": "pub", "painting": "green", "knitting": "green", "baking": "green", "model trains": "green", "metal detecting": "field", "poetry": "pond", "cribbage": "pub"}
# How it went.
ENDS = {
    "friends": "They forgot that you were there. {a} is still talking, {b} is still laughing, and they’ve both missed the bus. You could go home, and they’d never notice.",
    "warm": "It went well. {a} said that they ought to do it again, and {b} got as far as asking which day.",
    "polite": "They shook hands, and each of them said that it had been very nice. Nobody asked for anybody’s telephone number.",
    "awful": "{a} remembered something in the oven, and {b} said that they’d left one on as well. Neither of them lives in that direction.",
}


def _book(village):
    return dict(dict(now=None, met=[], made=0), **(village.introductions or {}))


def _about(village, p):
    return bool(p and p.alive and not (p.dog or p.you or p.guest or p.visiting or p.left)) and village.is_adult(p)


def _key(a, b):
    return "|".join(sorted((a, b)))


def _warmth(a, b):
    return (a.relations.get(b.id, 0) + b.relations.get(a.id, 0)) / 2


def _strangers(village, a, b):
    """Two people who could still be introduced: not family, not speaking to each other much, and not already anything."""
    return a is not b and not village.related(a, b) and _key(a.id, b.id) not in village.bonds and _warmth(a, b) < 50


def _today(village):
    return village.minute // 1440


def lonely(village):
    """The three who've got the fewest friends, with somebody new asking every week."""
    folk = [p for p in village.living() if _about(village, p)]
    dice = random.Random(f"lonely {village.seed} {_today(village) // 7}")
    has = {p.id: sum(p.id in key.split("|") and bond["kind"] != "feud" for key, bond in village.bonds.items()) for p in folk}
    order = sorted(folk, key=lambda p: (has[p.id] + bool(p.partner), int(p.id[1:])))[:9]
    dice.shuffle(order)
    return [p for p in order if any(compatibility(p, q) >= 1 for q in folk if _strangers(village, p, q))][:ASKING]


def candidates(village, person):
    """Six people they might meet. At least one of them would do very well, if you can tell which."""
    folk = [q for q in sorted(village.living(), key=lambda q: int(q.id[1:])) if _about(village, q) and _strangers(village, person, q)]
    dice = random.Random(f"ought to meet {village.seed} {person.id} {_today(village) // 7}")
    dice.shuffle(folk)
    good = [q for q in folk if compatibility(person, q) >= 1][:2]
    six = good + [q for q in folk if q not in good][:CANDIDATES - len(good)]
    dice.shuffle(six)
    return six


def wanted(person):
    """What they'd like, and what they wouldn't. It's all true, as far as they know."""
    def other_half(pairs, way):
        return [b if a == way else a for a, b in sorted(pairs) if way in (a, b)]
    likes, loathes = ({w for way in person.traits for w in other_half(pairs, way)} for pairs in (words.GOOD_PAIRS, words.BAD_PAIRS))
    like, loathe = sorted(likes - loathes) or sorted(likes), sorted(loathes - likes)
    dice = random.Random(f"wanted {person.id} {person.first}")
    dice.shuffle(like)
    dice.shuffle(loathe)
    said = f"I’d like somebody {AFTER[like[0]]}" + (f", or {AFTER[like[1]]}" if like[1:] else "") + "."
    if loathe:
        said += f" But nobody {AVOID[loathe[0]]}, please."
    return said


def thinks(person, subject):
    """What somebody makes of a subject: 1, 0 or -1."""
    if subject in HOBBIES:
        return int(person.hobby == subject)
    _, likes, loathes, _, _ = SUBJECTS[subject]
    return max(-1, min(1, sum((t in likes) - (t in loathes) for t in person.traits)))


def _worth(a, b, subject):
    return thinks(a, subject) + thinks(b, subject)


def _subjects(village, a, b, day):
    """Three things to bring up in each silence. One of them always helps, one never does, and none comes round again."""
    dice = random.Random(f"silences {village.seed} {a.id} {b.id} {day}")
    left = list(SUBJECTS) + list(HOBBIES)
    dice.shuffle(left)
    rounds = []
    for _ in range(SILENCES):
        good = max(left, key=lambda s: (_worth(a, b, s) > 0, -left.index(s)))
        poor = min((s for s in left if s != good), key=lambda s: (_worth(a, b, s) >= 0, _worth(a, b, s) > 0, left.index(s)))
        rest = next(s for s in left if s not in (good, poor) and _worth(a, b, s) <= _worth(a, b, good))
        three = [good, poor, rest]
        dice.shuffle(three)
        rounds.append(three)
        left = [s for s in left if s not in three]
    return rounds


def _waiting(village, book, person):
    """Whether they've already been out with somebody today."""
    return any(one["day"] == _today(village) and person.id in (one["a"], one["b"]) for one in book["met"])


def start(village, who, other):
    book = _book(village)
    person = next((p for p in lonely(village) if p.id == who), None)
    friend = next((p for p in candidates(village, person) if p.id == other), None) if person else None
    if not friend:
        raise ValueError("they’ve gone home. Have a look at who else there is")
    if _waiting(village, book, person):
        raise ValueError(f"{person.first} has met enough people for one day. Try tomorrow")
    if _waiting(village, book, friend):
        raise ValueError(f"{friend.first} has been introduced to somebody already today. Try tomorrow")
    village.introductions = dict(book, now=dict(a=person.id, b=friend.id, day=_today(village), said=[], over=False, how=""))


def _now(village, book):
    """The two of them, if they're both still here."""
    now = book["now"]
    a, b = (village.people.get(now[k]) for k in "ab") if now else (None, None)
    return (now, a, b) if _about(village, a) and _about(village, b) else (None, None, None)


def _line(subject, score, n):
    if not score:
        return SHRUGS[n % len(SHRUGS)]
    return HOBBIES[subject][1] if subject in HOBBIES else SUBJECTS[subject][3 if score > 0 else 4]


def bring_up(village, turn, which):
    book = _book(village)
    now, a, b = _now(village, book)
    if not now or now["over"]:
        raise ValueError("there’s nobody here to talk to")
    if type(turn) is not int or turn != len(now["said"]):
        raise ValueError("you’ve brought that up already")
    if type(which) is not int or not 0 <= which < CHOICES:
        raise ValueError("nobody knows what you mean")
    now = dict(now, said=now["said"] + [which])
    if len(now["said"]) == SILENCES:
        now["over"], now["how"] = True, _how(village, now, a, b)
        _afterwards(village, book, now["how"], a, b)
    village.introductions = dict(book, now=now)


def score(village, a, b, day, said):
    """How well it went. Talking to them properly is worth four, and the rest is whether they were ever going to get on."""
    rounds = _subjects(village, a, b, day)
    got = sum(_worth(a, b, three[which]) for three, which in zip(rounds, said))
    most = sum(max(_worth(a, b, s) for s in three) for three in rounds)
    return 4 * got / max(1, most) + max(-3, min(3, compatibility(a, b)))


def _how(village, now, a, b):
    total = score(village, a, b, now["day"], now["said"])
    return "friends" if total >= FRIENDS else "warm" if total >= WARM else "polite" if total >= POLITE else "awful"


def _afterwards(village, book, how, a, b):
    book["met"] = ([dict(a=a.id, b=b.id, day=_today(village), how=how)] + [one for one in book["met"] if _key(one["a"], one["b"]) != _key(a.id, b.id)])[:KEEPS]
    warmer = {"friends": 40, "warm": 22, "polite": 3, "awful": -12}[how]
    for one, other in ((a, b), (b, a)):
        village.adjust(one, other, warmer)
    if how == "awful":
        return
    if how == "friends":
        for one, other in ((a, b), (b, a)):
            one.relations[other.id] = max(one.relations[other.id], 66)
            resident.noticed(village, one, 8, "{me} introduced them to " + other.first)
        me = resident.you(village)
        cause = f"the time {me.first} introduced them" if me else "the time somebody introduced them"
        village.bonds[_key(a.id, b.id)] = dict(kind="friends", since=village.minute, cause=cause)
        book["made"] += 1
        village.tell(f"{a.name} and {b.name} have been introduced, and now nobody can get a word in.", "friendship", 5, [a, b])


def stop(village):
    """Leave them to it. If they've begun, it counts as having gone badly, so that you can't keep having another try."""
    book = _book(village)
    now, a, b = _now(village, book)
    if now and now["said"] and not now["over"]:
        _afterwards(village, book, "awful", a, b)
    village.introductions = dict(book, now=None)


def became(village, one):
    """What there is between two people that you've introduced, as things are now."""
    a, b = (village.people.get(one[k]) for k in "ab")
    if not (_about(village, a) and _about(village, b)):
        return "One of them isn’t here any more."
    if a.partner == b.id:
        return "They’re married! You sat between them."
    kind = village.bonds.get(_key(a.id, b.id), {}).get("kind")
    if kind:
        return {"friends": "They’re friends.", "feud": "They aren’t speaking. It isn’t your fault, or not all of it.", "courting": "They’re courting.", "engaged": "They’re engaged to be married!"}[kind]
    warm = _warmth(a, b)
    return "They get on very well." if warm > 40 else "They stop to talk, if they see each other." if warm > 15 else "They nod." if warm > -10 else "They cross the road."


def tally(village):
    made = _book(village)["made"]
    return made, made >= ENOUGH


def _card(p):
    return dict(id=p.id, name=p.name, first=p.first, ways=[words.TRAITS[t] for t in p.traits], hobby=p.hobby)


def page(village):
    book = _book(village)
    now, a, b = _now(village, book)
    met = [dict(a=dict(id=one["a"], name=village.people[one["a"]].name), b=dict(id=one["b"], name=village.people[one["b"]].name), became=became(village, one)) for one in book["met"] if one["a"] in village.people and one["b"] in village.people]
    data = dict(met=met, made=book["made"], enough=ENOUGH, now=None, asking=[])
    if not now:
        for p in lonely(village):
            data["asking"].append(dict(_card(p), wants=wanted(p), tired=_waiting(village, book, p), others=[dict(_card(q), tired=_waiting(village, book, q)) for q in candidates(village, p)]))
        return data
    rounds = _subjects(village, a, b, now["day"])
    name = lambda s: HOBBIES[s][0] if s in HOBBIES else SUBJECTS[s][0]
    said, warm = [], 0
    for n, which in enumerate(now["said"]):
        subject = rounds[n][which]
        warm += _worth(a, b, subject)
        said.append(dict(about=name(subject), a=_line(subject, thinks(a, subject), n), b=_line(subject, thinks(b, subject), n + 3), likes=[thinks(a, subject), thinks(b, subject)]))
    data["now"] = dict(a=_card(a), b=_card(b), where=WHERE[a.hobby], turn=len(said), silences=SILENCES, said=said, warm=warm, over=now["over"], how=now["how"],
                       choices=[] if now["over"] else [name(s) for s in rounds[len(said)]], end=ENDS[now["how"]].format(a=a.first, b=b.first) if now["over"] else "",
                       why=_why(a, b, now["how"]) if now["over"] else "")
    return data


def _why(a, b, how):
    """What it came down to, so that you know for next time."""
    like = compatibility(a, b)
    if how == "friends":
        return "They were always going to get on. Somebody only had to sit them down."
    if like >= 1:
        return "They’d suit each other very well. It’s what they were talking about that let them down."
    if like <= -1:
        return "You couldn’t have done much more. They’re just not each other’s sort of person."
    return "They’ve got nothing against each other, and not a great deal in common."
