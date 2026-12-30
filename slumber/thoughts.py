"""What people are thinking.

You can hear what they say if you stand near enough, and this is the rest of it. Every thought comes from something that's
true: what they do at weekends, who they're hoping not to meet, the dog, the hat. It uses dice of its own.

There's also a puzzle. Six people are sitting on the churchyard wall, not talking, and here are six thoughts. None of them
says whose it is, but only one of the six could be thinking it, and everything that you need is on their cards.
"""
import random
from datetime import timedelta

from . import resident, seaside, traffic, yearahead
from .words import TRAITS

DAY = 1440
WALL = 6                             # how many of them there are on the wall
SLOT = 150                           # minutes, and then they think of something else
STAR = 3                             # times that you've got them all straight away
QUIET = 6                            # days before it's in the news again
OLD, NEARLY = 70, 60                 # only somebody who's really old thinks about it, but anybody who's getting on might have

HOBBIES = {
    "vegetables": ("allotments", "vegetables", ["If it gets any bigger, I’ll have to take the gate off.", "I told it all about my day, and it’s put on half an inch.", "Something has been at the leaves. I’ll sit up with a torch."]),
    "fishing": ("fishing", "a very big fish", ["It was this big. No, my arms are too short.", "They can hear you if you think too loudly.", "Four hours, and I got a sandal. It’s nearly a pair now."]),
    "birdwatching": ("chorus", "a small brown bird", ["Small, brown, and gone. That’s all of them, that is.", "If I keep still it’ll think that I’m a post.", "It’s got a pink front. Or it’s got a cold."]),
    "bell-ringing": ("bells", "a very long rope", ["Mind the ceiling, and let go in time.", "One, two, three, four, five, six. Then it gets difficult.", "My arms are longer than they were in the spring."]),
    "darts": ("darts", "double top", ["Three in a bed, and the door’s got another hole in it.", "Sixty, and forty, and then the big red one in the middle.", "It’s all in the elbow. I might have it insured."]),
    "painting": ("drawing", "a tube of blue", ["You can’t get that green. It only comes in a cow.", "Is it finished, or have I run out of blue?", "If I put a tree there, nobody will see the hand."]),
    "knitting": ("knitting", "a sleeve that won’t end", ["One more row, and then I’ll go to bed. I said that at nine.", "It was going to be a sock. It’s going to be a scarf.", "I’ve lost count. It’s the talking that does it."]),
    "baking": ("lardycake", "something in the oven", ["Did I turn it down to one-sixty?", "It’ll sink in the middle. They always sink when I’m being watched.", "If I put enough icing on it, they’ll never know."]),
    "model trains": ("railway", "the 4.15", ["The 4.15 will have gone under the bed by now.", "I only need another six feet, and the bath isn’t used much.", "Everybody’s an inch high, and nobody’s late."]),
    "metal detecting": ("detector", "a Roman, possibly", ["It’ll be Roman this time. It won’t be a ring-pull.", "Beep. That’s all I ask. One good beep.", "They’d let me have the bowling green if I put it back afterwards."]),
    "poetry": ("limericks", "a word that rhymes with orange", ["There must be something that rhymes with marrow. Besides barrow.", "“O cloud.” It’s a start.", "It doesn’t have to rhyme. But then people ask you why."]),
    "cribbage": ("crib", "a hand with four fives in it", ["Fifteen two, fifteen four, and a pair is six.", "One for his nob. I’ve never dared to ask.", "I shouldn’t have thrown the five. You never throw a five."]),
}
WORK = {
    "vicar": ("pulpit", ["I’ve got nothing for Sunday yet but a joke about a camel.", "Eleven of them came, and one was the dog."]),
    "landlord": ("bowls", ["If they don’t go home at eleven, I’ll start putting the chairs up.", "That barrel’s good for one more night, if nobody looks at it."]),
    "barstaff": ("bowls", ["Two halves, a lemonade, and whatever that was with the umbrella.", "I’ve wiped that table so often that it’s a different shape."]),
    "shopkeeper": ("counter", ["We’ve got forty tins of it. I’ll put them next to the till.", "They only came in for a stamp, and they were there for an hour."]),
    "shop2": ("counter", ["I’ve priced everything. I’ve priced the cat.", "The bacon slicer’s looking at me again."]),
    "baker": ("lardycake", ["They’re all asleep at four in the morning. I’ve seen the curtains.", "Two hundred buns, and somebody will want the one at the back."]),
    "baker2": ("lardycake", ["There’s flour in my ears. There’s flour in my tea.", "If I drop one, then I have to eat it. That’s the rule."]),
    "farmer": ("sheep", ["That’s thirty-one. There were thirty-two. One of them’s laughing.", "That gate was shut when I left it."]),
    "farmhand": ("sheep", ["It’s not all mud. Some of it’s worse.", "I’ve moved that heap to where it was last year."]),
    "teacher": ("marking", ["Thirty of them, and one glue stick.", "If I look at the door for long enough, the bell will go."]),
    "teacher2": ("marking", ["Who’s got the hamster? Somebody’s got the hamster.", "It was a very nice picture. I wish that I’d asked what it was."]),
    "doctor": ("problems", ["They all say that it’s for a friend.", "I should have been a vet. They don’t tell you about their holidays."]),
    "nurse": ("problems", ["You’ll feel a little scratch. I say that about everything now.", "Somebody’s walked off with my good thermometer."]),
    "postie": ("letters", ["That’s a birthday card, that’s a bill, and that’s been licked.", "Up the path, down the path, and mind the dog."]),
    "constable": ("case", ["Nothing to report. I’ll report that.", "I nearly had to blow the whistle on Tuesday."]),
    "gardener": ("garden", ["They want it neat, and they want it wild. By Friday.", "It’s a weed if it’s in the wrong place. So am I."]),
    "caretaker": ("leaks", ["Forty chairs out, forty chairs in. Thirty-nine chairs in.", "I know which key it is. It’s the last one that I’ll try."]),
    "novelist": ("library", ["Chapter One. “It was a”. It was a what?", "Everybody in it is made up, apart from all of them."]),
    "computers": ("adventure", ["Have they tried turning it off? They’ve tried throwing it.", "I can’t tell them what I do. I’ve tried, and they fell asleep."]),
    "potter": ("pottery", ["It was a vase. Then it was a bowl. It’s an ashtray now.", "If it’s wonky on purpose, I can charge more."]),
}
CHARACTER = {
    "chatty": ("limericks", "somebody to talk to", ["It’s been four minutes, and nobody’s said a word. I think I’m going to burst."]),
    "nosy": ("spy", "what’s behind next door’s curtains", ["That’s the second parcel this week. It was too flat for shoes."]),
    "kind": ("favours", "who might need a ladder", ["Is everybody warm enough? I’ve got another cardigan."]),
    "grumpy": ("forecast", "somebody whistling", ["Whoever’s enjoying themselves over there can stop it."]),
    "shy": ("hideseek", "a nice quiet cupboard", ["Please don’t let anybody ask me anything."]),
    "proud": ("league", "a statue, with a plaque", ["I expect that they’re all wondering what I’m thinking."]),
    "dreamy": ("dreams", "a cloud with a door in it", ["What if we’re all the right way up, and it’s the clouds that aren’t?"]),
    "tidy": ("sweeping", "a drawer with everything in it the same way round", ["This wall’s not straight. Nobody move. It’s better if nobody moves."]),
    "daring": ("aeroplane", "a much higher wall", ["I could jump off this. I could do it backwards."]),
    "honest": ("diaries", "something that somebody ought to be told", ["Somebody ought to tell them about that hat. It’ll have to be me again."]),
    "early": ("chorus", "half past four in the morning", ["It’s nearly six o’clock. I’ll have to be in bed soon, if I’m going to beat the birds up."]),
    "nightowl": ("stars", "the Moon", ["It’s much too bright out here. When do they turn it off?"]),
}
HATS = {"a flat cap": ("nap", "the hat", ["You could keep a sandwich in here, and nobody would know. I do."]), "a bobble hat": ("knitting", "a loose bobble", ["The bobble’s coming loose. I can feel it thinking about it."]),
        "a straw hat": ("sheep", "the hat, and a goat", ["If the wind gets up then this is going in the pond. If the goat gets here first, it won’t matter."]), "no hat at all": ("forecast", "a cold head", ["Was that rain? It was on the top of my head, whatever it was."])}
SMALL = ("conkers", "being a dinosaur", ["If I had a dinosaur, I’d go to school on it, and I’d still be late.", "My feet don’t touch the ground. When do they touch the ground?", "It’s nearly spelling. I’ll say that my tooth hurts."])
AGED = ("wireless", "how much a bun used to be", ["That was all fields when I was a girl. It’s all fields now. But they were better.", "I know why I sat down. It’s getting up again that’ll want a plan."])
DOG = ("training", ["{dog}’s in the kitchen by now, and so was the ham.", "If I go home smelling of somebody else’s, there’ll be trouble.", "Has {dog} had a walk? {dog} will say no. {dog} always says no."])
AVOID = ["If that {coat} coat comes round the corner, I’m going to be very interested in this hedge.", "I’ve seen a {coat} coat, and I’ve seen enough.", "Is that a {coat} coat coming? I’ll say that I’ve left something on the stove."]
FOND = ["It’s a much nicer day when that {coat} coat’s in it.", "I hope that somebody in a {coat} coat comes by. I’ve saved half a bun.", "I’d lend that {coat} coat my good trowel. I wouldn’t say that about everybody."]
FEUD = ["I’m not saying sorry. I’ve got it ready, but I’m not saying it.", "I’ve thought of what I ought to have said. It’s taken me nine days."]
COURTING = ["If I brush my hair again, people will say something.", "I’ve said “lovely weather” three times. I’ll have to think of something else before Saturday."]
ENGAGED = ["Three layers or four? And who’s going to sit next to my uncle?", "I’d better learn to dance. I’ve got until the day itself."]
BIRTHDAY = ["Nobody’s said anything about it. Perhaps it’s a surprise. Perhaps they’ve forgotten.", "I don’t want any fuss made. I’d like it to be noticed that I said so."]
# Things that are near enough to each other to be unfair, if they were both on the wall.
ALIKE = [{"hobby baking", "work baker", "work baker2"}, {"hobby vegetables", "work gardener", "work farmer", "work farmhand"}, {"hobby poetry", "work novelist"}, {"work teacher", "work teacher2", "small"},
         {"work shopkeeper", "work shop2"}, {"work landlord", "work barstaff"}, {"work doctor", "work nurse"}, {"hobby bell-ringing", "work vicar"}, {"hobby knitting", "hat a bobble hat"}, {"hobby birdwatching", "trait early"},
         {"courting", "engaged"}, {"trait shy", "trait grumpy"}, {"dog", "work postie"}]
# What can be done about it afterwards: what the button says, and what happens.
DEEDS = {
    "hobby": ("Ask about it", "{a} told you all about {thing}. It took forty minutes, and there was a diagram."),
    "work": ("Say that it’s a job well done", "Nobody had ever said that to {a} before. You had to say it twice."),
    "trait": ("Say that you know the feeling", "{a} was very surprised that anybody else had noticed."),
    "hat": ("Say something about the hat", "You told {a} that it suits {them}. {a} has gone to look in a window."),
    "small": ("Lift them down", "{a} would like to go up again, so that you can do it again."), "aged": ("Offer an arm", "{a} didn’t need it, but took it, and told you about 1961."),
    "dog": ("Ask after the dog", "{a} did the voice. You weren’t expecting the voice."),
    "avoid": ("Put in a good word", "You told {a} about something kind that {b} did once. {a} said “Hm”, but it was a better sort of “Hm”."),
    "fond": ("Pass it on", "You told {b} that somebody thinks a good deal of {bthem}. You didn’t say who, and then you did."),
    "feud": ("Say that somebody has to go first", "{a} thought about it for some time, and {b} got a nod this afternoon. It was a small one."),
    "courting": ("Say nothing, and smile", "{a} has gone the colour of a tomato, and has asked you if it shows."),
    "engaged": ("Offer to sit next to the uncle", "{a} very nearly cried. You haven’t met the uncle."),
    "birthday": ("Drop a hint or two", "You’ve mentioned it to three people. One of them had already bought the candles."),
}
FIRST = "All six of them, straight off. They’ve got up and gone home, in different directions."
SOLVED = ["That’s everybody. They’ve all started talking at once.", "All six. Somebody’s asked you not to do it again.", "That’s the lot. The wall’s empty, and there’s a glove on it."]
SOME = {0: "Nobody looked up at all.", 1: "One of them looked up.", 2: "Two of them looked up.", 3: "Three of them looked up, and pretended that they hadn’t.", 4: "Four of them are looking at you now."}
NEWS = ["{me} knew what six people were thinking, only by looking at them. Nobody will sit on that wall now.", "{me} told six people what was going on in their heads. Four of them have started wearing hats."]


def _able(village):
    today = village.today()
    return sorted((p for p in village.living() if not (p.guest or p.visiting or p.you or p.left) and p.age(today) >= 5), key=lambda p: p.id)


def _others(village, person):
    """The ones who they like most, and least, who don't live with them. It's the same as on their own page."""
    others = sorted(((person.relations.get(q.id, 0), q) for q in village.living() if q.home != person.home), key=lambda pair: -pair[0])
    return [q for much, q in others[:3] if much > 10], [q for much, q in others[::-1][:3] if much < -10]


def _birthday(village, person, near=7):
    """How long it is until they've got one, if it's soon."""
    for n in range(near + 1):
        day = village.today() + timedelta(days=n)
        if person.born[5:] == f"{day:%m-%d}":
            return n
    return None


def true_of(village, person):
    """Everything that they might be thinking: dict(key, kind, lines, pic, thing, who). The key says what makes it true."""
    age, found = person.age(village.today()), []

    def add(kind, key, pic, thing, lines, who=""):
        found.append(dict(kind=kind, key=key, pic=pic, thing=thing, lines=lines, who=who))

    if age >= 10:
        card, thing, lines = HOBBIES[person.hobby]
        add("hobby", f"hobby {person.hobby}", dict(card=card), thing, lines)
    if person.job in WORK:
        add("work", f"work {person.job}", dict(card=WORK[person.job][0]), "work", WORK[person.job][1])
    for trait in person.traits:
        if trait in CHARACTER:
            card, thing, lines = CHARACTER[trait]
            add("trait", f"trait {trait}", dict(card=card), thing, lines)
    if person.hat in HATS:
        card, thing, lines = HATS[person.hat]
        add("hat", f"hat {person.hat}", dict(card=card), thing, lines)
    if age < 12:
        add("small", "small", dict(card=SMALL[0]), SMALL[1], SMALL[2])
    if age >= OLD:
        add("aged", "aged", dict(card=AGED[0]), AGED[1], [line.replace("a girl", "a girl" if person.she else "a boy") for line in AGED[2]])
    if person.dog:
        add("dog", "dog", dict(card=DOG[0]), person.dog, [line.format(dog=person.dog) for line in DOG[1]])
    fond, avoid = _others(village, person)
    for other in avoid:
        add("avoid", f"avoid {other.coat}", dict(face=other.id), other.first, [line.format(coat=other.coat) for line in AVOID], other.id)
    for other in fond:
        add("fond", f"fond {other.coat}", dict(face=other.id), other.first, [line.format(coat=other.coat) for line in FOND], other.id)
    for key, bond in village.bonds.items():
        pair = key.split("|")
        if person.id in pair and bond["kind"] in ("feud", "courting", "engaged"):
            other = village.people[pair[pair[0] == person.id]]
            if other.alive and not other.left:
                add(bond["kind"], bond["kind"], dict(face=other.id), other.first, {"feud": FEUD, "courting": COURTING, "engaged": ENGAGED}[bond["kind"]], other.id)
    if _birthday(village, person) is not None:
        add("birthday", "birthday", dict(card="breakfast"), "candles", BIRTHDAY)
    return found


def _keys(village, person):
    """Everything that's true of them, and everything that's near enough to it to be muddling."""
    keys = {one["key"] for one in true_of(village, person)} | {f"hobby {person.hobby}"}
    if person.age(village.today()) >= NEARLY:
        keys.add("aged")
    if person.age(village.today()) < 18:
        keys.add("small")
    return keys.union(*(group for group in ALIKE if group & keys))


# ---- what they're thinking now, for their own page and for the map -------------------------------------------------

def thinking(village, person):
    """dict(text, pic, dreaming), or None if nobody could say."""
    if not person.alive or person.left or person.age(village.today()) < 3:
        return None
    dice = random.Random(f"thinking {village.seed} {person.id} {village.minute // SLOT}")
    might = true_of(village, person)
    if person.activity == "asleep":
        one = dice.choice(might)
        return dict(text=f"Dreaming about {one['thing']}." if one["kind"] != "work" else "Dreaming about work, which hardly seems fair.", pic=one["pic"], dreaming=True)
    hour, kinds = village.minute % DAY // 60, sorted({one["kind"] for one in might})
    soon = [one for one in yearahead.coming(village) if 0 < one["away"] <= 7]
    if hour in (11, 12, 16, 17) and dice.random() < .3:
        return dict(text=dice.choice(["Is it too early for dinner? It’s never too early for dinner.", "I wonder what’s in the oven. I hope that something’s in the oven.", "There was a pie. There may still be a pie."]), pic=dict(card="roast"), dreaming=False)
    if soon and dice.random() < .2:
        one = dice.choice(soon)
        days = one["away"]
        return dict(text=f"{'Only a day' if days == 1 else 'A week' if days == 7 else f'Only {days} days'} to go, and I’ve got nothing ready.", pic=dict(card=one["key"]), dreaming=False)
    if village.weather in ("rain", "storm", "drizzle") and dice.random() < .25:
        return dict(text=dice.choice(["My socks are wet. Both of them.", "The washing’s out. The washing’s still out."]), pic=dict(card="washing"), dreaming=False)
    kind = dice.choice(kinds)
    one = dice.choice([one for one in might if one["kind"] == kind])
    return dict(text=dice.choice(one["lines"]), pic=one["pic"], dreaming=False)


# ---- the six of them on the wall -----------------------------------------------------------------------------------

def _book(village):
    return dict(dict(game=None, played=0, first=0, told=None), **(village.thoughts or {}))


def _choose(village):
    """Six people, and a thought for each that couldn't be any of the others'. The same all day, so long as nothing changes."""
    dice, able = random.Random(f"wall {village.seed} {village.minute // DAY} {_book(village)['played']}"), _able(village)
    if len(able) < WALL:
        return None
    for _ in range(200):
        six = dice.sample(able, WALL)
        keys, used, got = {p.id: _keys(village, p) for p in six}, [], []
        for p in six:
            only = [one for one in true_of(village, p) if not any(one["key"] in keys[q.id] for q in six if q is not p)
                    and used.count(one["kind"]) < (2 if one["kind"] in ("hobby", "work") else 1)]
            if not only:
                break
            kind = dice.choice(sorted({one["kind"] for one in only}))
            one = dice.choice([one for one in only if one["kind"] == kind])
            used.append(kind)
            got.append((p, one, dice.choice(one["lines"])))
        if len(got) == WALL:
            return got
    return None


def _card(village, person):
    """What's written about them, as it was when they sat down."""
    fond, avoid = _others(village, person)
    bonds = []
    for key, bond in village.bonds.items():
        pair = key.split("|")
        if person.id in pair and bond["kind"] in ("feud", "courting", "engaged"):
            other = village.people[pair[pair[0] == person.id]]
            if other.alive and not other.left:
                bonds.append([bond["kind"], other.id])
    return dict(id=person.id, title=person.title(village.today()), age=person.age(village.today()), hobby=person.hobby, dog=person.dog, hat=person.hat, coat=person.coat, traits=list(person.traits),
                born=f"{int(person.born[8:])} {('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')[int(person.born[5:7]) - 1]}",
                fond=[q.id for q in fond], avoid=[q.id for q in avoid], bonds=bonds)


def start(village):
    book = _book(village)
    if book["game"] and not book["game"]["over"]:
        raise ValueError("they’re still sitting there")
    got = _choose(village)
    if not got:
        raise ValueError("there’s nobody on the wall today")
    dice = random.Random(f"bubbles {village.seed} {village.minute}")
    shuffled = dice.sample(got, len(got))
    book["game"] = dict(t=village.minute, people=[_card(village, p) for p, _, _ in got], thoughts=[dict(of=p.id, text=text, kind=one["kind"], pic=one["pic"], thing=one["thing"], who=one["who"]) for p, one, text in shuffled],
                        right=[], goes=0, over=False, said="", did=None)
    book["played"] += 1
    village.thoughts = book
    return ""


def guess(village, whose):
    """Somebody for each of the thoughts, in order. The ones that are right stay as they are."""
    book = _book(village)
    game = book["game"]
    if not game or game["over"]:
        raise ValueError("there’s nobody on the wall")
    if type(whose) is not list or len(whose) != WALL or any(type(one) is not str for one in whose) or sorted(whose) != sorted(card["id"] for card in game["people"]):
        raise ValueError("give each of them one thought")
    game["goes"] += 1
    game["right"] = [n for n, one in enumerate(whose) if one == game["thoughts"][n]["of"]]
    game["over"] = len(game["right"]) == WALL
    dice = random.Random(f"solved {village.seed} {game['t']}")
    if game["over"]:
        game["said"] = FIRST if game["goes"] == 1 else dice.choice(SOLVED)
        book["first"] += game["goes"] == 1
        me = resident.you(village)
        if game["goes"] == 1 and me and (book["told"] is None or village.minute - book["told"] >= QUIET * DAY):
            village.tell(dice.choice(NEWS).format(me=me.first), "village", 3, [me])
            book["told"] = village.minute
    else:
        game["said"] = SOME[len(game["right"])]
    village.thoughts = book
    return game["said"]


def act(village, number):
    """There's a penny left. You can do something about one of them."""
    book = _book(village)
    game = book["game"]
    if not game or not game["over"]:
        raise ValueError("you don’t know what they’re thinking yet")
    if game["did"]:
        raise ValueError("that was your last penny")
    if type(number) is not int or not 0 <= number < WALL:
        raise ValueError("choose one of them")
    thought = game["thoughts"][number]
    a, b = village.people[thought["of"]], village.people.get(thought["who"])
    if not a.alive or a.left or b and (not b.alive or b.left):
        raise ValueError("it’s too late for that one")
    said = DEEDS[thought["kind"]][1].format(a=a.first, them=a.them, thing=thought["thing"], b=b.first if b else "", bthem=b.them if b else "")
    a.mood += 7
    if b and thought["kind"] in ("avoid", "feud"):
        village.adjust(a, b, 18)
    if b and thought["kind"] in ("fond", "feud", "courting", "engaged"):
        village.adjust(b, a, 18)
    resident.noticed(village, a, 8, "{me} knew exactly what was the matter")
    game["did"] = dict(n=number, text=said)
    village.thoughts = book
    return said


def tally(village):
    book = _book(village)
    return book["first"], book["first"] >= STAR


def _named(village, who):
    return dict(id=who, name=village.people[who].name)


def page(village):
    book = _book(village)
    game, out = book["game"], dict(first=book["first"], star=book["first"] >= STAR, need=STAR, played=book["played"])
    if game and (not game["over"] or game["t"] // DAY == village.minute // DAY):
        cards = [dict(card, name=village.people[card["id"]].name, first=village.people[card["id"]].first, traits=[[t, TRAITS[t]] for t in card["traits"]], fond=[_named(village, q) for q in card["fond"]],
                      avoid=[_named(village, q) for q in card["avoid"]], bonds=[[kind, _named(village, q)] for kind, q in card["bonds"]]) for card in game["people"]]
        thoughts = [dict(text=one["text"], of=one["of"] if n in game["right"] else None, pic=one["pic"] if n in game["right"] else None, deed=DEEDS[one["kind"]][0] if game["over"] and not game["did"] else None)
                    for n, one in enumerate(game["thoughts"])]
        return dict(out, now=dict(t=game["t"], people=cards, thoughts=thoughts, goes=game["goes"], over=game["over"], said=game["said"], did=game["did"]), wall=[])
    got = _choose(village)
    return dict(out, now=None, wall=[_named(village, p.id) for p, _, _ in got] if got else [])


def of(village, who):
    """What one of them is thinking, for the map. Nothing, if they're too far away to tell."""
    person = village.people.get(who)
    if not person or who in seaside.away(village) or person.activity == traffic.IN_TOWN:
        return None
    return thinking(village, person)
