"""
Bingo, at the village hall, on the good chairs.

It's the ordinary sort: ninety numbers, and a ticket with fifteen of them on it, five to a row. The
first to finish a row wins something, then the first to finish two, and then the whole ticket. You
have to shout before the next number comes out, because somebody else might be about to.

A game is all decided when it starts: which order the numbers come in, and who has which ticket. So
only how far it's got needs to be kept.
"""
import random

from . import words

NUMBERS, PLAYERS = 90, 4
STAGES = ["one row", "two rows", "the whole ticket"]
SHOUT = ["Line!", "Two lines!", "House!"]
CALLS = """Kelly’s eye|One little duck|Cup of tea|Knock at the door|Man alive|Half a dozen eggs, one cracked|Lucky for some|Garden gate|Doctor’s orders|Downing Street, and good luck to them
Legs eleven|The bus that never comes|Unlucky for some|Valentine’s Day|Young and keen|Never been kissed|Dancing queen|Coming of age|Goodbye, teens|One score
Key of the door|Two little ducks|The Lord is my shepherd|Two dozen eggs, and one still cracked|Duck and dive|Half a crown|A duck with a crutch|In a state|Rise and shine|Thirty, and it isn’t even dirty
Get up and run|Buckle my shoe|Fish, chips and peas|Ask for more|Jump and jive|Three dozen, and you’ll want a bigger box|More than eleven|Christmas cake, there’s still some left|The steps, and mind the third one|Life begins
Time for fun|Winnie the Pooh|Down on your knees|Droopy drawers|Halfway there|Up to tricks|Four and seven|Four dozen. Who’s eating all these eggs?|Police constable|Half a century, and not out
Tweak of the thumb|Weeks in the year|Stuck in a tree, like the vicar’s kite|Clean the floor|Snakes alive|Was she worth it?|All the varieties|Make them wait|The Brighton line|Grandma’s getting frisky
Baker’s bun|Tickety-boo|Tickle me|Red raw|Old age pension|Clickety-click|Stairway to heaven, and mind that third one, too|Saving grace|Either way up|Three score and ten
Bang on the drum|Six dozen. Put the eggs down|Queen bee|Candy store|Strive and strive|Trombones, and all of them flat|Sunset Strip|Heaven’s gate, and it wants oiling|One more time|Eight and blank
Stop and run|Straight on through|Time for tea|Seven dozen. I’m not saying any more about eggs|Staying alive|Between the sticks|Torquay, in Devon|Two fat marrows|Nearly there|Top of the shop, where they keep the string""".replace("\n", "|").split("|")
BACK = {2: "Quack.", 3: "Two sugars!", 7: "Not for me it isn’t.", 9: "Which doctor?", 11: "(Everybody whistles, apart from {caller}, who can’t.)", 12: "There it goes!", 13: "Ooh.", 16: "That’s what you think.", 21: "I’ve lost mine.", 22: "Quack, quack!", 27: "Quack. Ow.", 30: "It is under the fridge.", 33: "Don’t. I’m starving.",
        39: "WHICH one?", 44: "Speak for yourself.", 45: "Is that all?", 50: "Howzat!", 53: "It’s still up there.", 55: "Sssss.", 56: "Every penny!", 65: "I wish.", 69: "Which way up?", 76: "I heard that.", 83: "Is it? Who’s got the biscuits?", 87: "It rained.", 88: "Wobble, wobble!", 90: "Have you tried asking them for some?"}
PRIZES = [
    ["a tin of peaches with no label, so it might not be", "half a dozen eggs, and one’s cracked", "a bath cube, from the war", "a tea towel of the Isle of Wight", "a candle that smells of soup", "one slipper, and the promise of another", "a jigsaw, with a note about the sky", "some talcum powder that’s been round this hall eleven times"],
    ["a box of biscuits, already opened, out of concern", "a very big onion", "a pair of oven gloves for somebody with three hands", "a garden gnome who’s seen things", "a voucher for a haircut, half used", "a bottle of something blue", "a book called Your Drains and You", "two tickets for tonight"],
    ["the meat hamper, which has met somebody’s dog", "a trolley, with a wheel that wants to go home", "a radio that only gets Belgium", "a week in a caravan, in a different caravan every night", "the big teddy, who has to be carried home past everybody", "a fruit bowl as big as a font. The vicar’s looking into it", "a whole cheese, and somebody to help you with it", "a clock that’s right more often than most"],
]
WRONG = ["It’s a false alarm. Everybody has turned round to look at you, and their chairs all squeaked.", "You haven’t got it. {caller} has checked it twice, very slowly, into the microphone.", "Not yet. {who} said “Shame”, and didn’t mean it."]
QUIET = "Somebody’s having a coughing fit. Wait a moment."


def _book(village):
    return dict(dict(games=0, won=0, houses=0, now=None), **(village.bingo or {}))


def ticket(dice):
    """Three rows of nine, with five numbers in each, and at least one in every column. They go up as they go down."""
    while True:
        rows = [sorted(dice.sample(range(9), 5)) for _ in range(3)]
        if len({c for row in rows for c in row}) == 9:
            break
    out = [[0] * 9 for _ in range(3)]
    for column in range(9):
        there = [r for r in range(3) if column in rows[r]]
        low, high = max(1, column * 10), NUMBERS if column == 8 else column * 10 + 9
        for r, number in zip(there, sorted(dice.sample(range(low, high + 1), len(there)))):
            out[r][column] = number
    return out


def _wants(card, called, stage):
    """How many more it needs, for one row, or two, or all of them."""
    return sum(sorted(sum(1 for n in row if n and n not in called) for row in card)[:stage + 1])


def _deal(village, go):
    """(the order that they come out in, your ticket, and everybody else's)."""
    dice = random.Random(f"bingo {village.seed} {go}")
    return dice.sample(range(1, NUMBERS + 1), NUMBERS), ticket(dice), [ticket(dice) for _ in range(PLAYERS)], [dice.choice(p) for p in PRIZES], dice.sample(range(len(WRONG)), len(WRONG))


def _now(village):
    book = _book(village)
    if not book["now"] or book["now"]["stage"] >= len(STAGES):
        raise ValueError("there isn’t a game going on")
    return book, book["now"]


def _first(village, id):
    return village.people[id].first if id in village.people else "Somebody"


def start(village):
    book, dice = _book(village), random.Random(f"bingo players {village.seed} {_book(village)['games']}")
    people = [p for p in village.living() if not p.you and not p.guest and not p.visiting and p.age(village.today()) >= 18]
    if len(people) <= PLAYERS:
        raise ValueError("there aren’t enough people for a game")
    caller = next((p for p in people if p.job == "vicar"), None) if book["games"] % 2 == 0 else None
    caller = caller or dice.choice(people)
    who = dice.sample([p for p in people if p is not caller], PLAYERS)
    village.bingo = dict(book, games=book["games"] + 1, now=dict(go=book["games"], n=0, stage=0, marks=[], wins=[], wrong=0, caller=caller.id, who=[p.id for p in who]))
    return "Eyes down."


def call(village, seen):
    """The next number, unless somebody shouts first. "seen" is how many you thought there had been, so that pressing it twice doesn't lose you one."""
    book, now = _now(village)
    if type(seen) is not int or seen != now["n"]:
        raise ValueError("that one’s already been called")
    order, _, others, prizes, _ = _deal(village, now["go"])
    stage, called = now["stage"], set(order[:now["n"]])
    for seat, card in enumerate(others):
        if not _wants(card, called, stage):
            return _win(village, book, now, seat, prizes[stage])
    village.bingo = dict(book, now=dict(now, n=now["n"] + 1))
    return ""


def _win(village, book, now, seat, prize):
    """"seat" is None if it's you."""
    stage = now["stage"]
    now = dict(now, stage=stage + 1, wins=now["wins"] + [seat])
    book = dict(book, now=now, won=book["won"] + (seat is None), houses=book["houses"] + (seat is None and stage == 2))
    village.bingo = book
    if seat is None:
        if stage == 2 and book["houses"] == 1:
            village.tell(f"Somebody new has won the bingo, and has gone home with {prize.split(', ')[0]}. There’s been muttering, and it was mostly in the front row.", "village", 3, [])
        return f"“{SHOUT[stage]}” It’s been checked, and you’ve won {prize}."
    who = village.people.get(now["who"][seat])
    if who and stage == 2:
        who.mood += 5
    return f"“{SHOUT[stage]}” That was {_first(village, now['who'][seat])}, who’s won {prize}."


def mark(village, number):
    """Cross one off, or change your mind."""
    book, now = _now(village)
    _, mine, _, _, _ = _deal(village, now["go"])
    if type(number) is not int or number < 1 or not any(number in row for row in mine):
        raise ValueError("that isn’t on your ticket")
    marks = [m for m in now["marks"] if m != number] if number in now["marks"] else sorted(now["marks"] + [number])
    village.bingo = dict(book, now=dict(now, marks=marks))
    return ""


def shout(village):
    book, now = _now(village)
    order, mine, _, prizes, wrong = _deal(village, now["go"])
    if not _wants(mine, set(order[:now["n"]]), now["stage"]):
        return True, _win(village, book, now, None, prizes[now["stage"]])
    village.bingo = dict(book, now=dict(now, wrong=now["wrong"] + 1))
    return False, WRONG[wrong[now["wrong"] % len(wrong)]].format(caller=_first(village, now["caller"]), who=_first(village, now["who"][now["go"] % PLAYERS]))


def tally(village):
    """(how many games you've finished, whether you've ever had a full house). Walking out of one, to start another, counts."""
    book = _book(village)
    return book["games"] - bool(book["now"] and book["now"]["stage"] < len(STAGES)), book["houses"] > 0


def page(village):
    book = _book(village)
    now, out = book["now"], dict(games=tally(village)[0], won=book["won"], houses=book["houses"], now=None)
    if not now:
        return out
    order, mine, others, prizes, _ = _deal(village, now["go"])
    called, over = order[:now["n"]], now["stage"] >= len(STAGES)
    person = lambda id: dict(id=id if id in village.people else None, first=_first(village, id), name=village.people[id].name if id in village.people else "Somebody")
    stage = min(now["stage"], 2)
    out["now"] = dict(go=now["go"], n=now["n"], ticket=mine, marks=now["marks"], stage=now["stage"], over=over, wins=now["wins"], prizes=prizes if over else prizes[:now["stage"] + 1], stages=STAGES, shout=SHOUT[stage], caller=person(now["caller"]), called=called,
                      say=CALLS[called[-1] - 1] if called else "", back=BACK.get(called[-1], "").format(caller=_first(village, now["caller"])) if called else "", who=[dict(person(id), wants=_wants(card, set(called), stage)) for id, card in zip(now["who"], others)])
    return out
