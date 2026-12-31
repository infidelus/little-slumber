"""A walk with somebody.

Everybody has one place that they'd rather be than anywhere else, and it isn't where they work, and it isn't where they're
always to be found. They won't tell you where it is, but they'll go for a walk with you, and at every stop they let something
slip about it. You choose the way. If you end up there, they'll stop, and they'll tell you why.

What they say on the way is about whoever's really in there, and what they really think of them. Which place is whose is
worked out from who they are, so it's always the same one, and only what you've been shown has to be saved.
"""

import random

from . import resident, words
from .people import JOBS

START, STOPS = "green", 6      # where you meet, and how many places there's time for
NEAREST = 3                    # how many ways there are to go from anywhere, at least
STAR = 5                       # places that you've been shown
OFFER = 8                      # how many people are asked, at a time
KEEPS = 60

# What each place is like. Anything that you could have an argument about is left out, so that nobody's misled.
LIKE = {
    "green": dict(roof=False, people=True, smell=False, grow=True), "pond": dict(water=True, roof=False, animals=True),
    "field": dict(water=False, roof=False, people=False, animals=True, grow=True), "allotments": dict(water=False, roof=False, animals=False, old=False, grow=True),
    "wood": dict(water=False, roof=False, people=False, old=True, grow=True), "bridge": dict(water=True, roof=False, smell=False, old=True, grow=False),
    "church": dict(water=False, roof=True, people=False, animals=False, old=True, grow=False), "pub": dict(water=False, roof=True, people=True, smell=True, old=True, grow=False),
    "shop": dict(water=False, roof=True, people=True, animals=False, grow=False), "bakery": dict(water=False, roof=True, people=True, animals=False, smell=True, old=False, grow=False),
    "school": dict(water=False, roof=True, people=True, animals=False, grow=False), "hall": dict(water=False, roof=True, animals=False, grow=False),
    "surgery": dict(water=False, roof=True, animals=False, smell=True, old=False, grow=False), "farm": dict(water=False, people=False, animals=True, smell=True),
    "churchyard": dict(water=False, roof=False, people=False, animals=False, smell=False, old=True, grow=True),
}
HINTS = {
    ("water", True): "I like to be able to hear water.", ("water", False): "I’m not one for water. It gets everywhere.",
    ("roof", True): "I like to have a roof over me.", ("roof", False): "I’m better outdoors. Roofs make me want to look up at them.",
    ("people", True): "I like a bit of company, even if I don’t talk to it.", ("people", False): "I like it when there’s nobody else there.",
    ("animals", True): "It’s nice to have something about with more than two legs.", ("animals", False): "I don’t want anything with four legs looking at me. Not when I’m thinking.",
    ("smell", True): "I’d know it with my eyes shut. It’s the smell.", ("smell", False): "It doesn’t smell of anything. You notice, after a bit.",
    ("old", True): "It was there before any of us. I find that a help.", ("old", False): "I don’t care for old places. I get enough of that in the mirror.",
    ("grow", True): "I like to see something growing.", ("grow", False): "There’s nothing green about it. I’ve got green at home.",
}
# Why, when you get there.
WHY = {
    "green": ["There was a fair here, when I was six. I got lost, and I had a lovely time. I’ve never told my mother that I wasn’t lost.", "If you sit just here, you can see everybody’s front door, and none of them can see that you’re looking. I like to know that they’re all in."],
    "pond": ["I come here when I can’t make my mind up. I ask the ducks. They’ve never once been any help, and I go home feeling a lot better.", "I fell in, the day before I started school. Somebody fished me out, and gave me a toffee. I’ve felt lucky here ever since."],
    "field": ["You can shout here. I don’t do it often. It’s only that you can.", "I lay down here once, just for a minute, and when I woke up there was a cow on each side of me, lying down as well. Nobody’s ever been so nice."],
    "allotments": ["My grandad had the end one. He’d let me sit in the shed when it rained, and he never asked what was the matter. That’s it. That’s the shed.", "Everything here’s going to be something. Even that, probably."],
    "wood": ["There’s a tree in here with my name on it. I was nine, and I ran out of time, so it only says the first half.", "It’s the only place where I don’t think about what’s for tea."],
    "bridge": ["You drop a stick in, and it goes. You can’t get it back, and it’s not your fault. I’ve dropped all sorts of things in here, and some of them weren’t sticks.", "I stood here on the day that I nearly went away. I had the suitcase and everything. Then somebody came by, and asked if I wanted a lift home, and I did."],
    "church": ["I’m not here on Sundays. I come when it’s empty, and sit at the back. It creaks, and I creak, and we get on.", "There’s a mouse carved under that seat. Nobody knows who did it. I found it when I was seven, and I come and see if it’s all right."],
    "pub": ["Not for that. It’s that chair, there. My dad sat in it. If I sit in the one next to it, it’s nearly the same.", "I came in here on my first day, and didn’t know a soul, and somebody moved up. That’s all. They just moved up."],
    "shop": ["When I was small, I wanted to live in here. I’d worked out where the bed would go. It’d go there, where the sprouts are.", "They kept a bill for my family, one winter, and it never got mentioned again. I still think about that when I’m buying eggs."],
    "bakery": ["I had a bad year, once, and I used to come and stand here at six in the morning, because it was warm. They always gave me a roll, and they never said a word.", "It smells the way that my gran’s house did. It isn’t the same bread. I’ve asked."],
    "school": ["I learned to read in there, by that window. It was the word “hedgehog”. I can still see it.", "That’s my peg, the third one along. It’s got somebody else’s coat on it now. I like to see that it’s being used."],
    "hall": ["I danced in there, once, with everybody watching, and I didn’t mind. It’s never happened again, but I know that it can.", "I was a tree in the school play. I had one line, and it was “Whoosh”. They clapped. I come and stand on the stage, sometimes, when there’s nobody in."],
    "farm": ["There was a calf that wouldn’t stand up, and they let me stay with it all night. It stood up at ten past five. I was the first to know.", "You can lean on that gate for as long as you like, and people think that you’re looking at the sheep."],
    "churchyard": ["It’s quiet, but it isn’t lonely. Everybody that’s here was somebody’s next-door neighbour.", "I bring my sandwiches. I read them the headlines. They never seem very surprised."],
}
OWN = ["That’s me, in there, all week. Walk a bit faster, or somebody’ll ask me something.", "I spend enough time looking at that from the other side."]
OFTEN = "Everybody thinks that it’d be here, because I’m always {doing}. It’s not here."
PARTNER = ["{b} is in there all day. I wave when I go past. {b} has never once looked up.", "That’s where {b} works. You’d think I’d get a discount."]
FOND = ["{b} works in there. If you’re ever in trouble, that’s who you want.", "I’ve got a lot of time for {b}. Don’t say that I said."]
COOL = ["We won’t stop. {b}’s in there, and I’ve got nothing to say to {b} that I haven’t already said.", "That’s {b}’s light on. I’d keep to this side of the road."]
KNOWN = ["{b}’ll be in there now. I don’t know {b} very well. I always think that I should.", "I said good morning to {b}, in there, and then we both said it again. It’s hard to know when to stop."]
KEPT = "My {who}’s over there, by the wall. We needn’t stop. Well. Just for a minute."
PASSING = {
    "green": ["They’ve cut the grass. You can tell where somebody had to go round a sandwich."], "pond": ["That one’s Gerald. No, that one. They keep moving."], "field": ["That’s a big field, for one gate."],
    "allotments": ["Look at that. You could live in that marrow."], "wood": ["Was that an owl? It might have been somebody being an owl."], "bridge": ["There’s supposed to be something enormous under here. I walk across the middle."],
    "church": ["The clock’s wrong. It’s always been wrong. We’ve all gone wrong to match it."], "pub": ["No, we’re not going in. If we go in, that’s the walk over."], "shop": ["Have you seen the price of string?"],
    "bakery": ["Don’t breathe in. That’s how they get you."], "school": ["Have you noticed how small the chairs have got?"], "hall": ["There’s a hundred and twelve chairs in there, and one of them bites."],
    "surgery": ["I feel perfectly well. I always do, outside."], "farm": ["Mind where you’re putting your feet. No, too late."], "churchyard": ["It’s the best kept garden in the village, and nobody’s allowed to say so."],
}
LATE = "It’s getting late. No, it wasn’t any of those, but it was nice to be asked. We could try again another day."


def _book(village):
    return dict(dict(now=None, walks=0, shown=[], been=[]), **(village.stroll or {}))


def _could(village, p):
    return bool(p and p.alive and p.home and not (p.you or p.guest or p.visiting or p.left)) and village.is_adult(p)


def ways(village):
    """Where you can get to from everywhere, which is whatever's nearest, and there's always a way back."""
    doors = {k: village.map.places[k]["door"] for k in LIKE if k in village.map.places}
    out = {k: [] for k in doors}
    for a, (ax, ay) in doors.items():
        near = sorted((b for b in doors if b != a), key=lambda b: (abs(doors[b][0] - ax) + abs(doors[b][1] - ay), b))[:NEAREST]
        for b in near:
            out[a] += [b] if b not in out[a] else []
            out[b] += [a] if a not in out[b] else []
    # Everything has to join up, or somebody's place might be somewhere that you can't get to.
    while True:
        far = steps(out, START)
        lost = [k for k in doors if k not in far]
        if not lost:
            return out
        a, b = min(((a, b) for a in far for b in lost), key=lambda two: (abs(doors[two[0]][0] - doors[two[1]][0]) + abs(doors[two[0]][1] - doors[two[1]][1]), two))
        out[a].append(b)
        out[b].append(a)


def steps(paths, start):
    """How many stops away everywhere is."""
    far, edge = {start: 0}, [start]
    while edge:
        nxt = []
        for a in edge:
            for b in paths[a]:
                if b not in far:
                    far[b] = far[a] + 1
                    nxt.append(b)
        edge = nxt
    return far


def favourite(village, p):
    """Where somebody would rather be. It doesn't depend on anything that changes, apart from their job."""
    far = steps(ways(village), START)
    work, often = JOBS[p.job][1] if p.job else "", words.HOBBIES[p.hobby][0] if p.hobby in words.HOBBIES else ""
    could = [k for k in WHY if k in far and 2 <= far[k] < STOPS and k not in (work, often)]
    could = could or [k for k in WHY if k in far and 1 <= far[k] < STOPS and k != work]
    return min(could, key=lambda k: random.Random(f"favourite {village.seed} {p.id} {k}").random())


def _folk(village):
    return [p for p in sorted(village.living(), key=lambda p: int(p.id[1:])) if _could(village, p)]


def free(village, book=None):
    """Whoever would come out now: they're up, and they aren't at work, and you haven't already been out with them today."""
    book, today = book or _book(village), village.minute // 1440
    done = {one["id"] for one in book["shown"]} | {who for who, day in book["been"] if day == today}
    ready = [p for p in _folk(village) if p.id not in done and p.activity != "asleep" and not (p.job and p.place == JOBS[p.job][1])]
    ready.sort(key=lambda p: random.Random(f"free {village.seed} {today} {p.id}").random())
    return ready[:OFFER]


def _now(village, book):
    """The walk that you're on, unless they've gone. Nobody stays out all night."""
    now = book["now"]
    return now if now and now["day"] == village.minute // 1440 and _could(village, village.people.get(now["who"])) else None


def start(village, who):
    book = _book(village)
    now = _now(village, book)
    if now and not now["over"]:
        raise ValueError("you’re already out with somebody")
    if type(who) is not str or who not in [p.id for p in free(village, book)]:
        raise ValueError("they can’t come out just now")
    person = village.people[who]
    want, dice = favourite(village, person), random.Random(f"walk {village.seed} {who} {book['walks']}")
    # Things to let slip, in an order that always leaves fewer places than there were, for as long as it can.
    sure, left, order = list(LIKE[want].items()), [k for k in WHY if k != want], []
    dice.shuffle(sure)
    while sure:
        pick = min(sure, key=lambda one: (-min(1, sum(LIKE[k].get(one[0], one[1]) != one[1] for k in left)), sure.index(one)))
        sure.remove(pick)
        order.append(list(pick))
        left = [k for k in left if LIKE[k].get(pick[0], pick[1]) == pick[1]]
    now = dict(who=who, day=village.minute // 1440, want=want, walk=book["walks"], order=order, been=[START], said=[_says(village, person, START, dice)], over=False, well=False)
    village.stroll = dict(book, now=now, walks=book["walks"] + 1, been=[one for one in book["been"] if one[1] == now["day"]] + [[who, now["day"]]])


def _says(village, person, place, dice):
    """Something about wherever you've got to. If there's anybody in there that they know, it'll be about them."""
    if person.job and JOBS[person.job][1] == place:
        return dice.choice(OWN)
    if person.hobby in words.HOBBIES and words.HOBBIES[person.hobby][0] == place:
        return OFTEN.format(doing=words.HOBBIES[person.hobby][1])
    if place == "churchyard":
        gone = next((village.people[i] for i in person.parents if i in village.people and not village.people[i].alive), None)
        if gone:
            return KEPT.format(who="mum" if gone.she else "dad")
    there = [p for p in _folk(village) if p.job and JOBS[p.job][1] == place and p is not person]
    if there:
        b = max(there, key=lambda p: (p.id == person.partner, abs(person.relations.get(p.id, 0)), p.id))
        like = person.relations.get(b.id, 0)
        return dice.choice(PARTNER if b.id == person.partner else FOND if like >= 25 else COOL if like <= -20 else KNOWN + PASSING[place]).format(b=b.first)
    return dice.choice(PASSING[place])


def go(village, stop, place):
    """On to the next place. The number of places so far has to be right, so that two clicks aren't two places."""
    book = _book(village)
    now = _now(village, book)
    if not now or now["over"]:
        raise ValueError("you aren’t out with anybody")
    if type(stop) is not int or stop != len(now["been"]):
        raise ValueError("you’ve already moved on from there")
    if type(place) is not str or place in now["been"] or place not in ways(village)[now["been"][-1]]:
        raise ValueError("you can’t get there from here")
    person, now = village.people[now["who"]], dict(now, been=[*now["been"], place])
    dice, me = random.Random(f"stop {village.seed} {now['walk']} {stop}"), resident.you(village) if village.you else None
    if place == now["want"]:
        why = dice.choice(WHY[place])
        now.update(over=True, well=True, said=[*now["said"], why])
        book["shown"] = [dict(id=person.id, name=person.name, place=place, why=why), *book["shown"]][:KEEPS]
        resident.noticed(village, person, 20, f"{{me}} went for a walk with {person.first}, and didn’t say much, and it was the right thing not to say")
        person.mood = min(100, person.mood + 8)
        if len(book["shown"]) == STAR:
            village.tell(f"{me.name if me else 'Somebody'} has been going for walks with people. Nobody will say what about.", "village", 3, [me] if me else [])
    else:
        now["said"] = [*now["said"], _says(village, person, place, dice)]
        if len(now["been"]) > STOPS or not _next(village, now):
            now["over"] = True
            village.stroll = dict(book, now=now)
            resident.noticed(village, person, 5, f"{{me}} went for a walk with {person.first}")
    village.stroll = dict(book, now=now)


def _next(village, now):
    return [k for k in ways(village)[now["been"][-1]] if k not in now["been"]]


def stop(village):
    """Say goodbye at the corner."""
    village.stroll = dict(_book(village), now=None)


def page(village):
    book = _book(village)
    now, shown = _now(village, book), None
    if now:
        p, n = village.people[now["who"]], len(now["been"])
        # They let one thing slip at every stop, until there isn't anything else.
        told = [HINTS[tuple(one)] for one in now["order"][:n]]
        shown = dict(who=dict(id=p.id, name=p.name, first=p.first), stop=n, most=STOPS, place=now["been"][-1], where=village.place_name(now["been"][-1]), been=[village.place_name(k) for k in now["been"]],
                     says=now["said"][-1], hint=told[n - 1] if n <= len(told) else "", told=told, over=now["over"], well=now["well"], late=LATE if now["over"] and not now["well"] else "",
                     ways=[] if now["over"] else sorted(([k, village.place_name(k)] for k in _next(village, now)), key=lambda way: way[1].lower().replace("the ", "")))
    got, star = tally(village)
    return dict(now=shown, folk=[dict(id=p.id, name=p.name, first=p.first, at="at " + village.place_name(p.place, p) if p.place else "") for p in free(village, book)], got=got, star=star, need=STAR, everybody=got >= len(_folk(village)),
                shown=[dict(one, where=village.place_name(one["place"]), here=one["id"] in village.people) for one in book["shown"]])


def tally(village):
    """How many people have shown you."""
    got = len(_book(village)["shown"])
    return got, got >= STAR
