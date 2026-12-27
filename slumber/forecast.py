"""Whether it will rain tomorrow, going by the signs.

There are six signs, and everybody swears by one of them. A sign here is right about as often as it is ever going to
be, and that is settled for the whole of the year. One of them is very good. One might as well be a coin. One is
nearly always wrong, which is every bit as useful, once you know. One has only ever had the one opinion.

So there is a book, where somebody writes down what each of them said, and what it did. You have to work out which to
listen to. The weather is the village's real weather, and was decided before anybody asked a cow about it.
It uses dice of its own, so that nothing else depends on it.
"""

import random

from . import resident

DAY = 1440
OPENS = 18 * 60                # by which time it is safe to say what today did
WET = ("drizzle", "rain", "storm", "snow")
KEPT = 10                      # days in the book
GOOD = 7                       # right in a row, for a star
QUIET = 6                      # days before you are in the news about it again

# What each of them looks like when it says that it will be dry, and when it says that it will be wet.
SIGNS = {
    "knee": ("{a}’s knee", "It has gone up the stairs twice, and not mentioned it.", "It is giving {a} what for. You can hear it from here."),
    "seaweed": ("The seaweed on the door of the shop", "It is as crisp as a crisp.", "It has gone limp, and is leaning on the bell."),
    "cow": ("The cow in Far Field", "She is standing up, looking at nothing.", "She is lying down, on the only dry bit."),
    "cat": ("The cat at the post office", "She is asleep in the window, with her feet in the air.", "She is washing behind her ears, and then again."),
    "cone": ("The fir cone on the vicar’s windowsill", "It is wide open.", "It has shut itself up tight."),
    "smoke": ("The smoke from the pub chimney", "It is going straight up.", "It has come down again, and is in the garden."),
}
# How often each sort of sign is right, in a hundred. The last has nothing to do with the weather: it says that it will rain.
SORTS = (93, 82, 70, 50, 12, None)
TRUSTS = {93: "It is hardly ever wrong. Nobody knows how it does it.", 82: "It is good. It isn’t as good as it thinks it is.", 70: "It is right more often than not.", 50: "It hasn’t the faintest idea.",
          12: "It is nearly always wrong, so it is very useful indeed.", None: "It says that every day."}

RIGHT = {True: ["You said that it would be wet, and it was. Eleven people had taken an umbrella, and have all told you.", "It rained, just as you said it would. You aren’t supposed to look pleased.", "You said wet. It was wet. The ducks send their regards."],
         False: ["You said that it would be dry, and it was. The whole village had its washing out, on your say-so.", "It was dry, as you said. Somebody has painted a gate.", "You said dry, and dry it was. There was a picnic."]}
WRONG = {True: ["You said that it would be dry. The washing has been brought in, and put in again.", "It rained. There was a picnic, and you had been invited to it, and it was as well that you didn’t go.", "You said dry. A gate had just been painted, and so has a dog."],
         False: ["You said that it would be wet. Everybody carried an umbrella about all day, in the sunshine, looking at your front door.", "It was dry from end to end. Three people wore wellingtons to a christening.", "You said wet, and it was glorious. Nobody will ever know how nice it was, because they had stayed in."]}
MISSED = "Nobody said what it would do, so it did as it liked."
NEWS = "{you} has been right about the weather {n} days running. People have started asking about other things."
BAD = "{you} said that it would be {said}, and it was {was}. {n} people have been round, with their {things}."


def _nature(village, year):
    """Which sort of sign each of them is, this year."""
    sorts = list(SORTS)
    random.Random(f"forecast {village.seed} {year}").shuffle(sorts)
    return dict(zip(SIGNS, sorts))


def _says(village, year, wet, dice):
    """What they all say, if this is what it's going to do: true for each that says wet."""
    return {sign: True if sort is None else wet == (dice.randrange(100) < sort) for sign, sort in _nature(village, year).items()}


def _is_wet(weather):
    return weather["am"] in WET or weather["pm"] in WET


def _new_book(village, year):
    """The last ten days, in somebody else's handwriting."""
    dice = random.Random(f"forecast {village.seed} {year} before")
    log = []
    while len(log) < KEPT:
        wet = dice.random() < .42
        log.append(dict(says=_says(village, year, wet, dice), wet=wet, said=None))
    return log


def watch(village):
    """Every evening, see what yesterday's signs were worth, and look at the new ones."""
    day, year = village.minute // DAY, village.today().year
    if village.minute % DAY < OPENS or village.signs and village.signs["day"] == day:
        return
    book = village.signs
    if not book:
        book = dict(year=year, log=_new_book(village, year), right=0, wrong=0, run=0, best=0, told=-99, last="")
    elif book["day"] == day - 1:
        book = _settle(village, book)
    else:                                                       # nobody was looking yesterday
        book = dict(book, last="")
    if book["year"] != year:
        book = dict(book, year=year, log=_new_book(village, year))
    dice = random.Random(f"forecast {village.seed} {day}")
    old = max((p for p in village.living() if not (p.guest or p.visiting or p.you)), key=lambda p: (p.age(village.today()), p.id), default=None)
    village.signs = dict(book, day=day, says=_says(village, year, _is_wet(village.tomorrow), dice), said=None, knee=old.first if old else "Somebody")


def _settle(village, book):
    wet, dice = _is_wet(village.weather), random.Random(f"forecast {village.seed} {book['day']} after")
    said = book["said"]
    log = (book["log"] + [dict(says=book["says"], wet=wet, said=said)])[-KEPT:]
    if said is None:
        return dict(book, log=log, last=MISSED if book["right"] + book["wrong"] else "")
    you = resident.you(village) if village.you else None
    good, today = said == wet, village.minute // DAY
    run = book["run"] + 1 if good else 0
    book = dict(book, log=log, run=run, best=max(run, book["best"]), right=book["right"] + good, wrong=book["wrong"] + (not good), last=dice.choice((RIGHT if good else WRONG)[wet]))
    if today - book["told"] >= QUIET and (run == GOOD or not good):
        book["told"] = today
        name = you.name if you else "A visitor"
        text = NEWS.format(you=name, n="seven") if good else BAD.format(you=name, said="wet" if said else "dry", was="wet" if wet else "dry", n=dice.choice(["Four", "Six", "Nine"]), things=dice.choice(["washing", "sandwiches", "good shoes"] if wet else ["umbrellas", "wellingtons", "sun hats"]))
        village.tell(text, "nature", 4, [you] if you else [])
    return book


def is_open(village):
    return bool(village.signs) and village.signs["day"] == village.minute // DAY and village.signs["said"] is None


def say(village, wet):
    """Tell everybody."""
    if type(wet) is not bool:
        raise ValueError("it has to be one or the other")
    if not is_open(village):
        raise ValueError("you have already said, and people have made plans" if village.signs and village.signs["day"] == village.minute // DAY else "there is nothing to go on until six in the evening")
    village.signs["said"] = wet
    return f"You have told everybody that it will be {'wet' if wet else 'dry'} tomorrow. {'Umbrellas are being looked for.' if wet else 'Somebody has gone to get a deckchair.'}"


def page(village):
    book = village.signs
    if not book:
        return dict(up=False)
    today = book["day"] == village.minute // DAY
    rows = []
    for sign, (name, dry, wet) in SIGNS.items():
        rows.append(dict(key=sign, name=name.format(a=book["knee"]), wet=book["says"][sign], text=(wet if book["says"][sign] else dry).format(a=book["knee"]), marks=[day["says"][sign] == day["wet"] for day in book["log"]]))
    return dict(up=True, today=today, open=is_open(village), said=book["said"], rows=rows, was=[day["wet"] for day in book["log"]], yours=[None if day["said"] is None else day["said"] == day["wet"] for day in book["log"]],
                last=book["last"], right=book["right"], wrong=book["wrong"], run=book["run"], best=book["best"], good=GOOD, old=_last_year(village))


def _last_year(village):
    """What each of them was really worth last year, now that it can't do any harm."""
    if village.today().month > 1 or village.date_of(0).year == village.today().year:
        return []
    return [dict(name=SIGNS[sign][0].format(a="A certain person"), text=TRUSTS[sort]) for sign, sort in _nature(village, village.today().year - 1).items()]
