"""
The jumble sale, in the village hall on the last Saturday in April.

You are minding the stall. Nearly everything on it was once a present, and whoever gave
it is coming to have a look. There is room for two things under the table. The labels
don't say who anything was from, but people give the sort of thing that they like
themselves, and you can usually tell what somebody does with their evenings by looking.

Then there is the price. And then there is somebody in a very good coat, whom nobody
knows, and who would give you a pound for that funny little vase.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import missed, museum, resident, words

DAY = 1440
CUSTOMERS, UNDER = 7, 2
PRICES = (20, 100, 250)        # pence
FORTUNE = 86000
# What each sort of person gives, which drawing it is, and what you would notice about them.
GIVEN = {
    "vegetables": [("a marrow in a glass case", "marrow"), ("a carrot that looks like somebody", "carrot")], "fishing": [("a boot, mounted, with the date that it was caught", "boot")],
    "birdwatching": [("a feather in a frame", "feather"), ("an egg cup, with the wrong sort of egg", "egg")], "bell-ringing": [("a handbell that rings whenever it is moved", "bell")],
    "darts": [("one dart, signed", "dart")], "painting": [("a painting of the pond, still damp", "painting"), ("another painting of the pond", "painting")],
    "knitting": [("a scarf eleven feet long", "scarf"), ("a hat with one ear", "hat")], "baking": [("a scone that has been varnished", "scone"), ("a fruit cake from the year before last", "loaf")],
    "model trains": [("a railway timetable for 1961", "book")], "metal detecting": [("either a Roman coin or a washer", "penny"), ("a bin lid, thought at first to be a shield", "lid")],
    "poetry": [("an ode in nineteen parts, in an envelope", "envelope")], "cribbage": [("a pack of fifty-one cards", "card")]}
NOTICED = {
    "vegetables": "has soil on both knees", "fishing": "smells very slightly of pond", "birdwatching": "keeps looking up", "bell-ringing": "says “Pardon?” a good deal", "darts": "stands exactly seven feet nine inches away from things",
    "painting": "has a blue ear", "knitting": "is trailing a length of wool", "baking": "has flour up to the elbows", "model trains": "looked at a watch, and then at the door, and nodded", "metal detecting": "is looking at the floor, and listening",
    "poetry": "is counting something out on four fingers", "cribbage": "said “Fifteen two” on the way in, to nobody"}
SPARE = [("a teapot with somebody else’s lid", "teapot"), ("a kite that has been up a tree", "kite"), ("a telescope that can only see things that are near", "telescope"), ("a tin with a smaller tin in it", "tin"),
         ("a very good conker", "conker"), ("a candle in the shape of a crumpet", "crumpet"), ("half a bicycle bell", "bell"), ("a mushroom that you can put needles in", "mushroom")]
# How deep people's pockets are: the most that they will pay, and how you can tell.
PURSE = {"kind": (250, "has already put a pound in the tin by the door"), "proud": (250, "would like everybody to see the inside of their purse"), "daring": (250, "says that you only live once"),
         "chatty": (100, "is telling everybody about the bargain they got last year"), "honest": (100, "says that a thing is worth what it is worth"), "tidy": (100, "has the right change for most things, in a row"), "dreamy": (100, "has found a pound in one of their shoes"), "nosy": (100, "wants to know what everybody else paid"),
         "grumpy": (20, "has turned out both pockets, to show you"), "early": (20, "has been waiting outside since six, for the bargains"), "shy": (20, "is holding a very small purse with both hands"), "nightowl": (20, "has come in a coat over pyjamas, with whatever was in the coat")}
SEEN = ["{a} picked up {what}, and went very quiet. “I gave this to {b},” said {a}.", "“That’s funny,” said {a}, looking at {what}. “I gave {b} one just like it.” There was a long pause.", "{a} has taken back {what}, and has gone to find {b}."]
TAKEN = ["{a} paid {price} for {what}, and has gone off with it before anybody changes their mind.", "{a} gave you {price} for {what}. You both think that you have won.", "{price} for {what}. {a} says that it is exactly what the landing needs."]
LEFT = ["{a} looked at {what}, and at you, and put it back as if it were hot.", "“How much?” said {a}, and three people turned round. {what_} is still here.", "{a} says that they could buy a new one for that."]
SHIVER = "have picked it up twice, and put it down again as if it were asleep"
WIPE = "have picked it up by one ear, and are looking for somewhere to wipe their fingers"
VASE = "a funny little vase with a face on it"


def money(pence):
    return f"{pence}p" if pence < 100 else f"£{pence // 100}" if pence % 100 == 0 else f"£{pence // 100}.{pence % 100:02d}"


def _event(village):
    return next((e for e in village.events if e["key"] == "jumble"), None)


def current(village):
    now = village.stall["now"] if village.stall else None
    return now if now and now["day"] == village.minute // DAY else None


def is_open(village):
    event = _event(village)
    return bool(event and current(village)) and event["start"] <= village.minute % DAY < event["end"]


def begin(village):
    """Lays the stall out, and returns whoever is coming to it."""
    dice = random.Random(f"jumble {village.seed} {village.today().isoformat()}")
    able = [p for p in village.living() if village.is_adult(p) and p.hobby in GIVEN and not (p.guest or p.visiting or p.you)]
    dice.shuffle(able)
    coming, seen = [], set()
    for p in able:                      # nobody who likes the same thing as anybody else, or you could never tell
        if p.hobby not in seen and len(coming) < CUSTOMERS:
            seen.add(p.hobby)
            coming.append(p)
    if len(coming) < 5:
        return []
    things, givers = [], coming[1:] + coming[:1]
    chosen = dice.sample(givers, len(givers) - 1)          # so that one of them has nothing to worry about
    generous = next((p for p in chosen if len(GIVEN[p.hobby]) > 1), None)
    for p in chosen:
        for name, drawing in dice.sample(GIVEN[p.hobby], 2 if p is generous else 1):
            owner = dice.choice([q for q in able if q is not p])
            things.append(dict(name=name, drawing=drawing, giver=p.id, owner=owner.id))
    for name, drawing in dice.sample(SPARE, 9 - len(things) if len(things) < 9 else 1):
        things.append(dict(name=name, drawing=drawing, giver="", owner=dice.choice(able).id))
    dice.shuffle(things)
    things = [dict(t, id=n, gone="") for n, t in enumerate(things)]
    queue = []
    for p in coming:
        likes = [t["id"] for t in things if p.id not in (t["giver"], t["owner"])]
        dice.shuffle(likes)
        most, purse = next((PURSE[t] for t in p.traits if t in PURSE), (100, "has a pound, and is thinking about it"))
        queue.append(dict(who=p.id, likes=likes, most=most, purse=purse, about=NOTICED[p.hobby]))
    queue.insert(dice.randint(2, len(queue) - 1), dict(who="", likes=[], most=100, purse="", about=""))
    past = village.stall["past"] if village.stall else []
    village.stall = dict(past=past, now=dict(day=village.minute // DAY, things=things, queue=queue, turn=0, asking=None, raised=0, hurt=[], sold=0, fortune=dice.random() < 0.6, vase="here", said=""))
    return [p.id for p in coming]


def _next(now, said):
    now["turn"], now["asking"], now["said"] = now["turn"] + 1, None, said
    if now["turn"] < len(now["queue"]) and not now["queue"][now["turn"]]["who"]:
        now["asking"] = "vase"


def _open(village):
    if not is_open(village):
        raise ValueError("the stall is shut")
    now = current(village)
    if now["turn"] >= len(now["queue"]):
        raise ValueError("everybody has been, and there are only crumbs")
    return now


def serve(village, under):
    """Whoever is next comes up to the table. Whatever is not under it, they can see."""
    now = _open(village)
    if now["asking"] is not None:
        raise ValueError("somebody is waiting to hear what it costs")
    here = {t["id"]: t for t in now["things"] if not t["gone"]}
    if type(under) is not list or any(type(i) is not int or i not in here for i in under) or len(set(under)) != len(under):
        raise ValueError("that is not on the table")
    if len(under) > UNDER:
        raise ValueError("there is only room for two things under there")
    who = now["queue"][now["turn"]]
    person = village.people[who["who"]]
    dice = random.Random(f"stall {village.seed} {now['day']} {now['turn']}")
    mine = next((t for i, t in here.items() if t["giver"] == person.id and i not in under), None)
    if mine:
        owner = village.people[mine["owner"]]
        mine["gone"] = "seen"
        now["hurt"].append(person.id)
        person.mood -= 6
        village.recall(person, owner, -8, f"{owner.first} gave away {mine['name']}, which was a present")
        resident.noticed(village, person, -3, f"{{me}} was selling {mine['name']}, which {person.first} had given to {owner.first}")
        return _next(now, dice.choice(SEEN).format(a=person.first, b=owner.first, what=mine["name"]))
    want = next((i for i in who["likes"] if i in here and i not in under), None)
    if want is None:
        return _next(now, f"{person.first} looked at the empty table for some time, and bought a cup of tea.")
    now["asking"], now["said"] = want, ""


def price(village, pence):
    now = _open(village)
    if now["asking"] is None or now["asking"] == "vase":
        raise ValueError("nobody has asked")
    if type(pence) is not int or pence not in PRICES:
        raise ValueError("there is no change for that")
    who, thing = now["queue"][now["turn"]], next(t for t in now["things"] if t["id"] == now["asking"])
    person, dice = village.people[who["who"]], random.Random(f"price {village.seed} {now['day']} {now['turn']}")
    about = dict(a=person.first, what=thing["name"], what_=thing["name"][0].upper() + thing["name"][1:], price=money(pence))
    if pence > who["most"]:
        return _next(now, dice.choice(LEFT).format(**about))
    thing["gone"] = person.id
    now["raised"] += pence
    now["sold"] += 1
    person.mood += 3
    _next(now, (lambda s: s[0].upper() + s[1:])(dice.choice(TAKEN).format(**about)))


def vase(village, sell):
    """The person in the good coat, and the pound."""
    now = _open(village)
    if now["asking"] != "vase":
        raise ValueError("nobody has asked about it")
    if type(sell) is not bool:
        raise ValueError("it is a yes or a no")
    now["vase"] = "sold" if sell else "kept"
    now["raised"] += 100 if sell else 0
    _next(now, "The coat has gone, and the vase has gone, and there was the sound of somebody running." if sell and now["fortune"] else "The coat has gone off with the vase, holding it by one ear." if sell
          else "“Two pounds,” said the coat. “Five.” And then it went away, walking backwards." if now["fortune"] else "“Suit yourself,” said the coat, and looked very much relieved.")


def result(village):
    """Four o’clock: what it came to, and what goes in the paper."""
    now = current(village)
    if not now:
        return None
    today, minded = village.today(), now["turn"] > 0
    extra = 0 if minded else 140            # somebody else minds it, badly
    raised, tail, big = now["raised"] + extra, "", now["fortune"] and now["vase"] == "kept"
    if big:
        tail = f" The funny little vase was looked at afterwards by somebody who knows, and is worth {money(FORTUNE)}. It is in the museum, behind the thicker glass, and people have started saying that they always liked it."
        if village.museum:
            museum._announce(village, "vase", "A funny little vase", "Somebody offered a pound for it. It is very old, and nobody is to breathe on it.")
    elif now["fortune"] and now["vase"] == "sold":
        tail = f" A funny little vase that went for a pound has since been seen in a shop window in the city, for {money(FORTUNE)}."
    hurt = [village.people[i] for i in now["hurt"]]
    if hurt and not big:
        tail += f" {hurt[0].name} came across a present that they had given to somebody, and is walking home the long way."
    village.stall["past"] = (village.stall["past"] + [dict(year=today.year, raised=raised, sold=now["sold"], hurt=len(hurt), minded=minded, vase=now["vase"], fortune=now["fortune"])])[-12:]
    village.stall["now"] = None
    return f"The jumble sale raised {money(raised)} for the roof of the hall, which is a slate and a half.{tail}" if raised >= 100 else f"The jumble sale raised {money(raised)}, and somebody has gone home with the tin.{tail}", hurt[:1]


def page(village):
    now, past = current(village), missed.told(village, "jumble", list(reversed(village.stall["past"])) if village.stall else [], lambda p: not p["minded"])
    if not now:
        return dict(on=False, past=past)
    people = village.people
    who = now["queue"][now["turn"]] if now["turn"] < len(now["queue"]) else None
    guest = None if not who else dict(id="", name="Somebody in a very good coat", first="The coat", about=SHIVER if now["fortune"] else WIPE, purse="") if not who["who"] else \
        dict(id=who["who"], name=people[who["who"]].name, first=people[who["who"]].first, about=who["about"], purse=who["purse"])
    return dict(on=True, open=is_open(village), raised=now["raised"], turn=now["turn"], turns=len(now["queue"]), said=now["said"], hurt=len(now["hurt"]), sold=now["sold"], guest=guest, asking=now["asking"], room=UNDER,
                prices=[dict(pence=p, name=money(p)) for p in PRICES], vase=now["vase"], vasename=VASE, past=past, day=now["day"],
                things=[dict(id=t["id"], name=t["name"], drawing=t["drawing"], label=f"To {people[t['owner']].first}, with love from" if t["giver"] else "", gone=bool(t["gone"])) for t in now["things"]])
