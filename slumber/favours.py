"""
Small favours, if you live here.

Every few days somebody comes to your door and wants something. They have had
a dish for eleven years and can't remember whose it is. They would like a note
taken to somebody, and they would rather that you didn't read it. They want to
tell you something, and you are not to tell anybody else. Or it is the hens.

You can say no. If you say yes, it has to be done in the ordinary way: you walk
across the village and find the person, or go and stand among the hens. People
remember whether you did it (see resident.noticed), and anybody whom you have
helped gives you something for the mantelpiece, whether you want it or not.

They also owe you one. You can ask for it when you like: they will find out who
didn't do it, or who the stranger isn't, or see to your allotment, or tell you
something about somebody that you weren't supposed to know.

Nothing here uses the village's own dice.
"""
import random

from . import allotments, mystery, resident, seaside, stranger, words

DAY = 1440
KINDS = ("dish", "note", "secret", "hens")
WAITS = 600                             # how long they will stand there: until about bedtime
LASTS = 3                               # how many days you have, once you have said yes
GOES = 2                                # how many people you can offer a dish to before somebody keeps it
ASKERS = 3                              # how many people will want to know the secret
SPACES = 12                             # on the mantelpiece
CLEARS = 5                              # how many people somebody can rule out for you, if they ask around
REMEMBERS = 4                           # how many of the things that they told you are kept

DISHES = ["a pie dish", "a very good umbrella", "a cake tin with a robin on it", "a trowel", "a casserole with a lid that doesn’t fit", "a library book", "a thermos flask", "a pair of garden shears", "a jelly mould", "one oven glove"]
NOTES = [
    "I have counted the milk bottles again. You owe me one. I am not angry. I just want you to know that I know.",
    "Your singing on Sunday was very moving. Several of us moved.",
    "I am sorry for what I said about your begonias. They came up in conversation, and I panicked.",
    "Thank you for the scarf. I have been wearing it when nobody is about.",
    "If you still have my ladder, please could you use it to look at your gutters?",
    "I think of you whenever I hear the bin lorry. I mean this nicely.",
    "I know that it was you who let the tyres down in 1987. I have waited for the right moment, and there wasn’t one.",
    "Please would you teach me to dance? I have the shoes. I am told that it is not the shoes.",
    "I voted for your marrow. I would like that kept between ourselves, because of my own marrow.",
    "This is only to say that I waved at you on Tuesday. You may have thought that it was a wasp.",
]
SECRETS = [                             # what they said to you, and what it was about
    ("I have never read the Gazette. I only look at the pictures, and there is one picture", "the Gazette"),
    ("My prize-winning jam comes from a shop. I soak the labels off in the bath", "the jam"),
    ("I am frightened of the ducks. It is the way that they all turn round", "the ducks"),
    ("I don’t need these glasses. I got them so that people would ask me things", "the glasses"),
    ("I told everybody that I had been to Paris. I had been to the garage, and it was shut", "Paris"),
    ("I have been putting my rubbish in the vicarage bin since the spring", "the bin"),
    ("I have been in the choir for nine years, and I just open and close my mouth", "the choir"),
    ("It was me who dented the bus stop. I was on foot", "the bus stop"),
    ("I’ve been saying good morning to somebody for years, and I have no idea who they are. It may be too late to ask", "saying good morning"),
    ("My cat isn’t missing. I put the posters up because I like the photograph", "the cat"),
]
LIES = ["a rash", "drains", "the price of string", "a surprise party, but not for anybody here", "whether owls are getting bigger", "a cousin in Swindon"]
NEWS = {                                # what gets said about it, which mustn't give anything away
    "dish": ["{me} has taken something back for {a}, after eleven years. There was no fuss, and everybody has heard about it.", "Something that {a} had borrowed has gone home. {me} found out where that was.",
             "{me} has been going from door to door on behalf of {a}, with something under one arm."],
    "note": ["{me} delivered a note for {a}. People are guessing.", "{a} had something to say to somebody, and {me} carried it there.", "{me} was seen with an envelope of {first}’s, walking quite fast."],
    "secret": ["{me} knows something about {a}, and three people have tried to find out what.", "{a} has told {me} something. Cake was offered for it, and refused.", "Nobody has got anything out of {me} about {a}. Several people have gone home annoyed."],
    "hens": ["{me} looked after {a}’s hens for two days, and has been asked back by the hens.", "{first}’s hens have been seen to by {me}. {first} and the hens are talking again.", "{me} did two mornings with the hens for {a}, and has straw in one ear."],
}
HENS = [
    "The hens looked at you, first with one eye and then with the other. You have been approved.",
    "One of the hens has laid an egg in the watering can, and stood back to see what you would do.",
    "There were six hens yesterday, and there are six today. You counted twice, because one of them wanted you to.",
    "You were followed to the gate by all of the hens, in order of height.",
]
CLUES = ("coat", "hat", "height", "hobby", "traits")
SEEMED = {"chatty": "didn’t stop talking", "nosy": "asked what was in my bin", "kind": "was very nice about everything", "grumpy": "didn’t approve of my gate",
          "shy": "wouldn’t come past the mat", "proud": "mentioned having won something", "dreamy": "looked at a cloud the whole time", "tidy": "straightened my pictures",
          "daring": "came in through the window", "honest": "told me that my hair looked dreadful", "early": "came before breakfast", "nightowl": "came at nearly midnight"}
# What it is, and what to say about it. How they are drawn is in web/favours.js, in the same order, so add only to the end.
GIFTS = [("jar", "a jar of something pickled"), ("knitting", "a knitted thing with one sleeve"), ("egg", "a very large egg"), ("candle", "a candle in the shape of a candle"),
         ("plant", "a plant that has to be talked to"), ("jug", "a jug with a face"), ("clock", "a clock that is right twice a day"), ("shell", "a shell with the sea in it"),
         ("portrait", "a photograph of {first}"), ("bell", "a small bell, which nobody is to ring"), ("cat", "a china cat, with a chip"), ("ship", "a ship in a bottle, sinking")]


def _dice(village, what):
    return random.Random(f"favour {village.seed} {what}")


def _book(village):
    if not village.favours or village.favours["you"] != village.you["id"]:           # nobody inherits a mantelpiece
        village.favours = dict(you=village.you["id"], now=None, due=village.minute // DAY + 1, count=0, shelf=[], last="")
    return village.favours


def current(village):
    """What you have been asked to do, or are doing, if you are at home to be asked."""
    now = village.favours["now"] if village.favours and village.you else None
    return now if now and resident.you(village).alive else None


# -- coming to the door --------------------------------------------------------------------
def watch(village):
    """Called every ten minutes."""
    if not village.you or not resident.you(village).alive:
        if village.favours and village.favours["now"]:
            _over(village)
        return
    book, now, day, time = _book(village), current(village), village.minute // DAY, village.minute % DAY
    if not now:
        if day >= book["due"] and 10 * 60 <= time < 17 * 60:
            _knock(village, book)
        return
    if not all(village.people[i].alive for i in now["who"]):
        return _over(village)
    asker = village.people[now["from"]]
    if not now["yes"]:
        if village.minute - now["t"] >= WAITS:
            village.adjust(asker, resident.you(village), -1)
            _over(village)
        return
    if now["kind"] == "secret":
        _curiosity(village, now)
    elif now["kind"] == "hens" and time >= 6 * 60:
        me = resident.you(village)
        if me.place == asker.home and me.activity == "seeing to the hens" and day not in now["days"]:
            now["days"].append(day)
            now["said"] = HENS[(book["count"] + len(now["days"])) % len(HENS)]
            if len(now["days"]) == 2:
                return _done(village, now, f"{{me}} saw to {asker.first}’s hens", now["said"])
            now["said"] += " They will want to see you again tomorrow."
    if now is current(village) and village.minute >= now["until"]:
        _failed(village, now, {"dish": f"{{me}} forgot all about {asker.first}’s errand", "note": f"{{me}} never delivered {asker.first}’s note", "hens": f"{{me}} forgot {asker.first}’s hens"}[now["kind"]],
                {"hens": f"The hens had to be seen to by {asker.first}, who has told people."}.get(now["kind"], f"You had three days, and {asker.first} has asked for it back."))


def _knock(village, book):
    """Somebody who is up, and doesn't dislike you too much."""
    dice, me, today = _dice(village, f"knock {book['count']}"), resident.you(village), village.today()
    if me.activity == "asleep" or seaside.away(village):
        return
    grown = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.guest and not p.you]
    able = [p for p in grown if p.home != me.home and p.activity != "asleep" and p.relations.get(me.id, 0) > -25]
    if not able or len(grown) < 8:
        return
    asker = dice.choice(able)
    kind = dice.choice([k for k in KINDS if k != book["last"]])
    others = [p for p in grown if p is not asker]
    now = dict(kind=kind, t=village.minute, yes=False, until=0, said="", who=[asker.id], **{"from": asker.id})
    if kind == "dish":
        found = _whose(dice, others)
        if not found:
            return
        owner, crowd, clues = found
        now.update(what=dice.choice(DISHES), to=owner.id, crowd=[p.id for p in crowd], clues=clues, wrong=[], who=[asker.id, owner.id])
    elif kind == "note":
        to = dice.choice([p for p in others if p.home != asker.home] or others)
        now.update(what=dice.randrange(len(NOTES)), to=to.id, read=False, who=[asker.id, to.id])
    elif kind == "secret":
        curious = sorted((p for p in others if p.home != me.home), key=lambda p: ("nosy" not in p.traits, "chatty" not in p.traits, dice.random()))[:ASKERS]
        now.update(what=dice.randrange(len(SECRETS)), asks=[p.id for p in curious], asking="", since=0, next=0, answers=[], who=[asker.id])
    else:
        now.update(days=[])
    book["now"], book["last"] = now, kind


def _whose(dice, others):
    """Six people, and three things that are only true, all at once, of one of them."""
    for _ in range(40):
        owner, kinds = dice.choice(others), dice.sample(sorted(CLUES), 3)
        clues = [_clue(owner, k, dice) for k in kinds]
        alike = [(sum(fits(p) for _, fits in clues), dice.random(), p.id, p) for p in others if p is not owner]
        alike = sorted((one for one in alike if one[0] < 3), key=lambda one: (-one[0], one[1]))[:5]
        if len(alike) == 5:
            crowd = [owner] + [one[3] for one in alike]
            dice.shuffle(crowd)
            return owner, crowd, [text for text, _ in clues]
    return None


def _clue(owner, kind, dice):
    """What somebody remembers, and how to tell whether it is true of anybody else. All of it can be looked up."""
    mark = dice.choice(owner.traits) if kind == "traits" else getattr(owner, kind)
    if kind == "traits":
        return SEEMED[mark], lambda p: mark in p.traits
    if kind == "height":
        text = {"short": "was on the short side", "tall": "had to duck to come in"}.get(mark, "was neither tall nor short")
    else:
        text = {"coat": f"had a {mark} coat on", "hat": f"was wearing {mark}", "hobby": f"went on for some time about {mark}"}[kind]
    return text, lambda p: getattr(p, kind) == mark


# -- how it ends -----------------------------------------------------------------------------
def _over(village):
    book = village.favours
    if village.you and village.you["errand"] and village.you["errand"]["how"] == "favour":
        village.you["errand"] = None
    book["now"], book["count"] = None, book["count"] + 1
    book["due"] = village.minute // DAY + 2 + _dice(village, f"rest {book['count']}").randrange(3)


def _done(village, now, what, said):
    """They are grateful, and there is no way of stopping them."""
    book, asker, me = village.favours, village.people[now["from"]], resident.you(village)
    here = {one["gift"] for one in book["shelf"]}
    left = [n for n in range(len(GIFTS)) if GIFTS[n][0] not in here]
    resident.noticed(village, asker, 10, what)
    if asker.id not in book.setdefault("owed", []):
        book["owed"].append(asker.id)
    asker.mood += 5
    if left:
        key, name = GIFTS[_dice(village, f"gift {book['count']}").choice(left)]
        name = name.format(first=asker.first)
        today = village.today()
        book["shelf"].append(dict(gift=key, name=name, by=asker.name, why=what.format(me="you"), date=f"{today.day} {today:%B %Y}"))
        said += f" {asker.first} has given you {name}. It is on the mantelpiece."
    else:
        said += f" {asker.first} looked at the mantelpiece, and gave you a cup of tea instead."
    lines = NEWS[now["kind"]]
    village.tell(lines[book["count"] % len(lines)].format(me=me.name, a=asker.name, first=asker.first), "resident", 4, [me, asker])
    _over(village)
    book["ended"] = dict(said=said, day=village.minute // DAY)
    return said


def _failed(village, now, what, said):
    resident.noticed(village, village.people[now["from"]], -9, what)
    _over(village)
    village.favours["ended"] = dict(said=said, day=village.minute // DAY)
    return said


# -- what they can do for you -----------------------------------------------------------------
def owing(village):
    """Everybody who owes you one, and is still here to be asked."""
    if not village.you or not village.favours or village.favours["you"] != village.you["id"] or not resident.you(village).alive:
        return []
    return [village.people[i] for i in village.favours.get("owed", []) if village.people[i].alive]


def _wants(village):
    """What there is to ask for just now."""
    case, visit, plots = mystery.open_case(village), stranger.current(village), allotments.current(village)
    return dict(case=bool(case), stranger=bool(visit), plot=bool(plots) and not plots["done"], tale=True)


def heard(village, kind, ref):
    """What people have found out for you about this theft, or this stranger."""
    return [one["text"] for one in (village.favours or {}).get("heard", []) if one["kind"] == kind and one["ref"] == ref] if village.you and village.favours and village.favours["you"] == village.you["id"] else []


def call_in(village, who, what):
    """Somebody owes you one, and you would like it now."""
    person = next((p for p in owing(village) if type(who) is str and p.id == who), None)
    if not person:
        raise ValueError("they don’t owe you anything, and it would be awkward to say that they did")
    if type(what) is not str or not _wants(village).get(what):
        raise ValueError("there is nothing of that sort to be done")
    if person.activity == "asleep":
        raise ValueError(f"{person.first} is asleep, and wouldn’t thank you")
    book, first, ref, out = village.favours, person.first, "", []
    before = [i for one in book.get("heard", []) for i in one["out"]]
    dice = _dice(village, f"return {book['count']} {who} {what} {len(before)}")
    if what == "case":
        case = mystery.open_case(village)
        ref, thief = case["id"], village.people[case["culprit"]]
        if person is thief:
            return f"{first} would love to help, but has just remembered something in the oven. {first} doesn’t have the oven on."
        able = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not p.guest and not p.you and p not in (thief, person) and p.id not in case["accused"] + before]
        # The people who might have done it are the ones worth asking about.
        able.sort(key=lambda p: (-(p.coat == thief.coat) - (p.height == thief.height) - 2 * (p.hobby == thief.hobby), dice.random()))
        cleared = sorted(able[:CLEARS], key=lambda p: p.name)
        if not cleared:
            raise ValueError("there is nobody left to ask about")
        out, text = [p.id for p in cleared], f"{first} has asked around about {case['item']}, and it wasn’t {_or(p.name for p in cleared)}. It wasn’t {first} either, since you haven’t asked."
    elif what == "stranger":
        visit = stranger.current(village)
        ref, wrong = visit["id"], [k for k in sorted(words.SECRETS) if k != visit["secret"] and k not in before]
        out = dice.sample(wrong, min(3, len(wrong)))
        if not out:
            raise ValueError("there is nothing left to rule out")
        text = f"{first} has been sitting next to the stranger with a newspaper, and says that you can forget these: {'; '.join(stranger.theory_name(k) for k in out)}."
    elif what == "plot":
        text = allotments.lend_a_hand(village, first)
    else:
        text = _tale(village, person, dice, [one["text"] for one in book.get("heard", [])])
    book["owed"].remove(person.id)
    book["heard"] = (book.get("heard", []) + [dict(kind=what, ref=ref, by=person.name, text=text, out=out)])[-REMEMBERS:]
    return text


def _or(names):
    *most, last = names
    return f"{', '.join(most)} or {last}" if most else last


def _tale(village, person, dice, told):
    """Something true about two other people, which is written down nowhere else."""
    mine, able = village.you["id"], []
    for p in sorted(village.living(), key=lambda p: p.id):
        for _, other, amount, what in p.memories:
            if p is not person and not p.you and other not in (mine, person.id) and abs(amount) >= 8:
                able.append((p, village.people[other], amount, what))
    lines = [(f"“{p.first} still hasn’t got over {what},” says {person.first}. “You didn’t hear it from me.”" if amount < 0 else f"“Ask {p.first} about {other.first},” says {person.first}. “It all goes back to {what}.”") for p, other, amount, what in able]
    lines = [one for one in lines if one not in told]
    return dice.choice(lines) if lines else f"“Nobody has done anything,” says {person.first}. “I’ve looked.”"


# -- what you can do about it ----------------------------------------------------------------
def _asked(village, *kinds):
    """The favour that you have said yes to, if it is one of these."""
    now = current(village)
    if not now or not now["yes"] or now["kind"] not in kinds:
        raise ValueError("nobody has asked you to do that")
    return now


def answer(village, yes):
    now = current(village)
    if not now or now["yes"]:
        raise ValueError("there is nobody at the door")
    if type(yes) is not bool:
        raise ValueError("it has to be yes or no")
    asker = village.people[now["from"]]
    if not yes:
        village.adjust(asker, resident.you(village), -2)
        _over(village)
        return f"{asker.first} quite understands, and says so all the way to the gate."
    now["yes"], now["until"] = True, village.minute + LASTS * DAY
    now["next"] = village.minute + 180
    return ""


def take(village, who):
    """Set off with it. It is handed over when you find them, which is up to them as much as you."""
    now = _asked(village, "dish", "note")
    if type(who) is not str or who not in (now["crowd"] if now["kind"] == "dish" else [now["to"]]) or not village.people[who].alive:
        raise ValueError("it wasn’t anybody like that")
    if who in now.get("wrong", []):
        raise ValueError("you have tried there, and it was awkward enough the first time")
    person = village.people[who]
    if person.activity == "asleep":
        raise ValueError(f"{person.first} is asleep. It will have to wait")
    now["said"] = ""
    village.you["errand"] = dict(to=who, how="favour", since=village.minute)
    resident.you(village).until = village.minute + resident.PATIENCE + 60
    return resident.watch(village) or f"You have gone to find {person.first}."


def hand_over(village, person):
    """You have found them. Called from resident.watch."""
    now = current(village)
    if not now or not now["yes"] or now["kind"] not in ("dish", "note"):
        return None
    asker, me = village.people[now["from"]], resident.you(village)
    village.chats.append([village.minute, me.id, person.id])
    if now["kind"] == "note":
        if now["read"] and set(person.traits) & {"nosy", "tidy", "honest", "proud"}:
            resident.noticed(village, person, -6, f"{{me}} read a note that was meant for {person.first}")
            return _failed(village, now, f"{{me}} read {asker.first}’s note", f"{person.first} took the note, looked at the envelope, and then looked at you. {asker.first} knows.")
        resident.noticed(village, person, 3, f"{{me}} brought {person.first} a note")
        return _done(village, now, f"{{me}} took a note to {person.first}", f"{person.first} read the note twice, and put it in a pocket. " + ("Nobody noticed the envelope, and you will have to live with that." if now["read"] else "You will never know what it said."))
    if person.id == now["to"]:
        resident.noticed(village, person, 6, f"{{me}} brought back {now['what']}, after all that time")
        return _done(village, now, f"{{me}} found out whose {now['what'].split(' ', 1)[1]} it was", f"“So that’s where it went,” said {person.first}, who had bought another one.")
    now["wrong"].append(person.id)
    if len(now["wrong"]) >= GOES:
        return _failed(village, now, f"{{me}} gave {now['what']} to the wrong person", f"It wasn’t {person.first}’s, but {person.first} said that it was, and has shut the door. {asker.first} has heard.")
    now["said"] = f"“That isn’t mine,” said {person.first}, “but it’s very nice.” You had better be right next time."
    return now["said"]


def peek(village):
    """You shouldn't."""
    now = _asked(village, "note")
    now["read"] = True
    return "You have opened it, very carefully, over the kettle. It has gone wavy."


def feed(village):
    now, me = _asked(village, "hens"), resident.at_home(village)
    if not 6 <= village.minute % DAY / 60 < 21:
        raise ValueError("the hens have gone to bed")
    if village.minute // DAY in now["days"]:
        raise ValueError("they have been fed today, whatever they tell you")
    village.you["errand"] = None
    village._send(me, village.people[now["from"]].home, "seeing to the hens", 40)
    now["said"] = ""
    return "You have set off, with a bucket."


def _curiosity(village, now):
    """Somebody has noticed that you know something."""
    if now["asking"]:
        if village.minute - now["since"] >= DAY // 2:
            _reply(village, now, "nothing")
        return
    if village.minute < now["next"] or not 9 * 60 <= village.minute % DAY < 20 * 60:
        return
    left = [i for i in now["asks"] if i not in [a[0] for a in now["answers"]] and village.people[i].alive]
    if not left:
        _kept(village, now)
        return
    now["asking"], now["since"] = left[0], village.minute


def reply(village, how):
    now = _asked(village, "secret")
    if not now["asking"]:
        raise ValueError("nobody is asking")
    if type(how) is not str or how not in ("nothing", "lie", "tell"):
        raise ValueError("that isn’t an answer")
    return _reply(village, now, how)


def _reply(village, now, how):
    asker, curious, me = village.people[now["from"]], village.people[now["asking"]], resident.you(village)
    about = SECRETS[now["what"]][1]
    now["answers"].append([curious.id, how])
    now["asking"], now["next"] = "", village.minute + 300
    if how == "tell":
        resident.noticed(village, curious, 6, f"{{me}} told {curious.first} about {asker.first} and {about}")
        village.tell(f"{curious.name} has heard something about {asker.name} and {about}, and is not going to say who from. It was {me.name}.", "resident", 5, [asker, me])
        return _failed(village, now, f"{{me}} told {curious.first} about {about}", f"{curious.first} promised not to tell a soul, and went off to find one. {asker.first} knew by teatime.")
    if how == "lie":
        subject = LIES[_dice(village, f"lie {village.favours['count']} {curious.id}").randrange(len(LIES))]
        if set(curious.traits) & {"nosy", "honest"}:
            resident.noticed(village, curious, -5, f"{{me}} told {curious.first} that it was about {subject}")
            said = f"You said that it was about {subject}. {curious.first} said “I see”, and wrote it down. You were not believed."
        else:
            said = f"You said that it was about {subject}. {curious.first} was very sorry to hear it."
    else:
        village.adjust(curious, me, -2)
        said = f"You said that you couldn’t possibly say. {curious.first} said that it didn’t matter, several times."
    now["said"] = said
    if len(now["answers"]) >= len(now["asks"]):
        return _kept(village, now)
    return said


def _kept(village, now):
    asker = village.people[now["from"]]
    return _done(village, now, f"{{me}} never told anybody about {SECRETS[now['what']][1]}", (now["said"] + " " if now["said"] else "") + f"That was the last of them. Nobody knows about {asker.first} and {SECRETS[now['what']][1]}, except for you.")


# -- for the browser -------------------------------------------------------------------------
def waiting(village):
    """Whoever is at the door, or wants to know something."""
    now = current(village)
    if not now:
        return None
    if not now["yes"]:
        return village.people[now["from"]].first
    return village.people[now["asking"]].first if now.get("asking") else None


def _about(p):
    return dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height)


def page(village):
    book, now = village.favours or dict(shelf=[]), current(village)
    found = dict(here=bool(village.you), away=bool(village.you) and not resident.you(village).alive, on=bool(now), shelf=book["shelf"], spaces=SPACES, ended=book["ended"]["said"] if book.get("ended") and village.minute // DAY - book["ended"]["day"] < 2 and not now else "")
    found.update(owed=[dict(_about(p), age=p.age(village.today())) for p in owing(village)] if village.you else [], wants=_wants(village), heard=[one["text"] for one in book.get("heard", [])[::-1]] if village.you and book.get("you") == village.you["id"] else [])
    if not now:
        return found
    asker, kind, errand = village.people[now["from"]], now["kind"], village.you["errand"]
    found.update(kind=kind, by=dict(_about(asker), age=asker.age(village.today())), yes=now["yes"], said=now["said"])
    if now["yes"]:
        found["left"] = max(1, -(-(now["until"] - village.minute) // DAY))
        found["looking"] = village.people[errand["to"]].first if errand and errand["how"] == "favour" else ""
    if kind == "dish":
        found.update(what=now["what"], clues=now["clues"], wrong=now["wrong"], crowd=[dict(_about(village.people[i]), age=village.people[i].age(village.today()), here=village.people[i].alive) for i in now["crowd"]])
    elif kind == "note":
        found.update(to=_about(village.people[now["to"]]), read=now["read"], text=NOTES[now["what"]] if now["read"] else "")
    elif kind == "secret":
        found.update(text=SECRETS[now["what"]][0] if now["yes"] else "", about=SECRETS[now["what"]][1] if now["yes"] else "", asked=len(now["answers"]), asks=len(now["asks"]),
                     asking=dict(_about(village.people[now["asking"]]), age=village.people[now["asking"]].age(village.today())) if now["asking"] else None)
    else:
        found.update(fed=len(now["days"]), today=village.minute // DAY in now["days"], going=resident.you(village).activity == "seeing to the hens")
    return found
