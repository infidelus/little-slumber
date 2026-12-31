"""A parcel for next door.

They're out, so you've taken it in. It isn't yours, and you can't open it. But you can lift it, and shake it, and squeeze it, and
sniff it, and nobody would ever know. You've time to do three of those before they come round for it, and then you can tell them
what it is.

Everything that you notice is true. There are always six things that it might be, they'd all fit in a parcel of that shape, and
there's always a way to be certain. It's rather more likely than not to be something to do with whatever they do all day.
"""
import random

from . import resident, words

DAY = 1440
POKES, STAR, A_DAY, KEEPS = 3, 6, 3, 60

# name, shape, lift, shake, squeeze, sniff, listen, whose it might be, and what became of it. Only add new ones at the end.
THINGS = {
    "track": ("some railway track", "long", "middling", "rattle", "hard", "oil", "silent", "model trains", "The 4.15 now goes under the sofa, and comes out again at about twenty past."),
    "spade": ("a folding spade", "long", "heavy", "rattle", "hard", "nothing", "silent", "metal detecting", "It folds up beautifully. It’s done it twice, both times while somebody was digging."),
    "detector": ("a metal detector", "long", "middling", "still", "hard", "nothing", "hum", "metal detecting", "It’s already found the letterbox, the bath, and next door’s hip."),
    "cribboard": ("a cribbage board", "long", "light", "rattle", "hard", "polish", "silent", "cribbage", "It’s got all its pegs. The old one had three pegs, and a matchstick called Geoffrey."),
    "umbrella": ("an umbrella", "long", "light", "still", "springy", "rubber", "silent", "", "It’s been left on the bus already. It’s had a better week than anybody."),
    "rod": ("a fishing rod", "long", "light", "rattle", "springy", "nothing", "silent", "fishing", "There’s one careful owner, and one careless fish."),
    "rug": ("a hearthrug", "long", "heavy", "still", "soft", "wool", "silent", "", "The dog next door but one has been told that it isn’t for dogs. The dog’s lying on it."),
    "rock": ("an enormous stick of rock", "long", "heavy", "still", "hard", "sweet", "silent", "", "It says “Skegness” all the way through. They’ve got as far as the first G."),
    "jigsaw": ("a jigsaw", "flat", "middling", "rattle", "hard", "paper", "silent", "", "It’s two thousand pieces of sky. There’s a bird in it somewhere, apparently."),
    "paints": ("some tubes of paint", "flat", "light", "rattle", "soft", "oil", "silent", "painting", "There are eleven blues. The pond’s only the one blue, but it’s nice to be asked."),
    "frame": ("an empty picture frame", "flat", "middling", "still", "hard", "polish", "silent", "painting", "It’s been hung up empty. Four people have said how good the likeness is."),
    "record": ("a gramophone record", "flat", "light", "slide", "springy", "paper", "silent", "", "It’s forty minutes of steam trains. The cat’s asked for the other side."),
    "calendar": ("a calendar of cats", "flat", "light", "rustle", "crisp", "paper", "silent", "", "March is a disappointment. Nobody turns over to April until it’s time, though. That’s the rule."),
    "darts": ("a new set of darts", "flat", "light", "jingle", "hard", "nothing", "silent", "darts", "They’re tungsten. They go in much deeper, wherever it is that they go."),
    "tray": ("a tea tray", "flat", "middling", "still", "springy", "nothing", "silent", "", "It’s got a picture of a castle on it, and it makes a noise like thunder if you drop it, and they have."),
    "shirt": ("a new shirt", "flat", "light", "still", "soft", "lavender", "silent", "", "It’s for best. It’s in the drawer, with the other one that’s for best."),
    "cheese": ("a whole cheese", "round", "heavy", "still", "crisp", "cheese", "silent", "", "It’s in the shed now. The mice have formed a queue."),
    "tins": ("a set of cake tins", "round", "middling", "jingle", "hard", "nothing", "silent", "baking", "They fit inside each other. Nobody’s been able to get the little one out."),
    "fruitcake": ("a fruit cake", "round", "middling", "still", "springy", "sweet", "silent", "baking", "It’s from an aunt. It’s the same one that they sent the aunt."),
    "lampshade": ("a lampshade", "round", "light", "still", "crisp", "nothing", "silent", "", "It’s got a fringe. Everybody who’s been to see it has tried it on."),
    "dartboard": ("a dartboard", "round", "heavy", "still", "springy", "nothing", "silent", "darts", "It’s on the back of the kitchen door. You’re to shout before you go in."),
    "bathsalts": ("some bath salts", "round", "middling", "rustle", "crisp", "lavender", "silent", "", "It said a spoonful. There were bubbles coming out of the letterbox by six."),
    "hat": ("a hat", "round", "light", "still", "soft", "wool", "silent", "knitting", "It’s been to church, and to the shop, and out to look at the bins."),
    "drum": ("a tambourine", "round", "light", "jingle", "crisp", "nothing", "silent", "", "There was a note with it, from somebody’s sister. It said “Now you’ll see what it’s like”."),
    "clock": ("an alarm clock", "square", "middling", "rattle", "hard", "nothing", "tick", "", "It’s in a drawer, inside a sock, inside another drawer. It’s still very loud."),
    "floats": ("a box of fishing floats", "square", "light", "rattle", "hard", "polish", "silent", "fishing", "There’s one for every sort of water, and none of them’s been troubled by a fish."),
    "wellies": ("a pair of wellingtons", "square", "heavy", "slide", "springy", "rubber", "silent", "", "They’re both left ones. There’s somebody in Kettering with the other two."),
    "honey": ("six jars of honey", "square", "heavy", "jingle", "hard", "sweet", "silent", "", "They’re on the fourth jar. Nobody can let go of the spoon."),
    "engine": ("a very small engine", "square", "heavy", "still", "hard", "oil", "silent", "model trains", "It’s got its own whistle. It’s had its own birthday."),
    "dictionary": ("a rhyming dictionary", "square", "heavy", "slide", "hard", "paper", "silent", "poetry", "There’s nothing in it for “duckweed”. There’s been a letter to the publishers."),
    "ink": ("a bottle of purple ink", "square", "light", "slosh", "hard", "paper", "silent", "poetry", "It’s for the final version. The tablecloth’s had the first version."),
    "nestbox": ("a nesting box", "square", "light", "rattle", "hard", "sawdust", "silent", "birdwatching", "It’s up on the wall, and somebody’s moved in. It’s a wasp, but they’re very pleased."),
    "binoculars": ("some binoculars", "square", "middling", "slide", "knobbly", "leather", "silent", "birdwatching", "You can see a wren’s eyebrows. You can also see into the Post Office."),
    "hen": ("a hen", "square", "middling", "rustle", "knobbly", "straw", "cluck", "", "They’d sent off for a pen. She’s called Biro, and she’s got the good cushion."),
    "bulbs": ("some tulip bulbs", "square", "heavy", "rustle", "knobbly", "soil", "silent", "vegetables", "They’ve gone in upside down, on advice. Australia’s in for a treat."),
    "socks": ("nine pairs of socks", "lumpy", "light", "still", "soft", "wool", "silent", "", "One sock had gone by the weekend. Nobody’s been in, and nobody’s been out."),
    "wool": ("a great deal of wool", "lumpy", "heavy", "still", "soft", "wool", "silent", "knitting", "It’s going to be a jumper, unless it’s a blanket. It’ll know when it gets there."),
    "potatoes": ("some seed potatoes", "lumpy", "heavy", "slide", "knobbly", "soil", "silent", "vegetables", "They’re in egg boxes, on the windowsill, all facing the same way. It’s like being watched."),
    "handbell": ("a handbell", "lumpy", "middling", "jingle", "knobbly", "polish", "silent", "bell-ringing", "It’s for calling people to the table. There’s only the one of them there, so they ring it, and then they come."),
    "rope": ("a new bell rope", "lumpy", "heavy", "still", "springy", "straw", "silent", "bell-ringing", "The old one’s been cut up, and everybody’s had a bit. Nobody knows what to do with their bit."),
    "pillow": ("a pillow", "lumpy", "light", "rustle", "soft", "lavender", "silent", "", "It’s full of feathers. You can hear it thinking, if you lie very still."),
    "duck": ("a rubber duck", "lumpy", "middling", "still", "springy", "rubber", "squeak", "", "It’s for the bath. It’s got a captain’s hat on, and it’s taken over."),
    "hose": ("a garden hose", "lumpy", "heavy", "slosh", "springy", "rubber", "silent", "vegetables", "It reaches as far as the gate. It reaches as far as you, if you’re standing at the gate."),
}
# What you can do to it, which answer that gives you, and what each answer feels like.
DO = {"lift": "Lift it up", "shake": "Shake it", "squeeze": "Squeeze it", "sniff": "Sniff it", "listen": "Listen to it"}
NOTICE = {
    "lift": {"light": "It weighs nothing at all. You nearly throw it over your shoulder.", "middling": "It’s about as heavy as a cat. It’s one of the lighter cats.", "heavy": "It’s ever so heavy. You make a noise, and put it down again."},
    "shake": {"still": "Nothing moves. Whatever it is, it knows its place.", "rattle": "It rattles. There’s more than one of something in there.", "slide": "Something slides down to one end. Then it slides back.", "rustle": "It rustles, like somebody opening a bag of crisps in church.", "jingle": "It jingles. You stop, and look round, and nobody heard.", "slosh": "It sloshes. You put it down the right way up, whichever way that is."},
    "squeeze": {"soft": "It’s soft. Your thumb goes in as far as the knuckle.", "hard": "It’s as hard as a table.", "springy": "It gives a bit, and then it pushes back.", "knobbly": "It’s all knobs.", "crisp": "It crackles, so you stop straight away. There’s a mark. It was probably there already."},
    "sniff": {"nothing": "It smells of brown paper, and of the van.", "wool": "It smells of sheep, a long time ago.", "rubber": "It smells of rubber.", "soil": "It smells of earth. There’s a bit on your nose.", "cheese": "Oh, dear. It’s either cheese, or it’s bad news.", "lavender": "It smells of lavender, and other people’s aunts.", "oil": "It smells of oil.", "sweet": "It smells sweet. You sniff it again, to be thorough.", "paper": "It smells of a new book.", "polish": "It smells of polish.", "sawdust": "It smells of sawdust. You sneeze, and it’s all over the label.", "leather": "It smells of leather, like the inside of a very good handbag.", "straw": "It smells of straw."},
    "listen": {"silent": "You put your ear on it. There’s nothing. You do feel that it’s listening to you.", "tick": "It’s ticking.", "hum": "It’s humming, very quietly, on one note.", "squeak": "There’s a very small squeak when you lean on it.", "cluck": "It says “Buk”. You wait. It says it again."},
}
# Why you can't, when it would give the whole thing away.
SPOILT = {
    "lift": "It came on a trolley, and it’s still on the trolley.", "shake": "It says “Do not shake”, and somebody’s underlined it.", "squeeze": "There’s cardboard all round it, so you can’t squeeze it.",
    "sniff": "It’s come all the way from Grimsby next to some kippers, so there’s no point in sniffing it.", "listen": "Somebody’s mowing the lawn, so you can’t listen to it.",
}
PLACE = {"lift": 2, "shake": 3, "squeeze": 4, "sniff": 5, "listen": 6}
RIGHT = {
    "chatty": "“How did you KNOW?” says {a}, and tells you about all of the other parcels, since 1988.", "nosy": "“You’ve been squeezing it,” says {a}. “It’s what I’d have done.”", "kind": "“Aren’t you clever?” says {a}. “Come round, and have a look at it.”",
    "grumpy": "“I know what it is,” says {a}. “I bought it.” But {a} looks at you twice.", "shy": "{a} goes pink, and says that it was meant to be a secret, but not from you.", "proud": "“The very best sort,” says {a}, and holds it so that everybody in the road can see.",
    "dreamy": "“Is it?” says {a}. “I’d forgotten. How lovely.”", "tidy": "“It is,” says {a}, and straightens the string, and looks at the thumb mark, and looks at your thumb.", "daring": "“Let’s have a go of it,” says {a}. “Now. Out here.”",
    "honest": "“I’ll be honest with you,” says {a}, “I’d have shaken it.”", "early": "“It should have come at seven,” says {a}. “I was up. I’d have been up at five.”", "nightowl": "“I sent off for that at two in the morning,” says {a}. “I thought I’d dreamt it.”",
}
WRONG = ["“{guess}?” says {a}. “What would I want with that?” They look at the parcel for quite a long time.", "“I do hope not,” says {a}. “I sent off for {real}.”", "“No,” says {a}, slowly. “Why? What have you done to it?”", "{a} laughs so much that they have to sit down on your step. It’s {real}."]


def _book(village):
    return dict(dict(now=None, number=0, day=None, today=0, right=0, wrong=0, had=[]), **(village.parcels or {}))


def _neighbours(village):
    """Whoever lives nearest to you, or anybody at all, if you don't live here."""
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if p.home and village.is_adult(p) and not (p.you or p.guest or p.visiting or p.left)]
    me = resident.you(village) if village.you else None
    if me and me.home:
        x, y = village.map.places[me.home]["door"]
        far = {place: abs(village.map.places[place]["door"][0] - x) + abs(village.map.places[place]["door"][1] - y) for place in {p.home for p in folk}}
        folk = [p for p in folk if p.home != me.home]
        folk.sort(key=lambda p: (far[p.home], int(p.id[1:])))
        folk = folk[:12] or folk
    return folk


def certain(real, might, spoilt=(), tries=POKES):
    """The fewest things that you could do to it and be sure, or None if there's no way to be sure in time."""
    ways = [way for way in PLACE if way not in spoilt]
    best = None
    for chosen in range(1, 1 << len(ways)):
        some = [way for n, way in enumerate(ways) if chosen >> n & 1]
        if len(some) <= tries and all(any(THINGS[one][PLACE[way]] != THINGS[real][PLACE[way]] for way in some) for one in might if one != real):
            best = min(best or 9, len(some))
    return best


def _pack(village, number, person, before):
    dice = random.Random(f"parcel {village.seed} {number}")
    fresh = [key for key in THINGS if key not in before] or list(THINGS)
    theirs = [key for key in fresh if THINGS[key][7] == person.hobby]
    real = dice.choice(theirs if theirs and dice.random() < .6 else fresh)
    others = [key for key in THINGS if key != real and THINGS[key][1] == THINGS[real][1]]
    best = None
    for _ in range(80):
        might = [real, *dice.sample(others, 5)]
        # Anything that would settle it straight away is spoilt, as long as there's still a way to be sure.
        spoilt = [way for way in PLACE if all(THINGS[one][PLACE[way]] != THINGS[real][PLACE[way]] for one in might[1:])]
        need = certain(real, might, spoilt)
        if need and len(spoilt) <= 2 and (best is None or len(spoilt) < len(best[1])):
            best = might, spoilt
    if best is None:
        might = [real, *dice.sample(others, 5)]
        while not certain(real, might):
            might = [real, *dice.sample(others, 5)]
        best = might, []
    dice.shuffle(best[0])
    return real, best[0], best[1]


def _now(village, book):
    now = book["now"]
    if not now or now["day"] != village.minute // DAY:
        return None
    person = village.people.get(now["who"])
    return now if person and person.alive and not person.left else None


def _more(village, book):
    return A_DAY - (book["today"] if book["day"] == village.minute // DAY else 0)


def start(village):
    """There's a knock at the door, and it's a van."""
    book = _book(village)
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("you’ve already got one, on the hall table")
    folk = _neighbours(village)
    if _more(village, book) <= 0 or not folk:
        raise ValueError("the van’s been, and it isn’t coming back until tomorrow")
    lately = [one["who"] for one in book["had"][:4]]
    person = random.Random(f"for {village.seed} {book['number']}").choice([p for p in folk if p.id not in lately] or folk)
    real, might, spoilt = _pack(village, book["number"], person, [one["key"] for one in book["had"][:20]])
    day = village.minute // DAY
    village.parcels = dict(book, day=day, today=book["today"] + 1 if book["day"] == day else 1, number=book["number"] + 1,
                           now=dict(day=day, number=book["number"], who=person.id, real=real, might=might, spoilt=spoilt, done=[], over=False, guess="", said=""))


def _going(village, number):
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"] or type(number) is not int or number != now["number"]:
        raise ValueError("it isn’t on the hall table any more")
    return book, now


def poke(village, number, way):
    book, now = _going(village, number)
    if type(way) is not str or way not in DO:
        raise ValueError("you can’t do that to somebody else’s parcel")
    if way in now["spoilt"]:
        raise ValueError(SPOILT[way][0].lower() + SPOILT[way][1:-1])
    if way in now["done"]:
        raise ValueError("you’ve done that already, and nothing’s changed")
    if len(now["done"]) >= POKES:
        raise ValueError("there’s somebody coming up the path")
    village.parcels = dict(book, now=dict(now, done=[*now["done"], way]))


def say(village, number, key):
    """They're on the step, and you can't help yourself."""
    book, now = _going(village, number)
    if type(key) is not str or key not in now["might"]:
        raise ValueError("it can’t be one of those. It wouldn’t fit")
    person, dice, right = village.people[now["who"]], random.Random(f"guess {village.seed} {number}"), key == now["real"]
    guess, real = THINGS[key][0], THINGS[now["real"]][0]
    said = (RIGHT[dice.choice(person.traits)] if right else dice.choice(WRONG)).format(a=person.first, guess=guess[0].upper() + guess[1:], real=real)
    book.update(right=book["right"] + right, wrong=book["wrong"] + (not right), now=dict(now, over=True, guess=key, said=said),
                had=[dict(who=person.id, name=person.name, key=now["real"], right=right), *book["had"]][:KEEPS])
    village.parcels = book
    person.mood = min(100, person.mood + 3)
    resident.noticed(village, person, 8 if right else 3, f"{{me}} took in a parcel, and knew that it was {real}" if right else f"{{me}} took in a parcel, and thought that it was {guess}")
    if right and book["right"] == STAR:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} has known what was in six parcels without opening any of them. People have started having things sent to the pub.", "village", 3, [me] if me else [])


def tally(village):
    got = _book(village)["right"]
    return got, got >= STAR


def page(village):
    book = _book(village)
    now, shown = _now(village, book), None
    if now:
        person = village.people[now["who"]]
        shown = dict(number=now["number"], who=dict(id=person.id, name=person.name, first=person.first), hobby=words.HOBBIES[person.hobby][1] if person.hobby in words.HOBBIES else "", shape=THINGS[now["real"]][1], left=POKES - len(now["done"]),
                     why=[SPOILT[way] for way in now["spoilt"]], ways=[[way, name, way in now["done"] or way in now["spoilt"]] for way, name in DO.items()], noticed=[[way, THINGS[now["real"]][PLACE[way]], NOTICE[way][THINGS[now["real"]][PLACE[way]]]] for way in now["done"]],
                     might=[[key, THINGS[key][0]] for key in now["might"]], over=now["over"], said=now["said"], guess=now["guess"], real=[now["real"], THINGS[now["real"]][0], THINGS[now["real"]][8]] if now["over"] else None)
    got, star = tally(village)
    return dict(now=shown, more=_more(village, book), got=got, wrong=book["wrong"], star=star, need=STAR,
                had=[dict(id=one["who"], name=one["name"], here=bool(village.people.get(one["who"]) and village.people[one["who"]].alive), key=one["key"], thing=THINGS[one["key"]][0], after=THINGS[one["key"]][8], right=one["right"]) for one in book["had"] if one["key"] in THINGS])
