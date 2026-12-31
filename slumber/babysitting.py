"""Minding the baby, for an evening.

Every baby has six noises, and each of them means something different. No two babies agree about which is which. The parents
have left a note on the fridge with two of them on it, and you find out about the others by trying things. Somebody who's a
few weeks older than they were will have changed their mind about three of them.

Eight things done right, and the baby's asleep. Thirteen goes, and the parents are home.
"""
import random

from . import resident

DAY = 1440
A_DAY, STAR, NEED, GOES, SMALL = 2, 5, 8, 13, 2

# The noises. Each of them has a mouth to go with it, and a sound, in web/babysitting.js.
NOISES = {"waah": "Waaaah", "eh": "Eh-eh-eh", "mmf": "Mmmmf", "ba": "Ba-ba-BA", "hic": "Hic. Hic", "oo": "Ooo-EEEE"}
# What they might mean: what the button says, what happens if it's right, what happens if it isn't, and how you might have guessed.
WANTS = {
    "bottle": ("A bottle", "{b} drinks the lot, and looks at the bottle as if it had been too short.", "{b} looks at the bottle, and then at you, and then lets go of it.", "{b} is chewing your sleeve."),
    "nappy": ("A clean nappy", "It was that. It was very much that.", "There was nothing the matter with it. There is now.", "There’s also a smell, and it isn’t you."),
    "wind": ("A pat on the back", "You pat. There’s a pause. Then there’s a noise like a door in a castle, and {b} is delighted.", "You pat. {b} puts up with it, like somebody being congratulated.", "{b} has gone slightly cross-eyed."),
    "teddy": ("The bear", "{b} takes the bear by the ear, and tells it everything.", "The bear is thrown, a surprisingly long way.", "{b} keeps looking at the floor, where somebody’s dropped somebody."),
    "song": ("A song", "You only know one verse. {b} only wants one verse, nine times.", "You sing. {b} stops, listens carefully, and starts again, louder.", "{b} is waving one arm about, as if there were a band."),
    "window": ("A look out of the window", "You both look at the moon. {b} says something to it, and it seems to be about right.", "You both look out of the window. {b} has seen better.", "{b} is trying to see round you, at the curtains."),
}
# What there is to look at while it's quiet. It's their house.
HOBBIES = {
    "vegetables": "There’s a photograph of {a} on the mantelpiece, and one of a leek. The leek’s is bigger.", "fishing": "There’s a glass case on the wall, with a label, and no fish. {a} has written “soon”.", "birdwatching": "There’s a notebook by the window. {a} has seen a sparrow four hundred times.",
    "bell-ringing": "There’s a rope hanging down in the corner. {a}’s put a note on it: “Don’t”.", "darts": "There’s a dartboard on the wall, and a great many small holes near it.", "painting": "There are nine paintings of the pond. {a} gave up on the ducks after the third.",
    "knitting": "Everything in the room has got something knitted on it. {a} has done the poker.", "baking": "There’s a cake, under a cloth. {a} said to help yourself. You look under the cloth. You don’t help yourself.", "model trains": "A very small train comes out of the bookcase, stops, and goes back in.",
    "metal detecting": "There’s a shelf of ring-pulls, and each of them has got a date on it.", "poetry": "There’s a poem of {a}’s in the waste-paper basket. It’s about the baby. It rhymes “sleep” with “please”.", "cribbage": "There’s half a game of cribbage on the table. {a} would’ve lost it.",
}
TRAITS = {
    "chatty": "{a} rings up, to see if it’s quiet, and isn’t for nine minutes.", "nosy": "There’s a pair of binoculars on the windowsill, pointing at your house.", "kind": "{a} has left you a sandwich, and a card, and another sandwich.", "grumpy": "There’s a list of what not to touch. The list is on the list.",
    "shy": "You find a birthday card for you, behind the clock. {a} has never sent it. It’s from 2019.", "proud": "There are four mirrors in here, and {a}’s in all the photographs.", "dreamy": "{a} has gone out in one shoe. The other one’s in the bread bin.", "tidy": "The baby’s bricks are in alphabetical order.",
    "daring": "There’s a photograph of {a} on the church roof, with the baby’s hat on.", "honest": "There’s a note on the biscuit tin: “We counted them.”", "early": "The breakfast’s already laid.", "nightowl": "There’s a deckchair by the back door, for looking at the stars from, and a flask.",
}
OUT = ["{p} are off to the pub. They haven’t been out since March.", "{p} are only going next door, but they’ve put their good coats on.", "{p} are going out for a walk, to remember what it’s like.", "{p} are going to sit in the bus shelter, where it’s quiet."]
ASLEEP = ["{p} come in on tiptoe, and look into the cot, and then at you, as if you’d done it with a hammer.", "{p} are home. They stand and look for a long time. “It’s the first time we’ve seen it from this side,” says {a}.", "{p} are home. “How did you do that?” whispers {a}. {b} snores, slightly."]
AWAKE = ["{p} are home. {b} is wide awake, and pleased to see everybody.", "{p} are home. “Oh, good,” says {a}. “You’ve had company.”", "{p} are home, looking much better. {b} is looking much better, too. You aren’t."]


def meaning(village, key, visit):
    """What each of the noises means, to this baby, by the time that you've been round this many times before."""
    dice = random.Random(f"baby {village.seed} {key}")
    wants = list(WANTS)
    dice.shuffle(wants)
    now = dict(zip(NOISES, wants))
    for _ in range(visit):
        a, b, c = dice.sample(list(NOISES), 3)
        now[a], now[b], now[c] = now[b], now[c], now[a]
    return now


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, good=0, known={}), **(village.babysitting or {}))


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and all(village.people.get(i) and village.people[i].alive and not village.people[i].left for i in now["parents"] + [now["who"]] * bool(now["who"])) else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def _here(p):
    return p.alive and not (p.left or p.you or p.guest or p.visiting)


def _babies(village):
    """Everybody who's small enough, with somebody at home who'd like to go out. If there's nobody, somebody's got a grandchild staying."""
    today, found = village.today(), []
    for p in sorted(village.living(), key=lambda p: int(p.id[1:])):
        parents = [village.people[i] for i in p.parents if i in village.people and _here(village.people[i])]
        if p.age(today) <= SMALL and _here(p) and parents:
            found.append(dict(key=p.id, who=p.id, name=p.first, parents=[q.id for q in parents], grand=False))
    if not found:
        for p in sorted(village.living(), key=lambda p: int(p.id[1:])):
            if p.age(today) >= 50 and _here(p):
                found.append(dict(key=f"g{p.id}", who="", name=random.Random(f"grandchild {village.seed} {p.id}").choice(["Poppy", "Albie", "Dot", "Wilf", "Maisie", "Teddy", "Nell", "Gus"]), parents=[p.id], grand=True))
    return found


def start(village):
    """They've got their coats on already."""
    book, day = _book(village), village.minute // DAY
    now, babies = _now(village, book), _babies(village)
    if now and not now["over"]:
        raise ValueError("you’ve already got a baby")
    if _more(village, book) <= 0 or not babies:
        raise ValueError("nobody else is going out tonight")
    dice = random.Random(f"babysitting {village.seed} {book['number']}")
    last = now["key"] if now else (book["now"] or {}).get("key")
    baby = dice.choice([b for b in babies if b["key"] != last] or babies)
    known = book["known"].get(baby["key"], dict(visits=0, notes={}))
    says = meaning(village, baby["key"], known["visits"])
    noises = dice.sample(list(NOISES), len(NOISES))
    while len(noises) < NEED:
        noises.append(dice.choice([n for n in NOISES if n != noises[-1]]))
    parents = [village.people[i] for i in baby["parents"]]
    note = [] if known["visits"] else dice.sample(noises[:4], 2)                  # it's no good telling you about one that you won't hear until ten o'clock
    looks = [HOBBIES[p.hobby].format(a=p.first) for p in parents if p.hobby in HOBBIES] + [TRAITS[t].format(a=p.first) for p in parents for t in p.traits]
    dice.shuffle(looks)
    village.babysitting = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                               now=dict(baby, day=day, number=book["number"], visit=known["visits"], noises=noises, done=0, goes=0, note=note, before=known["notes"], notes={n: says[n] for n in note}, wrong={}, looks=looks, last=None, over=False,
                                        out=dice.choice(OUT if len(parents) > 1 else [line.replace("They haven’t", "{a} hasn’t").replace("they’ve put their good coats on", "{a}’s put a good coat on") for line in OUT]).format(p=_both(parents), a=parents[0].first).replace(" are ", " is " if len(parents) == 1 else " are ")))


def _both(folk):
    return " and ".join(p.first for p in folk)


def hint(village, now):
    """Now and then you can see what it is."""
    noise = now["noises"][now["done"]] if now["done"] < NEED else ""
    dice = random.Random(f"hint {village.seed} {now['number']} {now['done']}")
    return WANTS[meaning(village, now["key"], now["visit"])[noise]][3].format(b=now["name"]) if noise and dice.random() < .3 else ""


def give(village, number, want):
    """Try something."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("there’s no baby")
    noise = now["noises"][now["done"]]
    if type(want) is not str or want not in WANTS or want in now["wrong"].get(noise, []):
        raise ValueError("that isn’t going to help")
    parents, dice = [village.people[i] for i in now["parents"]], random.Random(f"home {village.seed} {number}")
    right = meaning(village, now["key"], now["visit"])[noise] == want
    now = dict(now, goes=now["goes"] + 1, last=dict(noise=noise, want=want, right=right, said=WANTS[want][1 if right else 2].format(b=now["name"]), look=now["looks"][now["done"] % len(now["looks"])] if right and now["done"] % 2 == 0 and now["done"] < 2 * len(now["looks"]) else ""))
    if right:
        now.update(done=now["done"] + 1, notes={**now["notes"], noise: want})
    else:
        now["wrong"] = {**now["wrong"], noise: [*now["wrong"].get(noise, []), want]}
    asleep = now["done"] == NEED
    if asleep or now["goes"] >= GOES:
        home = dice.choice(ASLEEP if asleep else AWAKE).format(p=_both(parents), a=parents[0].first, b=now["name"])
        now.update(over=True, asleep=asleep, home=home if len(parents) > 1 else home.replace(" are home", " is home").replace(" come in", " comes in").replace(" look into", " looks into").replace("They stand and look", "They stand there and look"))
        book["known"] = {**book["known"], now["key"]: dict(visits=now["visit"] + 1, notes={**now["before"], **now["notes"]})}
        book["good"] += asleep
        for p in parents:
            p.mood = max(0, min(100, p.mood + (8 if asleep else 3)))
            resident.noticed(village, p, 10 if asleep else 4, "{me} got " + now["name"] + " to sleep, and nobody knows how" if asleep else "{me} minded " + now["name"] + ", so that we could go out")
        if asleep and book["good"] == STAR:
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'Somebody'} has now got five babies to sleep. There’s a waiting list, and some of the people on it haven’t got a baby.", "village", 3, [me] if me else [])
    book["now"] = now
    village.babysitting = book


def tally(village):
    got = _book(village)["good"]
    return got, got >= STAR


def page(village):
    book, shown = _book(village), None
    now = _now(village, book)
    if now:
        parents = [village.people[i] for i in now["parents"]]
        shown = dict(number=now["number"], who=now["who"], name=now["name"], grand=now["grand"], parents=[dict(id=p.id, name=p.name, first=p.first) for p in parents], out=now["out"], done=now["done"], goes=now["goes"], last=now["last"], over=now["over"],
                     visit=now["visit"], note=now["note"], before=now["before"], notes=now["notes"], wrong=now["wrong"], asleep=bool(now.get("asleep")), home=now.get("home", ""))
        if now["over"]:
            shown["all"] = meaning(village, now["key"], now["visit"])
        else:
            shown.update(noise=now["noises"][now["done"]], hint=hint(village, now))
    got, star = tally(village)
    return dict(now=shown, more=_more(village, book) if _babies(village) else 0, got=got, star=star, need=STAR, settle=NEED, goes=GOES, noises=NOISES, wants={key: want[0] for key, want in WANTS.items()})
