"""The doctor's waiting room.

The receptionist had a list of who came in when, and it's gone into the fish tank. Everybody says something about when they came
in, and after your first morning there's always one of them who's pushing in: what they say isn't true. Everybody else is telling
the truth. There's only ever one order in which that works, which is made sure of before anybody sits down.

If you send in the wrong person, the room tuts. Three tuts, and the receptionist comes back.
"""
import random
from itertools import permutations

from . import resident

DAY = 1440
A_DAY, STAR, TUTS, KEEPS = 2, 5, 3, 8

# What they say. The number is how many people were there already, and {b} is somebody else in the room. Only add at the end of each list.
SAYS = {
    "first": ["There was nobody here when I came in.", "I was first. I had to put the lights on.", "It was only me and the fish, to begin with."],
    "last": ["Nobody’s come in since I did.", "I was the last one in. I got the chair with the leg.", "I shut the door after me, and it hasn’t opened since."],
    "count": ["There {n} here already when I came in.", "I said good morning when I came in, and there {n} here to say it back.", "When I got here, there {n} sitting down already."],
    "after": ["{b} was already here when I came in.", "I came in, and there was {b}, with the good magazine.", "{b} got here before I did."],
    "before": ["{b} wasn’t here yet when I came in.", "I got here before {b} did.", "I saw {b} come in. I’d been here for a while."],
    "straight after": ["{b} was the one who came in just before me. They held the door.", "I came in straight after {b}.", "I came in after {b}, and there was nobody in between."],
    "straight before": ["{b} was the very next one in after me.", "I’d only just sat down, and in came {b}.", "I held the door for {b}, who was right behind me."],
}
FAVOURITE = ["first", "count", "before", "before", "straight before"]           # what you'd say if you were pushing in
THERE = ["was nobody", "was one person", "were two people", "were three people", "were four people", "were five people"]

# What's the matter with them, which they tell you from the doorway.
HOBBIES = {
    "vegetables": "It’s my back. The marrow won.", "fishing": "I’ve got a hook in my hat, and the hat won’t come off.", "birdwatching": "My neck’s stuck. I was looking up. It was only a bag.",
    "bell-ringing": "It’s my arms. They’re longer than they were.", "darts": "It’s my elbow. It’ll only do double four.", "painting": "I’ve been licking the wrong brush. My tongue’s gone cobalt.",
    "knitting": "I’ve knitted myself to something. I’d sooner not say what.", "baking": "I tried one of my own scones.", "model trains": "I keep going “toot”. I can’t feel it coming.",
    "metal detecting": "I’ve started to beep.", "poetry": "It’s my throat. I’ve gone hoarse. Of course.", "cribbage": "It’s my thumb. It’s pegged.",
}
TRAITS = {
    "chatty": "I’ve lost my voice. I’ve had to come and tell everybody.", "nosy": "I’ve got my ear stuck in a glass.", "kind": "There’s nothing the matter with me. I’ve come to see how the doctor is.", "grumpy": "It hurts when I smile. I’m told.",
    "shy": "I’d rather not say. It’s on this piece of paper. I’ve folded it nine times.", "proud": "It’s only a small thing, and it’s very rare.", "dreamy": "I thought this was the library.", "tidy": "One of my ears is lower than the other. I’ve measured.",
    "daring": "I can explain about the roof.", "honest": "I’ve eaten a whole trifle, and I’d do it again.", "early": "I keep waking up before I’ve gone to bed.", "nightowl": "I’ve come about the daylight. There’s too much of it.",
}
# The one who was pushing in, when it's finally their turn.
SORRY = {
    "chatty": "“I only said it to have something to say,” says {a}.", "nosy": "“I wanted to know what would happen,” says {a}.", "kind": "“I was pushing in for somebody else,” says {a}.", "grumpy": "“I’d have got away with it in 1974,” says {a}.",
    "shy": "{a} goes in backwards, so as not to have to look at anybody.", "proud": "“I’m usually sent for,” says {a}.", "dreamy": "“Was I?” says {a}. “I thought that I was first. I thought that it was Sunday.”", "tidy": "“It would have been alphabetical,” says {a}.",
    "daring": "“It nearly worked,” says {a}.", "honest": "“Yes,” says {a}. “That was a lie. I didn’t enjoy it.”", "early": "“I was first yesterday,” says {a}.", "nightowl": "“I’ve been here since last night,” says {a}, “in a way.”",
}
TUT = ["Somebody tuts. Then everybody does.", "There’s a cough, and it isn’t a poorly one.", "“Well,” says somebody, to the ceiling.", "All the magazines go down at once.", "Even the fish has turned round."]


def true(kind, about, who, order):
    """Whether what somebody said is true, if this is the order that everybody came in."""
    at, other = order.index(who), order.index(about) if kind not in ("first", "last", "count") else 0
    return {"first": at == 0, "last": at == len(order) - 1, "count": at == about, "after": other < at, "before": other > at, "straight after": other == at - 1, "straight before": other == at + 1}[kind]


def orders(said, fibs):
    """Every order they could have come in, if that many of them are making it up."""
    return [order for order in permutations(sorted(said)) if sum(not true(kind, about, who, order) for who, (kind, about) in said.items()) == fibs]


def _could_say(who, order):
    others = [one for one in order if one != who]
    return [("first", None), ("last", None)] + [("count", n) for n in range(1, len(order) - 1)] + [(kind, one) for kind in ("after", "before", "straight after", "straight before") for one in others]


def _puzzle(dice, folk, fibber):
    """The order that they came in, and what each of them says about it."""
    while True:
        order = folk[:]
        dice.shuffle(order)
        if fibber and order[0] == fibber:                                        # there'd be no point
            continue
        said = {}
        for who in folk:
            could = [one for one in _could_say(who, order) if true(*one, who, order) != (who == fibber) and not (who == fibber and one[0] == "count" and one[1] > order.index(who))]   # nobody pushes in backwards
            kinds = [k for k in (FAVOURITE if who == fibber else list(SAYS)) if any(k == one[0] for one in could)]
            if not kinds:
                break
            kind = dice.choice(kinds)
            if kind in ("first", "last", "count") and who != fibber and dice.random() < .5:      # not too many of the easy ones
                kind = dice.choice([k for k in kinds if k not in ("first", "last", "count")])
            said[who] = dice.choice([one for one in could if one[0] == kind])
        if len(said) == len(folk) and len(orders(said, int(bool(fibber)))) == 1:
            return order, said


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, lately=[]), **(village.waitingroom or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(i) and village.people[i].alive and not village.people[i].left for i in now["order"]) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def start(village):
    """Hang your coat up. There's nobody behind the desk."""
    book, day = _book(village), village.minute // DAY
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("there’s a room full of people already")
    size = 4 if book["number"] == 0 else 5 if book["good"] < STAR else 6
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if p.age(village.today()) >= 8 and p.job not in ("doctor", "nurse") and not (p.you or p.guest or p.visiting or p.left)]
    if _more(village, book) <= 0 or len(folk) < size:
        raise ValueError("there’s nobody else waiting today")
    dice = random.Random(f"waiting {village.seed} {book['number']}")
    fresh = [p for p in folk if p.id not in book["lately"]]
    sat = [p.id for p in dice.sample(fresh if len(fresh) >= size else folk, size)]
    fibbers = [i for i in sat if "honest" not in village.people[i].traits]
    order, said = _puzzle(dice, sat, dice.choice(fibbers) if book["number"] and fibbers else None)
    fibber = next((who for who in sat if not true(*said[who], who, order)), "")
    says, used = {}, []
    for who in sat:
        kind, about = said[who]
        lines = [line for line in SAYS[kind] if line not in used] or SAYS[kind]
        used.append(dice.choice(lines))
        says[who] = used[-1].format(n=THERE[about] if kind == "count" else "", b=village.people[about].first if type(about) is str else "")
    matter = {}
    for who in sat:
        p = village.people[who]
        could = [HOBBIES[h] for h in [p.hobby] if h in HOBBIES] + [TRAITS[t] for t in p.traits]
        matter[who] = dice.choice([one for one in could if one not in matter.values()] or could)
    village.waitingroom = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1, lately=[*sat, *book["lately"]][:12],
                               now=dict(day=day, number=book["number"], sat=sat, order=order, says=says, matter=matter, fibber=fibber, gone=0, tuts=0, last=None, over=False))


def send(village, number, who):
    """“You can go in now.”"""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("there’s nobody waiting")
    left = now["order"][now["gone"]:]
    if type(who) is not str or who not in left:
        raise ValueError("they aren’t in the waiting room")
    person, dice = village.people[who], random.Random(f"tut {village.seed} {number} {now['tuts']}")
    if who != left[0]:
        tuts = now["tuts"] + 1
        said = f"{dice.choice(TUT)} {person.first} sits down again."
        if tuts >= TUTS:
            said += " The receptionist has come back, with the list, and it’s nearly dry."
        now = dict(now, tuts=tuts, last=dict(who=who, right=False, said=said), over=tuts >= TUTS)
    else:
        said = f"“{now['matter'][who]}”"
        now = dict(now, gone=now["gone"] + 1, last=dict(who=who, right=True, said=said), over=now["gone"] + 1 == len(now["order"]))
        person.mood = max(0, min(100, person.mood + 2))
    book["now"] = now
    if now["over"] and now["gone"] == len(now["order"]) and not now["tuts"]:
        book["good"] += 1
        for one in now["order"]:
            if one != now["fibber"]:
                resident.noticed(village, village.people[one], 4, "{me} knew when it was my turn at the doctor’s")
        if now["fibber"]:
            resident.noticed(village, village.people[now["fibber"]], -2, "{me} could tell that I was pushing in at the doctor’s")
        if book["good"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} has sorted out the doctor’s waiting room five times without a single tut. The receptionist has been told to take as long as they like.", "village", 3, [me] if me else [])
    village.waitingroom = book


def tally(village):
    got = _book(village)["good"]
    return got, got >= STAR


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        gone, fibber = now["order"][:now["gone"]], now["fibber"]
        folk = [dict(id=i, name=village.people[i].name, first=village.people[i].first, says=now["says"][i], place=gone.index(i) + 1 if i in gone else 0, matter=now["matter"][i] if i in gone else "") for i in now["sat"]]
        shown = dict(number=now["number"], folk=folk, fib=bool(fibber), tuts=now["tuts"], last=now["last"], over=now["over"], perfect=now["over"] and not now["tuts"])
        if now["over"]:
            shown["order"] = now["order"]
            if fibber:
                p = village.people[fibber]
                shown["fibber"] = dict(id=p.id, name=p.name, sorry=SORRY[p.traits[0]].format(a=p.first))
    doctor = next((p for p in village.living() if p.job == "doctor" and not p.left), None)
    got, star = tally(village)
    return dict(now=shown, more=_more(village, book), got=got, star=star, need=STAR, tuts=TUTS, first=not book["number"], doctor=f"Dr {doctor.last}" if doctor else "The doctor")
