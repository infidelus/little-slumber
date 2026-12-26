"""
The dawn chorus.

Somebody leaves a tape recorder on the windowsill, and there are five birds on it every morning. You say who
they are. Each song is made here, from scratch, as a list of notes. The browser plays them, and draws them as
well, so that it can all be done with the sound off.

The tunes are copied from how the real birds go: a great tit does say "teacher", a song thrush does say
everything twice or three times, and a wood pigeon does stop in the middle.
"""
import random

DAY = 1440
CALLS = 5
OLDEST = 60                    # days that a tape is kept for
ALL_YEAR = range(1, 13)

# What it is called, the months in which it sings, how the song goes in words, and what to look for in the picture.
BIRDS = {
    "robin": ("robin", ALL_YEAR, "Thin and silvery, like water going down a very small drain. No two bits of it are the same.", "High up, in short bursts, and every burst is different."),
    "wren": ("wren", ALL_YEAR, "Enormously loud, for something that weighs the same as a pound coin. There is a rattle in the middle.", "Very quick, very long, and with a row of notes in the middle that are all the same."),
    "blackbird": ("blackbird", (2, 3, 4, 5, 6, 7), "Slow and rich, like somebody whistling with their hands in their pockets. Then it goes squeaky, and gives up.", "Slow, low notes, and then something small and scribbly at the top."),
    "thrush": ("song thrush", (1, 2, 3, 4, 5, 6, 7), "Says everything two or three times, in case you weren’t listening.", "A shape, and the same shape again. Then a different one, again and again."),
    "greattit": ("great tit", (1, 2, 3, 4, 5, 6), "“Teacher, teacher, teacher.” It is like a squeaky pump.", "High, low, high, low, as regular as a saw."),
    "chiffchaff": ("chiffchaff", (3, 4, 5, 6, 7, 9), "It says its own name, over and over, and not quite in order.", "Short ticks, some higher and some lower, with no pattern to it."),
    "cuckoo": ("cuckoo", (4, 5, 6), "You know this one.", "Two low notes, the second below the first."),
    "woodpigeon": ("wood pigeon", (2, 3, 4, 5, 6, 7, 8, 9, 10), "“Take two cows, Taffy. Take two cows, Taffy. Take…” It always stops in the middle.", "Five low notes in each lot, and one left over at the end."),
    "dove": ("collared dove", ALL_YEAR, "“United. United. United.” It has never been known to support anybody else.", "Three low notes in each lot, and the middle one is the longest."),
    "tawny": ("tawny owl", (1, 2, 3, 9, 10, 11, 12), "One long hoot, a pause to think about it, and then a wobbly one. It ought to be in bed.", "One low note, a gap, a tiny one, and then a long one that shakes."),
    "yellowhammer": ("yellowhammer", (3, 4, 5, 6, 7, 8), "“A little bit of bread and no cheese.”", "A row of quick notes, all the same, and then one long one: the cheese."),
    "chaffinch": ("chaffinch", (2, 3, 4, 5, 6), "It runs down the scale, faster and faster, and falls over at the bottom.", "Down like a flight of stairs, with a kick at the end."),
}
RIGHT = ["Yes, a {bird}.", "A {bird}. That’s the one.", "It is a {bird}, and it would like you to know that it has a tree.", "Quite right: a {bird}."]
WRONG = ["No, that was a {bird}. You said a {guess}, and it has been told.", "It was a {bird}. An easy mistake, unless you’re a {guess}.", "That’s a {bird}. The {guess} is next door, keeping quiet."]
DONE = ["Not one. The birds are not upset. They hadn’t noticed you.", "One out of five. It’s a start, and they start very early.", "Two out of five. The rest were just birds.", "Three out of five. You could go for a walk with somebody, and be quite annoying.",
        "Four out of five. The one that got away is singing about it.", "All five. There are people with binoculars who couldn’t do that."]
NEWS = ["{you} can tell who is singing without getting out of bed. {you} says that this is the only way to do it.", "{you} named all five of the birds on the tape. One of them had been hoping to stay anonymous."]


# -- the songs --------------------------------------------------------------------------------
def _sing(bird, dice):
    """One song, as [when it starts, how long it lasts, the pitch it starts at, the pitch it ends at, how loud]. Seconds, and hertz."""
    notes, off, pace = [], dice.uniform(.96, 1.04), dice.uniform(.94, 1.07)

    def add(at, long, start, end=None, loud=1.0):
        notes.append([round(at * pace, 3), round(long * pace, 3), round(start * off), round((end or start) * off), round(loud, 2)])

    if bird == "cuckoo":
        for n in range(4):
            add(n * 1.25, .2, 690, 670)
            add(n * 1.25 + .36, .32, 545, 530)
    elif bird == "chiffchaff":
        for n in range(15):
            high = dice.random() < .5
            add(n * .3, .09, 6400 if high else 4300, 4700 if high else 3000)
    elif bird == "greattit":
        for n in range(7):
            add(n * .42, .13, 5700, 5500)
            add(n * .42 + .2, .15, 4100, 4000)
    elif bird == "woodpigeon":
        for n in range(3):
            for at, long, pitch in ((0, .24, 430), (.36, .58, 510), (1.08, .5, 470), (1.74, .16, 500), (2.02, .24, 430)):
                if n < 2 or at == 0:
                    add(n * 2.9 + at, long, pitch, pitch * .97)
    elif bird == "dove":
        for n in range(4):
            add(n * 1.5, .22, 560, 580)
            add(n * 1.5 + .3, .52, 640, 600)
            add(n * 1.5 + .92, .24, 560, 530)
    elif bird == "tawny":
        add(0, .85, 760, 800)
        add(2.3, .1, 740, 760)
        for n in range(11):
            add(2.75 + n * .1, .1, 830 + 45 * (n % 2), 830 + 45 * ((n + 1) % 2), 1 if n % 2 else .7)
        add(3.85, .5, 850, 740)
    elif bird == "yellowhammer":
        for turn in range(2):
            for n in range(10):
                add(turn * 2.9 + n * .13, .08, 5900, 5100, .4 + n * .06)
            add(turn * 2.9 + 1.4, .75, 4700, 4650)
    elif bird == "chaffinch":
        for turn in range(2):
            at = turn * 3.1
            for n in range(14):
                add(at, .09 - n * .003, 6300 - n * 210, 5000 - n * 160)
                at += .16 - n * .006
            add(at + .02, .12, 2500, 5600)
            add(at + .17, .16, 4600, 2700)
    elif bird == "thrush":
        at = 0
        for _ in range(4):
            shape = [(dice.uniform(.07, .16), dice.uniform(2200, 5200), dice.uniform(2200, 5200)) for _ in range(dice.choice((2, 3)))]
            for _ in range(dice.choice((3, 3, 4)) if shape[0][0] < .12 else 3):
                for long, start, end in shape:
                    add(at, long, start, end)
                    at += long + .04
                at += .1
            at += .34
    elif bird == "blackbird":
        for turn in range(3):
            at = turn * 2.6
            for _ in range(dice.choice((4, 5))):
                long, start = dice.uniform(.16, .34), dice.uniform(1600, 2700)
                add(at, long, start, start * dice.uniform(.82, 1.2))
                at += long + .05
            for _ in range(6):
                add(at, .04, dice.uniform(5200, 7600), dice.uniform(5200, 7600), .35)
                at += .055
    elif bird == "robin":
        for turn in range(3):
            at = turn * 2.4
            for _ in range(dice.choice((9, 11, 13))):
                long, start = dice.choice((.05, .07, .16)), dice.uniform(3000, 7600)
                add(at, long, start, max(2600, min(7900, start * dice.uniform(.66, 1.45))), .8)
                at += long + dice.choice((.015, .05))
    elif bird == "wren":
        at = 0
        for part in range(5):
            if part in (1, 3):
                pitch = dice.uniform(4300, 5600)
                for _ in range(17):
                    add(at, .034, pitch * 1.12, pitch * .9)
                    at += .052
            else:
                shape = [(dice.uniform(4000, 7200), dice.uniform(4000, 7200)) for _ in range(3)]
                for n in range(9):
                    add(at, .062, *shape[n % 3])
                    at += .085
            at += .03
    return notes


def singing(village, day):
    """Everybody who might be heard at that time of year."""
    month = village.date_of(day * DAY).month
    return [bird for bird, (_, months, *_) in BIRDS.items() if month in months]


def _tape(village, day):
    """The five that are on it, in order, with the notes for each."""
    dice = random.Random(f"tape {village.seed} {day}")
    about = singing(village, day)
    dice.shuffle(about)
    birds = (about + [dice.choice(about) for _ in range(CALLS)])[:CALLS]
    return [(bird, _sing(bird, random.Random(f"song {village.seed} {day} {n} {bird}"))) for n, bird in enumerate(birds)]


# -- saying who they are ----------------------------------------------------------------------
def _now(village):
    """This morning’s tape, without writing anything down. One that you have started on stays in the machine."""
    day, book = village.minute // DAY, village.chorus or dict(known=[], tapes=0, right=0, full=0, told=-99)
    return dict(book) if book.get("guesses") and len(book["guesses"]) < CALLS or book.get("day") == day else dict(book, day=day, guesses=[])


def page(village):
    now = _now(village)
    tape = _tape(village, now["day"])
    about = singing(village, now["day"])
    calls = []
    for n, (bird, notes) in enumerate(tape):
        call = dict(notes=notes, guess="", bird="")
        if n < len(now["guesses"]):
            call.update(guess=now["guesses"][n], bird=bird)              # and not before
        calls.append(call)
    return dict(day=now["day"], calls=calls, choices=[dict(key=b, name=BIRDS[b][0]) for b in sorted(about, key=lambda b: BIRDS[b][0])],
                known=len(now["known"]), of=len(BIRDS), tapes=now["tapes"], right=now["right"], full=now["full"],
                guide=[dict(key=b, name=name, goes=goes, looks=looks, here=b in about, notes=_sing(b, random.Random(f"guide {b}")) if b in now["known"] else [])
                       for b, (name, _, goes, looks) in sorted(BIRDS.items(), key=lambda item: item[1][0])])


def guess(village, day, call, bird):
    today = village.minute // DAY
    if type(day) is not int or type(call) is not int or type(bird) is not str:
        raise ValueError("that isn’t a bird")
    now = _now(village)
    if day != now["day"]:
        # It was still playing when the day changed, which happens a good deal at a gallop.
        if now["guesses"] or not today - OLDEST <= day < today or day <= (village.chorus or {}).get("day", -1):
            raise ValueError("that tape has been recorded over")
        now = dict(now, day=day, guesses=[])
    if len(now["guesses"]) >= CALLS:
        raise ValueError("that’s all of them. There will be some more in the morning")
    if call != len(now["guesses"]):
        raise ValueError("you have answered that one")
    if bird not in singing(village, day):
        raise ValueError("there aren’t any of those at this time of year")
    real = _tape(village, day)[call][0]
    right = bird == real
    now["guesses"] = now["guesses"] + [bird]
    now["right"] += right
    new = right and real not in now["known"]
    if new:
        now["known"] = now["known"] + [real]
    dice = random.Random(f"windowsill {village.seed} {day} {call}")
    said = dice.choice(RIGHT if right else WRONG).format(bird=BIRDS[real][0], guess=BIRDS[bird][0])
    if len(now["guesses"]) == CALLS:
        score = sum(g == b for g, (b, _) in zip(now["guesses"], _tape(village, day)))
        now["tapes"] += 1
        now["full"] += score == CALLS
        said += " " + DONE[score]
        if score == CALLS and today - now["told"] >= 10:
            now["told"] = today
            you = village.people[village.you["id"]] if village.you else None
            village.tell(dice.choice(NEWS).format(you=you.name if you else "Somebody"), "nature", 4, [you] if you else [])
    village.chorus = now
    return dict(ok=True, said=said, right=right, new=new)
