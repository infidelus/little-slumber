"""
Consequences, which is played at the kitchen table with four bits of paper.

Everybody writes a line, folds it over so that nobody can see it, and passes the paper on. After
eight lines they're unfolded, and somebody reads them out. There are always four playing. Up to
four of them can be real, and passing the computer round, and people from the village make up the
rest. Nobody sees any of it until the end, which includes whoever asked for the page.

It uses dice of its own, so that nothing else depends on it.
"""
import random

from . import words

DAY = 1440
SEATS, LONGEST, PINNED = 4, 90, 8
# What's asked for, what comes before it when it's read out, and a hint about how to put it.
LINES = [
    ("Who is it about?", "", "Somebody, or something, and what they’re like. “A very damp vicar” would do."),
    ("Who did they meet?", "met", "Somebody else, or something else."),
    ("Where was it?", "", "“Behind the bus shelter”, or “at the bottom of a well”."),
    ("What was the first one wearing?", "The first one was wearing", "Whoever it was. You don’t know, and it doesn’t matter."),
    ("What did the first one say?", "The first one said", "Only what they said."),
    ("What did the other one say?", "And the other one said", "It’s an answer, but nobody knows what to."),
    ("What was the consequence?", "The consequence was", "What came of it. “That the hall had to be repainted”, or “a small fire”."),
    ("What did everybody say about it?", "And everybody said", "The whole village, all at once."),
]
SPOKEN = {4, 5, 7}
WHERE = {"at", "in", "on", "under", "behind", "beside", "by", "near", "between", "inside", "outside", "above", "below", "beneath", "over", "up", "down", "halfway", "half", "just", "next", "along", "round", "around", "across", "through", "opposite", "among",
         "amongst", "underneath", "within", "somewhere", "nowhere", "here", "there", "upstairs", "downstairs", "against", "aboard", "towards", "past", "off", "where", "wherever", "after", "during", "deep", "far", "right", "not", "back", "online", "abroad", "indoors", "outdoors"}
ORDINARY = [
    ["the very damp {a}", "{a}, who’d only come in for a stamp", "a slightly haunted {a}", "{a}, on stilts", "a goose with a clipboard", "the second-best plumber in England", "{a}’s left boot", "an angry scarecrow", "a retired pirate called {a}", "somebody’s uncle, in a hurry",
     "{a}, disguised as a bush", "a bishop who’d lost his bus fare", "the ghost of a traffic warden", "{a}, aged nine hundred", "a pig who used to work in insurance", "the smaller half of a pantomime horse", "{a}, covered in jam"],
    ["{b}, who was looking the other way", "a horse with opinions", "the Queen of Sheba", "a man selling lids", "{b}, in a wheelbarrow", "forty nuns", "an owl that owed them money", "{b}, or somebody very like {b}", "the back half of the pantomime horse", "a very old potato",
     "a policeman made of cake", "{b}, asleep", "a dentist", "their own reflection", "{b}’s mother", "a snowman, in June", "the Loch Ness Monster, on its day off"],
    ["behind the bus shelter", "at the bottom of a well", "in {a}’s airing cupboard", "halfway up the church tower", "in the queue for the wrong bus", "on top of a wardrobe", "under the stage, during the interval", "at a funeral for a hamster", "in a rowing boat, on a hill", "inside the marrow",
     "at the dentist’s", "in the only phone box that still works", "under {b}’s bed", "at the North Pole, near the shops", "in a lift that was only pretending", "in the part of the shop where they keep the string", "on the roof, for a bet"],
    ["three hats", "a curtain, and most of a lampshade", "somebody else’s trousers", "nothing but a sash that said “Runner-up”", "wellingtons, on the wrong feet and the wrong legs", "a wedding dress and a cycle helmet", "a cardigan with somebody still in it", "armour", "last year’s Christmas tree",
     "a tea cosy, and an expression of regret", "{b}’s best coat", "a barrel", "the pub sign", "eleven scarves", "a beard, which was new", "slippers in the shape of the Prime Minister", "a duck"],
    ["Is this seat taken?", "I’ve been told not to touch it.", "That isn’t my goose.", "I only came in for some string.", "Hold this. Don’t ask what it is.", "I’m afraid it’s about your chimney.", "Do you ever feel that you’ve been wallpapered?", "It was like that when I got here.", "Kindly get off my sandwich.",
     "I’ve never told anybody this, but I can’t whistle.", "Which way to the sea?", "You’re standing on my husband.", "Quick, behind the piano!", "I’d know that nose anywhere.", "Would you like to buy a gate?", "It’s bigger than it was this morning.", "There’s something in my hat, and it’s humming."],
    ["Only on Tuesdays.", "Not in front of the marrows.", "That’s what my doctor said.", "I should think so, at your age.", "You’ll have to speak up. I’ve got soup in this ear.", "I thought it was a cushion.", "Well, it isn’t mine.", "Four pounds fifty, and you can keep the lid.", "I had one, but the legs fell off.",
     "Never on a full stomach.", "How dare you. Go on.", "Ask {a}.", "Mine’s got a handle on it.", "I’ll fetch a bucket.", "I’m only here because of the rain.", "Say that again, but slower.", "You’d better come in, then."],
    ["that the bus went without them", "a small fire", "that nobody in the village can look at custard", "three weeks in bed, with a book about drains", "that {a} had to apologise to a swan", "a commemorative plate", "that they were both asked to leave", "twins, which surprised the horse", "that the church is now slightly to the left",
     "a strongly worded letter from the zoo", "that they went into business, selling gravel", "that there’s now a law against it", "first prize, and a rosette", "that the roof came off", "nothing at all, for eleven years, and then an explosion", "a very long silence", "that {b} got a new hat out of it"],
    ["We saw that coming.", "It’s the quiet ones.", "That’s the last time we have a raffle.", "It never happened in the old vicar’s time.", "Well, you would, wouldn’t you?", "Has anybody told {a}?", "It’ll be the drains.", "There’s a lesson in that, and it’s about lids.", "Same time next week?",
     "I blame the cheese.", "They made a lovely couple.", "That’s going in the Gazette.", "I still don’t see why it needed a ladder.", "Who’s going to clear that up?", "It’s what they’d have wanted.", "At least it was dry.", "I’ve seen it done better."],
]
# People can't help putting themselves into it. Each is the number of the line, and what they'd write.
THEIRS = {
    "grumpy": [(6, "that it cost a fortune, and nobody was sorry"), (7, "Nobody asked me.")], "tidy": [(3, "something that wanted ironing"), (6, "a dreadful mess, which took me all afternoon")], "nosy": [(2, "in the lane, where I could see them from my window"), (7, "We don’t like to pry. What was in the bag?")],
    "kind": [(1, "a lovely old donkey"), (6, "a nice cup of tea, for everybody")], "daring": [(2, "on the wing of an aeroplane"), (6, "that they did it again, only higher")], "shy": [(5, "Sorry."), (4, "Um.")],
    "proud": [(0, "somebody quite like me, but not so good at whist"), (7, "Somebody ought to put up a statue.")], "dreamy": [(2, "in a cloud, or it might have been a sheep"), (3, "the moon, mostly")], "honest": [(6, "I don’t know. I couldn’t think of anything"), (4, "I don’t like your hat.")],
    "chatty": [(4, "Well, I said to her, I said, you can’t, and she said she could, and I said"), (7, "We’ve told everybody.")], "early": [(2, "at ten to five in the morning, which is the best part of the day"), (5, "You’ve missed the best of the day.")], "nightowl": [(2, "in the pub, long after it should have shut"), (5, "Come back when it’s dark.")],
}
LAUGHED = ["{who} had to go and stand in the garden after “{bit}”.", "{who} has asked for “{bit}” to be read out again, and then again.", "{who} doesn’t see what’s funny about “{bit}”. {who} wrote it.", "At “{bit}”, {who} laughed so much that the cat left.",
           "{who} says that “{bit}” is exactly what happened to a cousin of theirs.", "{who} went very quiet at “{bit}”, and has gone home to check something."]


def _book(village):
    return dict(dict(go=0, now=None, pinned=[], done=0, told=-1), **(village.folded or {}))


def _now(village):
    book = _book(village)
    if not book["now"]:
        raise ValueError("nobody’s got any paper yet")
    return book, book["now"]


def _around(village):
    return [p for p in village.living() if not p.you and not p.guest and not p.visiting and p.age(village.today()) >= 8]


def _fits(line, text):
    """However it was put, make it follow on from what comes before it. Somebody's in the middle of laughing, and won't want to correct it."""
    text = " ".join(text.split())
    if line in SPOKEN:
        text = text.strip("“”\"").strip()
        return text if not text or text[-1] in ".!?…" else text + "."
    text = text.rstrip(".").rstrip()
    if line == 1 and text.lower().startswith("met "):
        text = text[4:]
    if line == 2 and text and text.split()[0].strip(",").lower() not in WHERE:
        text = "at " + (text[0].lower() + text[1:] if text.split()[0] in ("A", "An", "The", "My", "Your", "Our", "Their", "His", "Her", "Some") else text)
    if line == 6 and text.lower().startswith("was "):
        text = text[4:]
    first = text.split(" ")[0] if text else ""
    if first in ("A", "An", "The", "My", "Your", "Our", "Their", "His", "Her", "At", "In", "On", "Under", "Behind", "By", "That", "It", "Nothing", "Some", "Somebody", "Someone", "Two", "Three", "They"):
        text = first.lower() + text[len(first):]
    return text


def _from_the_village(village, dice, person, line, used):
    """What one of them puts. It's nearly always something that nobody else has said this evening."""
    own = [text for trait in person.traits for n, text in THEIRS.get(trait, []) if n == line and text not in used]
    raw = dice.choice(own) if own and dice.random() < .45 else dice.choice([t for t in ORDINARY[line] if t not in used] or ORDINARY[line])
    used.append(raw)
    a, b = dice.sample([p.first for p in _around(village) if p is not person] + ["Kenneth", "Mavis"], 2)
    return raw.format(a=a, b=b)


def start(village, players):
    if type(players) is not int or not 1 <= players <= SEATS:
        raise ValueError(f"there are only {words.NUMBERS[SEATS]} chairs")
    book, people = _book(village), _around(village)
    if len(people) < SEATS - players:
        raise ValueError("there aren’t enough people left to play")
    dice = random.Random(f"consequences {village.seed} {book['go']}")
    seats = [None] * players + [p.id for p in dice.sample(people, SEATS - players)]
    village.folded = dict(book, go=book["go"] + 1, now=dict(seats=seats, players=players, line=0, turn=0, papers=[[] for _ in range(SEATS)], used=[], laughed=[], pinned=[]))
    return ""


def write(village, text):
    book, now = _now(village)
    if now["line"] >= len(LINES):
        raise ValueError("they’re finished. Unfold them")
    if type(text) is not str or len(text) > 400 or any(ord(c) < 32 or ord(c) == 127 for c in text):
        raise ValueError("nobody could read that")
    line, turn = now["line"], now["turn"]
    text = _fits(line, text)
    if not any(c.isalnum() for c in text):
        raise ValueError("you have to put something")
    if len(text) > LONGEST:
        raise ValueError(f"it won’t fit. There’s only room for {LONGEST} letters")
    papers, used, seats = [list(p) for p in now["papers"]], list(now["used"]), now["seats"]
    papers[(turn + line) % SEATS].append([turn, text])
    turn += 1
    if turn == now["players"]:
        dice = random.Random(f"consequences {village.seed} {book['go']} {line}")
        for seat in range(now["players"], SEATS):
            person = village.people.get(seats[seat])
            papers[(seat + line) % SEATS].append([seat, _from_the_village(village, dice, person, line, used)])
        line, turn = line + 1, 0
    now = dict(now, papers=papers, used=used, line=line, turn=turn)
    book = dict(book, now=now)
    if line == len(LINES):
        book = _finished(village, book)
    village.folded = book
    return ""


def _finished(village, book):
    now, dice, today = book["now"], random.Random(f"laughing {village.seed} {book['go']}"), village.minute // DAY
    there = [seat for seat in range(now["players"], SEATS) if village.people[now["seats"][seat]].alive]
    how, laughed = dice.sample(LAUGHED, len(LAUGHED)), []
    for paper in now["papers"]:
        if not there:
            laughed.append("")
            continue
        words_ = how.pop()
        mine = "wrote it" in words_
        choices = [(seat, text) for seat, text in paper if (seat in there if mine else True) and len(text) <= 60]
        if not choices:
            laughed.append("")
            continue
        wrote, bit = dice.choice([c for c in choices if c[0] < now["players"]] or choices) if not mine else dice.choice(choices)
        who = wrote if mine else dice.choice([s for s in there if s != wrote] or there)
        laughed.append(words_.format(who=village.people[now["seats"][who]].first, bit=bit.rstrip(".")))
    if book["told"] != today:
        for seat in there:
            village.people[now["seats"][seat]].mood += 5
    if not book["done"] and there:
        people = [village.people[now["seats"][s]] for s in there]
        village.tell(f"There’s been a game of Consequences, and {people[0].name} still can’t look at {'a potato' if len(people) < 2 else people[1].first}.", "village", 3, people)
    return dict(book, now=dict(now, laughed=laughed), done=book["done"] + 1, told=today)


def _names(village, now):
    """Who sat where. The real ones only have numbers, because it's nobody else's business."""
    return [(dict(id=person.id, name=person.name, first=person.first) if (person := village.people.get(seat)) else dict(id=None, name="", first="Somebody")) if seat else dict(id=None, name="", first="") for seat in now["seats"]]


def pin(village, which):
    """Put one up in the hall, to keep."""
    book, now = _now(village)
    if now["line"] < len(LINES):
        raise ValueError("it isn’t finished yet")
    if type(which) is not int or not 0 <= which < SEATS:
        raise ValueError("there are only four of them")
    if which in now["pinned"]:
        raise ValueError("that one’s up already")
    if len(book["pinned"]) >= PINNED:
        raise ValueError("there’s no more room on the wall. Take one down first")
    people = _names(village, now)
    kept = [[people[seat]["first"], text] for seat, text in now["papers"][which]]
    village.folded = dict(book, now=dict(now, pinned=now["pinned"] + [which]), pinned=[dict(lines=kept, n=book["go"] * SEATS + which, day=village.minute // DAY)] + book["pinned"])
    return "It’s up on the wall in the hall. People will wonder."


def unpin(village, number):
    book = _book(village)
    if type(number) is not int or number not in [p["n"] for p in book["pinned"]]:
        raise ValueError("that one isn’t up")
    now = book["now"]
    if now and number // SEATS == book["go"]:
        now = dict(now, pinned=[w for w in now["pinned"] if w != number % SEATS])
    village.folded = dict(book, now=now, pinned=[p for p in book["pinned"] if p["n"] != number])
    return "It’s come down."


def tally(village):
    done = _book(village)["done"]
    return done, done > 0


def page(village):
    book = _book(village)
    now = book["now"]
    out = dict(seats=SEATS, longest=LONGEST, room=PINNED - len(book["pinned"]), done=book["done"], before=[before for _, before, _ in LINES], spoken=sorted(SPOKEN), lines=len(LINES), now=None,
               pinned=[dict(n=p["n"], lines=p["lines"], on=f"{(day := village.date_of(p['day'] * DAY)).day} {day:%B %Y}") for p in book["pinned"]])
    if not now:
        return out
    finished = now["line"] >= len(LINES)
    out["now"] = dict(go=book["go"], players=now["players"], line=now["line"], turn=now["turn"], people=_names(village, now), finished=finished, papers=now["papers"] if finished else [], laughed=now["laughed"], pinned=now["pinned"], ideas=[], ask="", hint="")
    if not finished:
        dice, line = random.Random(f"ideas {village.seed} {book['go']} {now['line']} {now['turn']}"), now["line"]
        names = [p.first for p in _around(village)] + ["Kenneth", "Mavis"]
        ideas = [t for t in ORDINARY[line] if t not in now["used"]]
        out["now"].update(ask=LINES[line][0], hint=LINES[line][2], ideas=[t.format(**dict(zip("ab", dice.sample(names, 2)))) for t in dice.sample(ideas, min(5, len(ideas)))])
    return out
