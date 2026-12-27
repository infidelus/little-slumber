"""Flags on the church tower.

Two people learnt semaphore in the Scouts, and have never been able to leave it alone. One of them stands on the church
tower and the other is on the far side of the river, and they talk to each other all day, slowly. There is a card that
says what the flags mean. It was left out in the rain, so after the first time some of the letters have come off.

These are the real signals, as they look to somebody watching. The arms point to one of eight places, which are numbered
clockwise, and 0 is straight down. Nobody has ever needed a letter that isn't here.
"""

import random
import re

from . import resident

ARMS = {"A": (1, 0), "B": (2, 0), "C": (3, 0), "D": (4, 0), "E": (5, 0), "F": (6, 0), "G": (7, 0), "H": (1, 2), "I": (1, 3), "J": (4, 6), "K": (1, 4), "L": (1, 5), "M": (1, 6), "N": (1, 7), "O": (2, 3), "P": (2, 4), "Q": (2, 5),
        "R": (2, 6), "S": (2, 7), "T": (3, 4), "U": (3, 5), "V": (4, 7), "W": (5, 6), "X": (5, 7), "Y": (3, 6), "Z": (6, 7)}
SMUDGED = [0, 2, 3, 4, 5, 6]         # letters that have come off the card: the first time, then the next
LONGEST = 24                         # the most that you can send, before your arms give out
STAR = 5
MOST_SENT = 5
NEWS = [("TEA IS READY", "It has been ready since ten past three."), ("SEND MORE CAKE", "There is no way of sending cake by flag. They have looked into it."), ("WHO HAS MY LADDER", "It is under the person who is asking."), ("THE GOOSE IS BACK", "There was a silence after that, and then some running."),
        ("ASK {A} ABOUT THE JAM", "{B} has asked. {A} would rather not say."), ("{A} IS UP A TREE", "{A} says that it’s for a good reason, and that somebody should bring the ladder."), ("DO NOT LOOK NOW", "Everybody looked."), ("{A} SNORES", "It can be heard from the tower."),
        ("VICAR HAS LOST A SOCK", "It’s on the weathercock, which is how they know."), ("I CAN SEE YOUR HOUSE", "This is what everybody says first, from up there."), ("IS IT LUNCH YET", "It was half past nine."), ("MY ARMS HURT", "That took a long time to say, considering."),
        ("COW IN THE POST OFFICE", "She was after a stamp, or had been told about the carpet."), ("{A} OWES {B} A PIE", "{A} disputes the pie."), ("PIGEON ON MY HEAD", "It stayed there for the whole of the next message."), ("SORRY WRONG VILLAGE", "Nobody knows who that was for."),
        ("DID YOU GET MY LETTER", "They live forty yards apart."), ("I DROPPED A FLAG", "This explains the last word, which was mostly guesswork."), ("STOP WAVING AT {A}", "{A} had been waving back for twenty minutes."), ("THE STAIRS ARE LOCKED", "They got down at about six, when somebody came to ring the bells.")]
BACK = {
    "HELP": "Somebody has rung for the lifeboat. It is eleven miles to the sea.", "TEA": "Four people have put kettles on, separately.", "CAKE": "There is now a small queue at the bottom of the tower.", "HELLO": "They have waved back. That one isn’t in the alphabet. It’s just waving.",
    "FIRE": "It turned out that you didn’t mean it, and the man with the bucket has been very good about it.", "GOOSE": "Everybody has gone indoors.", "PIG": "The pig has been told, and is pleased to have been thought of.", "LOVE": "They have both gone rather red. Each of them thinks that it was for the other.",
}
NAMED = ["{A} saw that, and is on the way up.", "{A} can’t read it, but knows their own name when they see it.", "{A} would like it to be known that there is another side to that."]
ANSWERS = ["They are looking it up.", "The answer was “WHAT”.", "They say that your Q wants work. You didn’t use one.", "A man on the number 12 thought that it was for him, and got off.", "The answer was very long, and seemed to be mostly about gravel.", "They both sat down for a minute after that.", "They have written it on the wall, up there, with the date."]
READ = "{me} can read the flags on the church tower now, so {who} has started spelling everything backwards."


def _plain(name):
    return bool(re.fullmatch("[A-Z]{2,8}", name.upper()))


def make(village, number):
    dice = random.Random(f"flags {village.seed} {number}")
    grown = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    who, far = dice.sample(grown, 2)
    others = [p for p in grown if p not in (who, far) and _plain(p.first)]
    a, b = dice.sample(others, 2)
    order = list(range(len(NEWS)))
    random.Random(f"flags {village.seed} {number // len(NEWS)}").shuffle(order)          # all of them once, before any of them twice
    words, after = NEWS[order[number % len(NEWS)]]
    words = words.format(A=a.first.upper(), B=b.first.upper())
    letters = sorted(set(words) - {" "})
    count = SMUDGED[min(number, len(SMUDGED) - 1)]
    # Most of what has come off is in the message. The rest is there so that you can't be sure.
    lost = dice.sample(letters, min(count - count // 3, len(letters)))
    lost += dice.sample(sorted(set(ARMS) - set(letters)), count - len(lost))
    return dict(number=number, who=who.id, far=far.id, words=words, after=after.format(A=a.first, B=b.first), lost=sorted(lost), day=None)


def _today(village):
    return village.today().isoformat()


def tally(village):
    count = village.flags["read"] if village.flags else 0
    return count, count >= STAR


def is_waving(village):
    """Whether there is something to read."""
    book = village.flags
    return not book or book["now"]["day"] != _today(village)


def begin(village):
    book = village.flags
    if book and not book["now"]["day"]:
        raise ValueError("you haven’t read the last one yet")
    if not is_waving(village):
        raise ValueError("they are having a rest. There will be another one tomorrow")
    now = make(village, book["now"]["number"] + 1 if book else 0)
    village.flags = dict(read=book["read"] if book else 0, sent=book["sent"] if book else [], now=now)
    return dict(said="")


def read(village, number, letters):
    """What you think that it says, without the gaps. It says which are wrong, if any are."""
    book = village.flags
    if not book or book["now"]["day"]:
        raise ValueError("nobody is waving anything")
    now = book["now"]
    words = now["words"].replace(" ", "")
    if type(number) is not int or number != now["number"] or type(letters) is not str or len(letters) != len(words) or not re.fullmatch("[A-Z]+", letters):
        raise ValueError("there has to be a letter for each of them")
    wrong = [n for n, (mine, theirs) in enumerate(zip(letters, words)) if mine != theirs]
    if wrong:
        return dict(said=f"That isn’t quite it. {'One of them is' if len(wrong) == 1 else f'{len(wrong)} of them are'} wrong.", wrong=wrong)
    now["day"] = _today(village)
    book["read"] += 1
    if book["read"] == STAR:
        me = resident.you(village) if village.you else None
        village.tell(READ.format(me=me.first if me else "Somebody", who=village.people[now["who"]].first), "village", 6, [me] if me else [])
    return dict(said="That’s what it says.", wrong=[])


def send(village, text):
    """Say something back. It isn't put in the paper, or anywhere else."""
    book = village.flags
    if not book or not book["now"]["day"]:
        raise ValueError("it’s rude to interrupt. Read theirs first")
    if type(text) is not str:
        raise ValueError("there isn’t a flag for that")
    text = " ".join(text.upper().split())
    if not re.fullmatch("[A-Z ]+", text):
        raise ValueError("there are only flags for letters. Numbers and commas have to be shouted")
    if len(text) > LONGEST:
        raise ValueError(f"your arms won’t last. {LONGEST} letters and gaps is the most that anybody can do")
    words, dice = text.split(), random.Random(f"flags back {village.seed} {book['now']['number']} {text}")
    known = [p for p in village.living() if p.first.upper() in words and not p.you]
    if known:
        answer = dice.choice(NAMED).format(A=known[0].first)
    else:
        answer = next((BACK[word] for word in words if word in BACK), None) or dice.choice([line for line in ANSWERS if "Q wants" not in line or "Q" not in text])
    book["sent"] = ([dict(text=text, answer=answer)] + book["sent"])[:MOST_SENT]
    return dict(said=answer, text=text)


def page(village):
    book = village.flags
    count, star = tally(village)
    out = dict(now=None, waving=is_waving(village), read=count, star=star, sent=book["sent"] if book else [], arms={letter: list(arms) for letter, arms in ARMS.items()}, longest=LONGEST)
    if book:
        now = book["now"]
        who, far = village.people[now["who"]], village.people[now["far"]]
        out["now"] = dict(number=now["number"], waves=[None if letter == " " else list(ARMS[letter]) for letter in now["words"]], lost=now["lost"], done=bool(now["day"]), words=now["words"] if now["day"] else "", after=now["after"] if now["day"] else "",
                          who=dict(id=who.id, name=who.name, first=who.first, coat=who.coat, hat=who.hat, height=who.height, age=who.age(village.today())), far=far.first)
        out["arms"] = {letter: arms for letter, arms in out["arms"].items() if now["day"] or letter not in now["lost"]}
    return out
