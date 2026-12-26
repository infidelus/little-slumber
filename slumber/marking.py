"""The news books. Every Monday, three of the children write about what they did at the weekend, and draw it.

What they say about home is true. It comes from the village's own news, and from who is speaking to whom,
because children notice, and nobody has thought to ask them not to write it down. What isn't right is the
spelling. The books are written once a week and kept, so they stay the same however long you take.

It uses dice of its own, so that nothing else in the village depends on it.
"""

import random
import re

from . import words

DAY = 1440
BOOKS = 3                      # a week
YOUNGEST, OLDEST = 5, 11
REGISTER = 8 * 60 + 40         # on a Monday morning, by when they have been written

# How it ought to be, and how it comes out.
SPELT = {
    "weekend": "wekend", "saturday": "saterday", "sunday": "sunnday", "because": "becos", "beautiful": "butiful", "friend": "frend", "friends": "frends", "said": "sed", "says": "sez", "people": "peeple", "school": "skool",
    "sausage": "sossage", "sausages": "sossages", "biscuit": "biskit", "biscuits": "biskits", "breakfast": "brekfast", "chocolate": "choclit", "bicycle": "bisicle", "umbrella": "umbrela", "favourite": "favrit", "laughed": "larfed",
    "very": "verry", "really": "realy", "again": "agen", "tomorrow": "tomoro", "garden": "gardin", "water": "worter", "window": "windo", "river": "rivver", "enough": "enuf", "caught": "cort", "night": "nite", "castle": "carsel",
    "dinosaur": "dinosor", "elephant": "elefant", "vegetables": "vejtables", "custard": "custud", "nothing": "nuffing", "something": "sumfing", "brother": "bruvver", "sister": "sista", "speaking": "speeking", "blanket": "blankit",
    "asleep": "asleap", "magazine": "magazeen", "sandwich": "sanwich", "pickled": "pikled", "mouse": "mowse", "trousers": "trowsers", "kitchen": "kichin", "minutes": "minits", "money": "munny", "funny": "funy", "picture": "pitcher",
    "pudding": "puding", "potatoes": "potaytoes", "lovely": "luvly", "special": "speshal", "answer": "anser", "wrong": "rong", "horse": "horss", "dominoes": "dominose", "teapot": "teepot", "bottle": "bottel", "together": "togever",
    "underneath": "underneef", "whispering": "wispering", "stairs": "stares", "knocks": "nocks", "television": "tellyvishun", "actually": "akshully", "scissors": "sizzers", "spaghetti": "pasketti", "thought": "fort", "quietly": "kwietly",
}
OPENING = ["At the weekend we had sausages for breakfast because there was nothing else.", "On Saturday it was my turn to choose, and I chose custard.", "At the weekend I was a dinosaur until about four o’clock.", "On Sunday I made a castle out of the kitchen chairs, and nobody could have any breakfast.",
           "On Saturday I found the scissors, and that is why I have a fringe.", "At the weekend I had spaghetti, and I had it again on Sunday, because of how much there was.", "On Saturday I helped in the garden for nine minutes.", "On Sunday I was very good, and it was really boring.",
           "At the weekend I had a friend to play, and now I have not got a friend.", "On Saturday I made a sandwich with everything in it, and I had two minutes to eat it, because of the smell.", "On Sunday we had potatoes, and I had mine underneath my jumper.",
           "At the weekend I was ill, but only until school was shut.", "On Saturday I was allowed to answer the telephone, and I said nothing, and somebody laughed.", "On Sunday I went for a walk, because I was told to."]
MIDDLE = ["Then I ate a whole chocolate biscuit that I am not supposed to have found.", "I have a wobbly tooth, and I can turn it right round. It is my favourite.", "I asked if we could have an elephant, and the answer was no again.", "I said sorry, but I had my fingers crossed underneath the table.",
          "We had pudding first, because I got to the kitchen before anybody else.", "I put my best trousers in the river to see if they would float, and actually they do.", "I am going to be a horse when I grow up, or a dentist.", "I counted all the people in church, and eleven of them were asleep.",
          "I can hold my breath for three minutes, but nobody will time me.", "I found some money in the garden, and I have buried it again, so that it will grow.", "I had a special hat on, and I still have.", "I was sick, but only on something that was going in the wash.",
          "I wrote to the king about the potatoes, and I am waiting for an answer.", "I looked in the teapot, and it is only wet.", "I have a favourite stone, and it is called Susan.", "I was very quiet for nearly the whole of the television."]
ENDING = ["That is all, because my pencil is very tired.", "It was the best weekend I have had since last weekend.", "The picture is of us, but really we are bigger.", "I was in bed by eight, and I was not asleep, I was only pretending.", "I cannot say what happened next, because it is a secret, and I have said enough.",
          "Tomorrow I will write about something else.", "Then it was school again. The end.", "I have put a kiss at the bottom, but it is not for you.", "There was something else, but I have thought about it, and I had better not.", "I would like to see somebody else do better, with a pencil like this.", "I hope that you had a lovely weekend as well, but you probably did not."]
# What really goes on at home.
HIDDEN = ["There is something underneath our stairs with a blanket on it, and nobody will say what it is.", "Somebody in our house was up in the night, and I heard the stairs, and now there is something in the shed that is very special."]
FEUD = ["My {who} is not speaking to {other}. It is about {cause}, and I am not supposed to know.", "My {who} says that we do not wave to {other} any more, because of {cause}.", "If we see {other} in the shop then my {who} is suddenly very interested in biscuits. It is all about {cause}."]
FRIEND = ["{other} came round, and laughed with my {who} until I was sent to bed. I could still hear them, and it was not very funny.", "My {who} says that {other} is a really good friend, and that I should get one.", "My {who} and {other} were whispering in the kitchen, and when I came in they both said that they liked my trousers.", "I am going to have to sit next to {other} at Christmas, because my {who} is such good friends with {other}."]
HIDING = ["When {other} knocks at the door my {who} lies down behind the sofa, and I have to say that there is nobody in.", "My {who} says that {other} is a very special person, but not in a lovely voice.", "My {who} does a funny walk, and it is {other}. I am not allowed to do it as well.",
          "We went home a different way, because my {who} saw {other} first.", "My {who} said a word about {other}, and I am not going to write it, because I cannot spell it.", "I asked {other} why my {who} says that about them, and then we had to go home."]
DOG = ["Our dog is called {dog}. {dog} had my sausage, and then {dog} had my sandwich, and then {dog} was very ill.", "{dog} is our dog, and is asleep on my bed again, and so I am going to have to be asleep underneath it.", "I am teaching {dog} to read. So far {dog} can say one word, and it is wrong.", "{dog} ate something in the garden, and we are all waiting."]
BROTHER = ["My {who} says that I was found in a bucket, but I have seen the picture and it was a hospital.", "My {who} has a sign on the bedroom door, and it is about me.", "I told my {who} that there was something underneath the bed, and there was, because I put it there."]
TOLD = ["{it}", "{it} I saw it with my own eyes.", "{it} I am not allowed to talk about it at school.", "{it} It was the best thing that has ever happened."]

STICKERS = {
    "star": ("A gold star", ["{a} has put it on the cat.", "{a} is wearing it, and will not be having a bath until Thursday.", "{a} has gone quite pink, and has shown it to a hedge."]),
    "picture": ("“Lovely picture”", ["{a} says that it isn’t a picture, it’s a map.", "{a} has drawn you eleven more, and they’re all on their way.", "{a} says that the big one is you."]),
    "true": ("“Is this true?”", ["{a} has written “yes” underneath, and then “ask anybody”.", "{a} has written “most of it”.", "{a} took the book home to ask, and now nobody at home is speaking."]),
    "seeme": ("“See me”", ["{a} came to see you. You looked at each other for a bit, and then it was lunch.", "{a} has seen you, and thinks that you look tired.", "{a} says that you can be seen perfectly well from over there."]),
}
NEWS = ["The news books have been marked. {a} got every word back with a ring round it, and is having them framed.", "The news books have gone home, and three front doors have been shut rather quickly.", "{you} has marked the news books, and now knows a good deal more than anybody meant to say."]


def _dice(village, *what):
    return random.Random(" ".join(str(one) for one in ("news books", village.seed, *what)))


def _week(village):
    """The Monday that it all goes back to, as a number of days."""
    return village.minute // DAY - village.today().weekday()


def _writers(village):
    today = village.today()
    return [p for p in village.living() if YOUNGEST <= p.age(today) <= OLDEST and not (p.guest or p.visiting or p.you)]


def _calls(village, child, other):
    """What a child calls somebody they live with."""
    if other.id in child.parents:
        return "mum" if other.she else "dad"
    if set(other.parents) & set(child.parents):
        return "sister" if other.she else "brother"
    return ""


def _happened(village, child, home, dice):
    """Things that were in the news, about people at home, put the way that they would put it."""
    found = []
    for line in village.chronicle[::-1]:
        if village.minute - line["t"] > 9 * DAY or line["kind"] not in ("incident", "village") or len(line["who"]) != 1:
            continue
        p = village.people.get(line["who"][0])
        if p is None or not line["text"].startswith(p.name + " "):
            continue
        said = re.split(r"(?<=[.])\s", line["text"][len(p.name) + 1:])[0]
        if p.id == child.id:
            if not re.search(r"\b(he|she|him|her|his|they|them|their|has|is|was|says)\b", said):
                found.append("I " + said)
        elif p in home and not re.search(rf"\b{re.escape(p.first)}\b|\bsays\b|“", said):
            found.append(f"My {_calls(village, child, p)} {said}")
    return dice.sample(found, min(2, len(found)))


def _secrets(village, child, home, dice):
    """What they weren't supposed to notice, the best of it first."""
    from . import mystery
    found, grown = [], [p for p in home if p.id in child.parents]
    case = mystery.open_case(village)
    if case and case["culprit"] in {p.id for p in grown}:
        found.append(dice.choice(HIDDEN))
    rest = []
    for p in grown:
        who = _calls(village, child, p)
        for key, bond in sorted(village.bonds.items()):
            pair = key.split("|")
            if p.id not in pair or bond["kind"] not in ("feud", "friends"):
                continue
            other = village.people[pair[0] if pair[1] == p.id else pair[1]]
            if not other.alive or other in home:
                continue
            if bond["kind"] == "feud" and bond.get("cause"):
                rest.append(dice.choice(FEUD).format(who=who, other=other.name, cause=bond["cause"]))
            elif bond["kind"] == "friends":
                rest.append(dice.choice(FRIEND).format(who=who, other=other.name))
        least = None if dice.random() < .5 else min((q for q in village.living() if q.home != child.home and village.is_adult(q)), key=lambda q: (p.relations.get(q.id, 0), q.id), default=None)
        if least and p.relations.get(least.id, 0) < -25:
            rest.append(dice.choice(HIDING).format(who=who, other=least.name))
        if p.dog:
            rest.append(dice.choice(DOG).format(dog=p.dog))
    rest += [dice.choice(BROTHER).format(who=_calls(village, child, p)) for p in home if p not in grown and p.age(village.today()) > child.age(village.today())]
    dice.shuffle(rest)
    return found + rest


def _misspell(text, many, dice):
    """Get some of it wrong: (the words as written, [[which one, what it ought to be], ...])."""
    written, could = text.split(" "), []
    for n, word in enumerate(written):
        bare = re.sub(r"[^A-Za-z]", "", word)
        if bare.lower() in SPELT and bare in word:
            could.append((n, bare))
    wrong = []
    for n, bare in sorted(dice.sample(could, min(many, len(could)))):
        out = SPELT[bare.lower()]
        out = out[0].upper() + out[1:] if bare[0].isupper() else out
        written[n] = written[n].replace(bare, out)
        wrong.append([n, bare])
    return written, wrong


def _write(village, child, dice, openings, middles, endings):
    today = village.today()
    home = [p for p in village.living() if p.home == child.home and p is not child and _calls(village, child, p)]
    news, secrets = _happened(village, child, home, dice), _secrets(village, child, home, dice)
    middle = [dice.choice(TOLD).format(it=it) for it in news[:1]] + secrets[:1] + news[1:]
    middle = (middle + [middles.pop()])[:4]
    text = " ".join([openings.pop(), *middle, endings.pop()])
    age = child.age(today)
    written, wrong = _misspell(text, 5 if age <= 6 else 4 if age <= 8 else 3, dice)
    looks = [dict(id=p.id, name=p.name, who="me" if p is child else _calls(village, child, p), coat=p.coat, hat=p.hat, height=p.height, age=p.age(today)) for p in [child, *sorted(home, key=lambda p: (-p.age(today), p.id))]][:6]
    return dict(who=child.id, name=child.name, age=age, written=written, wrong=wrong, home=looks, dog=next((p.dog for p in home if p.dog), ""), marked=None)


def watch(village):
    """They are handed in on Monday morning, or as soon as anybody asks, the first time."""
    week, book = _week(village), village.marking
    if book and (book["week"] == week or village.today().weekday() == 0 and village.minute % DAY < REGISTER):
        return
    dice, writers = _dice(village, week), _writers(village)
    # Somebody who wrote one last week has probably had enough.
    last = {one["who"] for one in book["books"]} if book else set()
    dice.shuffle(writers)
    writers.sort(key=lambda p: p.id in last)
    # All of the lines have a turn before any of them comes round again.
    parts = []
    for lines in (OPENING, MIDDLE, ENDING):
        turn = week // 7 * BOOKS % len(lines)
        order = _dice(village, "order", len(lines), lines[0]).sample(lines, len(lines))
        parts.append((order[turn:] + order[:turn])[:BOOKS][::-1])
    book = book or dict(marked=0, perfect=0, star=False)
    village.marking = dict(book, week=week, books=[_write(village, child, dice, *parts) for child in writers[:BOOKS]])


def is_open(village):
    return bool(village.marking and any(not one["marked"] for one in village.marking["books"]))


def mark(village, n, rings, sticker):
    """Rings round words, and something to stick in at the bottom."""
    books = village.marking["books"] if village.marking else []
    if type(n) is not int or not 0 <= n < len(books):
        raise ValueError("there is no such book")
    book = books[n]
    if book["marked"]:
        raise ValueError("that one has been marked, and it’s in ink")
    if type(rings) is not list or not all(type(one) is int and 0 <= one < len(book["written"]) for one in rings) or len(set(rings)) != len(rings):
        raise ValueError("the red pen has gone through the paper")
    if type(sticker) is not str or sticker not in STICKERS:
        raise ValueError("there isn’t a sticker like that")
    wrong = {at for at, _ in book["wrong"]}
    found, extra = len(wrong & set(rings)), len(set(rings) - wrong)
    child, dice = village.people[book["who"]], _dice(village, "marked", village.marking["week"], n)
    said = "You found every one of them." if found == len(wrong) else f"You found {words.NUMBERS[found] if found else 'none'} of the {words.NUMBERS[len(wrong)]}."
    if extra:
        said += f" {'One' if extra == 1 else words.NUMBERS[extra].capitalize() if extra < 13 else 'Dozens'} of your rings {'is' if extra == 1 else 'are'} round {'a word that was' if extra == 1 else 'words that were'} perfectly all right."
    said += " " + dice.choice(STICKERS[sticker][1]).format(a=child.first)
    book["marked"] = dict(rings=sorted(rings), sticker=sticker, said=said, clean=found == len(wrong) and not extra)
    total = village.marking
    total["marked"] += 1
    total["perfect"] += book["marked"]["clean"]
    if child.alive:
        child.mood += 6 if sticker == "star" else 2
        if village.you and sticker == "star":
            village.recall(child, village.people[village.you["id"]], 6, "I got a gold star")
    if all(one["marked"] for one in books):
        total["star"] = total["star"] or len(books) >= 2 and all(one["marked"]["clean"] for one in books)
        you = village.people[village.you["id"]] if village.you else None
        village.tell(dice.choice(NEWS).format(a=child.first, you=you.name if you else "Somebody"), "village", 3, [child])
    return dict(ok=True, said=said)


def page(village):
    """The books. What is wrong with them isn't mentioned until they have been marked."""
    book, shown = village.marking or dict(marked=0, perfect=0, star=False, books=[]), []
    for one in book["books"]:
        shown.append(dict({k: one[k] for k in ("who", "name", "age", "written", "home", "dog", "marked")}, first=village.people[one["who"]].first, many=len(one["wrong"]), wrong=one["wrong"] if one["marked"] else []))
    return dict(books=shown, stickers=[[key, name] for key, (name, _) in STICKERS.items()], marked=book["marked"], perfect=book["perfect"], star=book["star"])
