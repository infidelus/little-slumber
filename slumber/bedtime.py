"""A bedtime story.

Somebody small won't go to sleep, and you've been sent up to read to them. There isn't a book. You make it up as you go
along, and it's about somebody that they really know.

Every bit of a story is one of three sorts. A quiet bit makes them sleepier, and they get a bit bored. An exciting bit gets them
interested, and wakes them up. A silly bit does a little of what the quiet ones do, without boring them. The same sort twice
running wears thin. There's also something that they'd love to have in it, and something that they really wouldn't, and they'll
tell you both of them before you start.
"""
import random

from . import resident

DAY = 1440
YOUNGEST, OLDEST = 2, 11       # years. Any younger, and they'd rather eat it
OFFER, KEEPS, STAR = 6, 30, 5
AWAKE, KEEN, KEENEST = 7, 4, 6  # how wide awake they start off, how interested, and as interested as anybody can be
DOES = {"cosy": (-2, -1), "silly": (-1, 0), "wild": (1, 2)}

# What can happen, a page at a time: what sort it is, what it's called, and how you put it. {h} is who it's about, {It} and {it} are whoever they met.
PAGES = [
    ("How does it start?", {
        "house": ("cosy", "In a very small house", "Once upon a time, {h} lived in a very small house at the end of a very long lane, and there was always something warm on the stove."),
        "rain": ("cosy", "On a rainy night", "Once upon a time, it was raining, but not on {h}, who was in bed, with both feet on the hot-water bottle."),
        "hat": ("silly", "With a hat", "Once upon a time, {h} bought a hat. It was a very good hat, apart from who was already living in it."),
        "postbox": ("silly", "Inside a postbox", "Once upon a time, {h} got stuck in a postbox, and was sent to the wrong address."),
        "map": ("wild", "With a secret map", "Once upon a time, {h} found a map under the floorboards. It had a big red cross on it, and it was STILL WET."),
        "bang": ("wild", "With a loud bang", "BANG! went the front door. {h} sat up. There was nobody there. There was only a FOOTPRINT, and it was as big as a bath."),
    }),
    ("Where did they go?", {
        "moon": ("cosy", "To the Moon", "So {h} went to the Moon. It was very quiet up there, and very soft, and all of the lights were a long way off."),
        "cloud": ("cosy", "Up on a cloud", "So {h} climbed up on to a cloud. It was like a big pillow, and it was going very slowly to wherever clouds go."),
        "teapot": ("silly", "Into a teapot", "So {h} went into a teapot. It was a lot bigger on the inside, and it smelt of Tuesday."),
        "broccoli": ("silly", "Into a forest of broccoli", "So {h} went into the forest. All of the trees were broccoli, and there was a sign that said “You can’t have any pudding until you’ve eaten the wood”."),
        "sea": ("wild", "Out to sea, in a storm", "So {h} went to sea, in a bathtub, in a storm, and the waves were as high as the CHURCH."),
        "cave": ("wild", "Down into a cave", "So {h} went down into a cave. It was black, and it was dripping, and something in there was BREATHING."),
    }),
    ("Who was there?", {
        "sheep": ("cosy", "A sheep that couldn’t sleep", "And who should be there but a sheep. It couldn’t get to sleep, so it was counting people."),
        "star": ("cosy", "A star that had got lost", "And who should be there but a star, a very little one. It had fallen off the end of the row, and it didn’t know where to go."),
        "goose": ("silly", "A goose, in charge", "And who should be there but a goose. It had a clipboard. It said that it was in charge, and nobody had ever dared to ask what of."),
        "king": ("silly", "A king with no trousers", "And who should be there but a king. He had a crown, and a cloak, and a golden stick, and NO TROUSERS."),
        "dragon": ("wild", "A dragon", "And who should be there but a DRAGON! It was as long as the bus, and there was smoke coming out of it at both ends."),
        "giant": ("wild", "A giant", "And who should be there but a GIANT! His boots were as big as sheds, and he hadn’t cut his toenails since the War."),
    }),
    ("What was the matter?", {
        "blanket": ("cosy", "It had lost its blanket", "{It} had lost a blanket. It was a blue one, with a soft corner, and you can’t do anything without the soft corner."),
        "tired": ("cosy", "It was tired", "{It} was only tired. {It} had been up since the day before yesterday, and nobody had ever said that it was all right to stop."),
        "ladder": ("silly", "It wanted to borrow a ladder", "{It} wanted to borrow a ladder. “What for?” said {h}. “I’d rather not say,” said {it}, and went pink."),
        "sneeze": ("silly", "It had a sneeze coming", "{It} had a sneeze coming. It’d been coming for a hundred years. “Ah,” said {it}. “Aah. AAAH.” Then it went away again."),
        "hungry": ("wild", "It was hungry", "{It} was HUNGRY. “I’m going to eat you,” said {it}, “and I’m going to start with the HAT.”"),
        "behind": ("wild", "Something was behind it", "{It} was shaking all over. “It isn’t ME that you want to worry about,” said {it}. “It’s what’s BEHIND me.”"),
    }),
    ("So what did {h} do?", {
        "song": ("cosy", "Sang a very long song", "So {h} sang a song. It was the only one that {h} knew, and it had eleven verses, and they were all about a river."),
        "cocoa": ("cosy", "Made some cocoa", "So {h} made some cocoa. They blew on it. They sat there, and they drank it, and they didn’t need to say anything at all."),
        "bucket": ("silly", "Put a bucket on its head", "So {h} said “Excuse me”, and put a bucket on its head. Nobody had ever tried that before. “Ooh,” said {it}, in an echoey sort of way."),
        "joke": ("silly", "Told it a joke", "So {h} told it the one about the duck. {It} laughed so much that a button came off, and it hadn’t even been wearing any buttons."),
        "run": ("wild", "Ran for it", "So {h} RAN, over the top, and under the bottom, and round and round and ROUND, and it was getting CLOSER, and CLOSER!"),
        "umbrella": ("wild", "Fought it with an umbrella", "So {h} took out an umbrella. “En garde!” said {h}. CLANG! went the umbrella. SWISH! went {it}. CLANG! SWISH! CLANG!"),
    }),
    ("How does it end?", {
        "yawn": ("cosy", "Everybody yawned", "And {it} yawned. That made {h} yawn. Then the Moon yawned, and the trees yawned, and it went all the way round the world, until it got to… you."),
        "lights": ("cosy", "They went home, slowly", "And they went home, very slowly, the long way round. One by one, all of the lights went out. That one. And that one. And… that one."),
        "job": ("silly", "It got a job in the shop", "And {it} got a job in the village shop, on the till, and was very good at it, and you’re not to stare. The end."),
        "thursdays": ("silly", "Happily, apart from Thursdays", "And they all lived happily ever after, apart from on Thursdays, when they had to do the bins. The end."),
        "boom": ("wild", "It all blew up", "And then it all BLEW UP! BOOM! There were bits of it coming down until the weekend. The end!"),
        "knock": ("wild", "There was a knock at the window", "And they thought that it was all over. But then, that very night, at a window JUST LIKE THAT ONE… there was a KNOCK."),
    }),
]
THEM = {"sheep": "the sheep", "star": "the star", "goose": "the goose", "king": "the king", "dragon": "the dragon", "giant": "the giant"}
# What they'd love, and what they wouldn't. They're all places or people, so there's always somewhere to put them.
WANTS = {"moon": "the Moon", "cloud": "a cloud", "teapot": "a teapot", "broccoli": "broccoli", "sea": "the sea", "cave": "a cave", "sheep": "a sheep", "star": "a star", "goose": "a goose", "king": "a king", "dragon": "a dragon", "giant": "a giant"}
ASKS = ["Can it have {want} in it? And NOT {not_}. I don’t like {not_}.", "I want one with {want}. If there’s {not_} in it I’m going to scream.", "It’s got to have {want}. The last one had {not_}, and I had to sleep with the light on."]
BIG = ["I haven’t had one of these for years. Has it got {want} in it? I’d rather not have {not_}. It’s silly, I know.", "I can’t get off. I’ve tried everything. Something with {want} might do it. Not {not_}. Not at this time of night."]
SAYS = {
    "want": ["YES. I KNEW there’d be {want}.", "That’s my favourite. Say that bit again.", "Is it a nice one? It’s a nice one. I can tell."],
    "not_": ["No! I SAID not {not_}!", "I don’t like this bit. Is the door shut? Is it PROPERLY shut?", "You PROMISED."],
    "again": ["You’ve just done that.", "That’s the same as the last bit, only different.", "Mum does more things in hers."],
    "cosy": ["That’s nice.", "I’m not tired. I’m only lying down.", "Was it warm?", "Mm."],
    "silly": ["That’s not REAL.", "You made that up!", "Do that voice again.", "That’s the vicar. That’s what the vicar’s like."],
    "wild": ["And THEN what?", "Did they DIE?", "Do the noise again! Do it LOUDER!", "I’m not scared. Are you scared?"],
    "water": ["Can I have a glass of water?", "I need the toilet.", "How many more pages has it got?", "What’s that on the ceiling?"],
}
GROWN = {"again": ["You’ve just done that. I don’t mind. I’m only saying."], "not_": ["Oh. I did say. No, no. Carry on."], "water": ["I might just get up and check the back door."], "wild": ["Good heavens. And then what?"], "want": ["Oh, I do like {want}."]}
ASLEEP = ["You stop. There’s no noise at all, apart from somebody breathing.", "You do the next line very quietly, and there’s nobody left to hear it.", "One hand’s still got hold of your sleeve. You wait until it hasn’t."]
UP = ["{c} is standing on the bed. “ANOTHER one!” says {c}. You can hear somebody coming up the stairs.", "“I’m not tired at ALL now,” says {c}, and it’s true. Downstairs, somebody puts their head in their hands."]


def _book(village):
    return dict(dict(now=None, told=0, slept=0, books=[], been=[]), **(village.stories_told or {}))


def _small(village, p):
    return YOUNGEST <= p.age(village.today()) <= OLDEST


def _could(p):
    return bool(p and p.alive and p.home and not (p.you or p.guest or p.visiting or p.left))


def listeners(village, book=None):
    """Whoever won't go to sleep: the children, or anybody else, if there aren't any."""
    book, today = book or _book(village), village.minute // DAY
    done = {who for who, day in book["been"] if day == today}
    folk = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if _could(p) and p.id not in done]
    small = [p for p in folk if _small(village, p)] or [p for p in folk if village.is_adult(p)]
    small.sort(key=lambda p: random.Random(f"up {village.seed} {today} {p.id}").random())
    return small[:OFFER]


def heroes(village, child):
    """Three people for it to be about. They're the ones that a child thinks about the most, for better or worse."""
    known = [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if p is not child and p.home and not (p.guest or p.visiting) and (village.is_adult(p) or p.you)]
    known.sort(key=lambda p: (not p.you, -abs(child.relations.get(p.id, 0)), int(p.id[1:])))
    return known[:3]


def _now(village, book):
    now = book["now"]
    return now if now and now["day"] == village.minute // DAY and _could(village.people.get(now["who"])) else None


def start(village, who, hero):
    book = _book(village)
    if _now(village, book):
        raise ValueError("you’re in the middle of one")
    if type(who) is not str or who not in [p.id for p in listeners(village, book)]:
        raise ValueError("they’re already asleep")
    child = village.people[who]
    if type(hero) is not str or hero not in [p.id for p in heroes(village, child)]:
        raise ValueError("they’ve never heard of anybody called that")
    dice = random.Random(f"story {village.seed} {book['told']} {who}")
    want, not_ = dice.choice(list(PAGES[1][1])), dice.choice(list(PAGES[2][1]))
    if dice.random() < .5:
        want, not_ = not_, want
    now = dict(who=who, hero=hero, day=village.minute // DAY, number=book["told"], want=want, not_=not_, picks=[], awake=AWAKE, keen=KEEN, over="",
               said=dice.choice(ASKS if _small(village, child) else BIG).format(want=WANTS[want], not_=WANTS[not_]))
    village.stories_told = dict(book, now=now, told=book["told"] + 1, been=[one for one in book["been"] if one[1] == now["day"]] + [[who, now["day"]]])


def choices(village, now):
    """Three ways that it could go on: one of each sort, with whatever they've asked for, and whatever they haven't."""
    if now["over"] or len(now["picks"]) >= len(PAGES):
        return []
    page, dice = PAGES[len(now["picks"])][1], random.Random(f"page {village.seed} {now['number']} {len(now['picks'])}")
    found = []
    for kind in DOES:
        some = [key for key, one in page.items() if one[0] == kind]
        found.append(next((key for key in some if key in (now["want"], now["not_"])), None) or dice.choice(some))
    dice.shuffle(found)
    return found


def after(now, page, key):
    """How they are, once they've heard it: how wide awake, how interested, and what sort of thing they'll say."""
    kind = PAGES[page][1][key][0]
    last = PAGES[page - 1][1][now["picks"][page - 1]][0] if page else None
    up, more = DOES[kind]
    why = kind
    if key == now["want"]:
        up, more, why = min(up, 0) - 1, 2, "want"
    elif key == now["not_"]:
        up, more, why = 2, 0, "not_"
    elif kind == last:
        more, why = more - 1, "again"
    awake, keen = min(9, now["awake"] + up), min(KEENEST, now["keen"] + more)
    if keen <= 0 and awake > 0:
        awake, keen, why = min(9, awake + 2), 2, "water"           # nobody ever went to sleep because they were bored
    return max(0, awake), keen, why


def tell(village, page, key):
    """The next bit. The page number has to be right, so that pressing twice doesn't skip one."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"]:
        raise ValueError("there’s nobody listening")
    if type(page) is not int or page != len(now["picks"]):
        raise ValueError("you’ve already done that bit")
    if type(key) is not str or key not in choices(village, now):
        raise ValueError("that isn’t how it goes")
    child, dice = village.people[now["who"]], random.Random(f"says {village.seed} {now['number']} {page}")
    awake, keen, why = after(now, page, key)
    lines = SAYS[why] if _small(village, child) else GROWN.get(why, SAYS[why][:2])
    now = dict(now, picks=[*now["picks"], key], awake=awake, keen=keen, said=dice.choice(lines).format(want=WANTS[now["want"]], not_=WANTS[now["not_"]]))
    if awake <= 0 or len(now["picks"]) == len(PAGES):
        now["over"] = "asleep" if awake <= 0 else "up"
        now["said"] = dice.choice(ASLEEP if awake <= 0 else UP).format(c=child.first)
        book["slept"] += awake <= 0
        book["books"] = [dict(who=child.id, name=child.name, hero=now["hero"], heroname=village.people[now["hero"]].first, picks=now["picks"], slept=awake <= 0, date=village.today().isoformat()), *book["books"]][:KEEPS]
        village.stories_told = dict(book, now=now)
        _afterwards(village, child, village.people[now["hero"]], now)
    village.stories_told = dict(book, now=now)


def _afterwards(village, child, hero, now):
    """Somebody small will tell whoever it was about, in the morning, with actions."""
    met = WANTS[now["picks"][2]] if len(now["picks"]) > 2 else "a hat"
    if now["over"] == "asleep":
        resident.noticed(village, child, 14, f"{{me}} told {child.first} a story, and did all of the voices")
    if hero.alive and not hero.you:
        resident.noticed(village, hero, 6, f"{{me}} put {hero.first} in a story, with {met}")
    if village.stories_told["slept"] == STAR and now["over"] == "asleep":
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} has got five people off to sleep with nothing but a story. The vicar does it most Sundays, but not on purpose.", "village", 3, [me] if me else [])


def stop(village):
    village.stories_told = dict(_book(village), now=None)


def _pages(hero, picks):
    it = THEM.get(picks[2], "") if len(picks) > 2 else ""
    return [PAGES[n][1][key][2].format(h=hero, it=it, It=it[:1].upper() + it[1:]) for n, key in enumerate(picks)]


def title(hero, picks):
    return f"{hero} and the {THEM[picks[2]].split(' ')[1].capitalize()}" if len(picks) > 2 else f"{hero} and the Very Short Story"


def page(village):
    book = _book(village)
    now, telling = _now(village, book), None
    if now:
        child, hero, n = village.people[now["who"]], village.people[now["hero"]], len(now["picks"])
        telling = dict(who=dict(id=child.id, name=child.name, first=child.first), hero=dict(id=hero.id, first=hero.first), small=_small(village, child), page=n, pages=len(PAGES), picks=now["picks"], lines=_pages(hero.first, now["picks"]), says=now["said"], awake=now["awake"], most=9,
                       bored=now["keen"] <= 1, over=now["over"], ask=PAGES[n][0].format(h=hero.first) if not now["over"] else "", ways=[[key, PAGES[n][1][key][1]] for key in choices(village, now)], title=title(hero.first, now["picks"]) if now["over"] else "")
    got, star = tally(village)
    return dict(now=telling, got=got, star=star, need=STAR, night=not 6 * 60 <= village.minute % DAY < 18 * 60,
                folk=[dict(id=p.id, name=p.name, first=p.first, age=p.age(village.today()), heroes=[dict(id=h.id, first=h.first, name=h.name, you=bool(h.you)) for h in heroes(village, p)]) for p in listeners(village, book)],
                books=[dict(title=title(one["heroname"], one["picks"]), picks=one["picks"], lines=_pages(one["heroname"], one["picks"]), who=dict(id=one["who"], name=one["name"]), hero=one["hero"], slept=one["slept"]) for one in book["books"]])


def tally(village):
    """How many people you've got off to sleep."""
    got = _book(village)["slept"]
    return got, got >= STAR
