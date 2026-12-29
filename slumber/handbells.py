"""
The handbells: eight of them, on a cloth, on the big table in the village hall.

Four people ring two each, if somebody will only teach them the tune. That's you. You
hear a few notes, ring them back, and go on to the next few, until there's a whole tune.
There is no clock, and a wrong note only means hearing it again.

All of the tunes are old enough to belong to everybody. Each number is a bell, from 1 at
the bottom to 8 at the top, and what comes after it is how long it lasts. A "/" is where
you stop for breath, and it's your turn.
"""
import random

from . import resident

DAY = 1440
LASTS = {",": .5, "": 1, ";": 1.5, "-": 2, "=": 3, "#": 4}
WAYS = ("card", "eye", "ear")               # the easiest first: the numbers are written down, or you watch, or you only listen
MOST = 999                                   # wrong notes, after which nobody is counting

# The name, whether it's only for Christmas, and the tune
TUNES = {
    "oranges": ("Oranges and Lemons", False, "5 3 5 3 1- / 2, 3, 4 2 5 3 1-"),
    "lamb": ("Mary Had a Little Lamb", False, "3 2 1 2 / 3 3 3- / 2 2 2- 3 5 5- / 3 2 1 2 / 3 3 3 3 / 2 2 3 2 1#"),
    "twinkle": ("Twinkle, Twinkle, Little Star", False, "1 1 5 5 6 6 5- / 4 4 3 3 2 2 1- / 5 5 4 4 3 3 2- / 5 5 4 4 3 3 2- / 1 1 5 5 6 6 5- / 4 4 3 3 2 2 1-"),
    "boat": ("Row, Row, Row Your Boat", False, "1; 1; 1 2, 3; / 3 2, 3 4, 5= / 8, 8, 8, 5, 5, 5, / 3, 3, 3, 1, 1, 1, / 5 4, 3 2, 1="),
    "weasel": ("Pop Goes the Weasel", False, "1 1, 2 2, / 3, 5, 3, 1; / 1 1, 2 2, 3; 1; / 1 1, 2 2, / 3, 5, 3, 1; / 6; 2 4, 3; 1;"),
    "joy": ("The Ode to Joy", False, "3 3 4 5 / 5 4 3 2 / 1 1 2 3 / 3; 2, 2- / 3 3 4 5 / 5 4 3 2 / 1 1 2 3 / 2; 1, 1-"),
    "mice": ("Three Blind Mice", False, "3; 2; 1= / 3; 2; 1= / 5; 4 4, 3= / 5; 4 4, 3= / 5, 8 8, 7, 6, 7, / 8 5, 5 / 5, 8, 8, 8, 7, 6, 7, / 8 5, 5 / 5, 8, 8, 8, 7, 6, 7, / 8, 5, 5, 5 / 4, 3; 2; 1="),
    "jingle": ("Jingle Bells", True, "3 3 3- 3 3 3- / 3 5 1; 2, 3# / 4 4 4; 4, 4 / 3 3 3, 3, / 5 5 4 2 1#"),
    "world": ("Joy to the World", True, "8- 7; 6, 5= / 4 3- 2- 1= / 5 6= / 6 7= / 7 8="),
    "nowell": ("The First Nowell", True, "3, 2, 1; 2, 3, 4, 5- / 6, 7, 8 7 6 5- / 6, 7, 8 7 6 / 5 6 7 8 5 4 3-"),
}
STAR = [key for key, (_, christmas, _) in TUNES.items() if not christmas]        # nobody should have to wait until December

SAID = [["“Not one wrong note. I’d been going to say something about wrong notes, and now I’ve nothing to say.”", "“That was perfect. We shall soon see to that.”", "“I didn’t know that it went like that. I thought that it went like we do it.”"],
        ["“You found nearly all of it straight away, and the rest was in there somewhere.”", "“That’s it. That’s the tune. I’d know it anywhere, now.”", "“Very nice. I only winced the once.”"],
        ["“You got there. Several other places as well, but you got there.”", "“I liked the bits that weren’t in it. You don’t hear those often.”", "“It’s a longer tune than I remembered.”"]]
NEWS = ["The handbell ringers have learnt “{name}”. They would like it to be known that they can stop whenever they want.",
        "“{name}” was heard from the village hall, on handbells. {late} was half a note behind, which people have come to rely on.",
        "The handbell ringers can now do “{name}”, all the way to the end, and nearly together.",
        "Somebody has taught the handbell ringers “{name}”. The ducks have moved to the far side of the pond."]


def pieces(key):
    """The tune in short pieces, each of which is a list of [which bell, how many beats]."""
    return [[[int(note[0]), LASTS[note[1:]]] for note in piece.split()] for piece in TUNES[key][2].split("/")]


def ringers(village):
    """The four people whose bells they are today, and which one of them is always late."""
    dice = random.Random(f"handbells {village.seed} {village.minute // DAY}")
    able = [p for p in village.living() if 10 <= p.age(village.today()) <= 90 and not p.guest and not p.you and not p.visiting]
    dice.shuffle(able)
    able.sort(key=lambda p: p.hobby != "bell-ringing")
    return able[:4], dice.randrange(4)


def _shut(village, key):
    """Why not, if it's the wrong time of year."""
    today = village.today()
    return "not until December" if TUNES[key][1] and today.month != 12 and (today.month, today.day) > (1, 6) else ""


def page(village):
    learnt, (four, late) = (village.handbells or {}).get("learnt", {}), ringers(village)
    return dict(tunes=[dict(key=key, name=name, christmas=christmas, shut=_shut(village, key), pieces=pieces(key), learnt=learnt.get(key, -1)) for key, (name, christmas, _) in TUNES.items()],
                ringers=[dict(id=p.id, name=p.name, first=p.first) for p in four], late=late, star=tally(village)[1], still=sum(key not in learnt for key in STAR))


def learn(village, key, way, slips):
    """You've rung it all the way through, a piece at a time. `slips` is how many wrong notes there were on the way."""
    if type(key) is not str or key not in TUNES or type(way) is not int or not 0 <= way < len(WAYS) or type(slips) is not int or not 0 <= slips <= MOST:
        raise ValueError("nobody could tell what that was meant to be")
    if _shut(village, key):
        raise ValueError(f"nobody will ring “{TUNES[key][0]}” until December. It’s supposed to be unlucky")
    book = village.handbells or dict(learnt={}, times=0, told=-1)
    before, day, (four, late) = book["learnt"].get(key, -1), village.minute // DAY, ringers(village)
    dice = random.Random(f"rung {village.seed} {book['times']}")
    if before < 0:
        for person in four:
            resident.noticed(village, person, 3, f"{{me}} taught the ringers “{TUNES[key][0]}”")
        if book["told"] != day and len(four) == 4:
            village.tell(dice.choice(NEWS).format(name=TUNES[key][0], late=four[late].name), "village", 4)
            book = dict(book, told=day)
    village.handbells = dict(book, learnt=dict(book["learnt"], **{key: max(before, way)}), times=book["times"] + 1)
    speaker = dice.choice(four) if four else None
    return dict(new=before < 0, star=before < 0 and tally(village)[1], said=dice.choice(SAID[0 if not slips else 1 if slips < 6 else 2]), who=dict(id=speaker.id, name=speaker.name) if speaker else None)


def tally(village):
    learnt = (village.handbells or {}).get("learnt", {})
    return len(learnt), all(key in learnt for key in STAR)
