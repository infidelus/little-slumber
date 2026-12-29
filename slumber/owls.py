"""
Notes in code.

Somebody has been leaving them about the village for ninety years. There are twelve, and each one is hidden in
a different way. Every one that you read tells you a bit more about who it is, and what they do on Thursdays.

The browser is never told what a note says until you have read it. It sends what you make of it, and this says
whether you are right. (Where a note is made of pictures, it does have to be told which picture to draw.)
"""
import random
import string

LETTERS = string.ascii_uppercase
KEYWORD, WORD, SHIFTS, RAILS = "TAWNYOWL", "LANTERN", {1: 3, 2: 11}, 4
SCARF = dict(zip(LETTERS, ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..".split()))

# How you go about it, where it was, what it says, what happens in the village because of it, and what you're told if you ask.
NOTES = [
    ("type", "in a library book, for a bookmark", "THE OWLS MEET ON THURSDAY. BRING A LADDER. TELL NOBODY.", "On Friday morning somebody noticed that the weathercock was straight. It’s been crooked since 1987.",
     ["Try the last word first.", "It’s all there. It’s only back to front."]),
    ("wheel", "under a flowerpot in the churchyard", "THE SCHOOL GATE SQUEAKS. BY FRIDAY IT WILL NOT. SIGNED, AN OWL.", "The school gate doesn’t squeak any more. The children were asked, and it wasn’t them.",
     ["Every letter has been moved along the alphabet by the same amount. Turn the wheel until there’s a word.", "It’s been moved by three."]),
    ("wheel", "in the shop window, between a pram and a piano", "SOMEBODY HAS NOTICED THE GATE. FROM NOW ON, WEAR SOCKS OVER YOUR SHOES.", "Somebody’s cat has come home with a sock. It’s very large, and nobody will say whose it is.",
     ["It’s the wheel again, and further round this time.", "It’s been moved by eleven."]),
    ("letters", "tied to a bell rope", "WHOEVER LEFT THE TRIFLE ON THE BENCH, THAT WAS KIND, BUT IT RAINED.", "Somebody washed the bowl, and left it on the right doorstep.", []),
    ("letters", "in chalk, on the wall behind the pub", "NEW PAINT FOR THE BUS STOP. NOT GREEN AGAIN.", "The bus stop is blue. The parish council has congratulated itself.", []),
    ("rails", "on the back of a bus ticket", "THE BAKER HAS A BAD BACK. FOUR OF US WILL SHIFT THE FLOUR BEFORE ANYBODY WAKES.", "Eleven sacks of flour got themselves upstairs in the night. There was one floury footprint, and it had a sock on.",
     ["It’s been written up and down in a zigzag, and then copied out a row at a time. Try a different number of rows.", "There are four rows."]),
    ("type", "on the floor of the shop: somebody’s shopping list", "UNDER THE SINK.", "There’s a scarf under the sink in the village hall. It’s got a very funny pattern.",
     ["It’s an odd sort of list. Never mind what the things are. Look at how they begin.", "Take the first letter of everything, from the top."]),
    ("letters", "under the sink in the hall, in knitting", "THE SECRET WORD IS LANTERN. NOW UNPICK THIS.", "You unpicked it. It’s made two pairs of socks.", []),
    ("letters", "inside the case of the church clock", "WE HAVE DONE THIS FOR NINETY YEARS AND NOBODY HAS EVER SAID THANK YOU, WHICH IS HOW WE KNOW THAT WE ARE DOING IT PROPERLY.", "Somebody has chalked THANK YOU on the wall behind the pub. In the morning there was a small tick next to it.", []),
    ("type", "in your own coat pocket", "WE KNOW THAT YOU HAVE NOTICED US. TELL NOBODY. BRING SOCKS.", "You hadn’t told anybody. You have now found out how hard it is to buy one large sock.",
     ["They think that you’ve kept the others. The first number says which note, and the second says which word in it.", "The first one is 9.1. That’s the ninth note, and the first word in it, so it’s WE."]),
    ("key", "under your plate at the pub", "YOU HAVE READ ALL OF OUR NOTES, WHICH IS RUDE. YOU HAVE ALSO NOT TOLD ANYBODY, WHICH IS NOT. COME TO THE BELL TOWER AND KNOCK LIKE AN OWL.", "You knocked like an owl. A real one answered, and then somebody coughed.",
     ["It wants a word. You’ve been told one, and you had to unpick it.", "The word’s LANTERN."]),
    ("letters", "under the door of the bell tower", "THERE WERE EIGHT OF US AND NOW THERE ARE NINE. THERE IS NO BADGE, AND THERE ARE NO MEETINGS ABOUT THE MEETINGS. IF SOMETHING IS BROKEN, MEND IT, AND IF ANYBODY ASKS, YOU WERE IN BED.",
     "You’re an owl now. You recognised all eight of them, and you’ve promised not to say.", []),
]
NAMES = ["The bookmark", "The flowerpot", "The card in the window", "The bell rope", "The chalk", "The bus ticket", "The shopping list", "The scarf", "The church clock", "Your own pocket", "The pub", "The bell tower"]
ABOUT = ["It looks like a language that nobody would want to speak.", "Every letter’s been moved along. There’s a wheel for it, with two alphabets on.", "It’s been pinned up in front of everybody, so that nobody will look.", "This one was held up to a mirror: A is Z, B is Y, and so on, all the way through.",
         "There’s a chart that goes with it, but it’s been out in the rain. You can work out the rest.", "The letters are the right ones. They’re only in the wrong order.", "It’s probably only a shopping list.", "Every letter is a few stitches. A plain one is a dot, and a long one is a dash.",
         "Every letter stands for a different one, and there isn’t a chart. Short words are a good place to start, and so is whatever there’s most of.", "It’s nothing but numbers.", "This is the clever one. Every letter’s been moved, and never by the same amount twice running.", "There isn’t a chart, and there isn’t a word. There’s only you."]
SHOPPING = ["Umbrella", "Nutmeg", "Dripping", "Eggs", "Radishes", "Tea bags", "Haddock", "Elastic", "Sugar", "Ink", "Needles", "Kippers"]
PAGES = ["9.1", "9.19", "9.20", "9.14", "9.2", "3.3", "6.9", "1.9", "1.10", "1.6", "3.10"]


def _only(text):
    return "".join(c for c in text.upper() if c in LETTERS)


def _swap(text, code):
    return "".join(code.get(c, c) for c in text)


def shift(text, by):
    return _swap(text, {c: LETTERS[(i + by) % 26] for i, c in enumerate(LETTERS)})


def with_word(text, word, way=1):
    found, at = [], 0
    for c in text:
        if c in LETTERS:
            c, at = LETTERS[(LETTERS.index(c) + way * LETTERS.index(word[at % len(word)])) % 26], at + 1
        found.append(c)
    return "".join(found)


def zigzag(text, rows):
    """Written up and down, and then read off a row at a time."""
    way = [min(i % (2 * rows - 2), 2 * rows - 2 - i % (2 * rows - 2)) for i in range(len(text))]
    return "".join(text[i] for r in range(rows) for i in range(len(text)) if way[i] == r)


def _code(village, n):
    """For the ones with a different letter for every letter: what each of them has become."""
    if n == 3:
        return dict(zip(LETTERS, reversed(LETTERS)))
    if n == 8:
        first = "".join(dict.fromkeys(KEYWORD))
        return dict(zip(LETTERS, first + "".join(c for c in LETTERS if c not in first)))
    dice, mixed = random.Random(f"owls {village.seed} {n}"), list(LETTERS)
    while any(a == b for a, b in zip(LETTERS, mixed)):
        dice.shuffle(mixed)
    return dict(zip(LETTERS, mixed))


def coded(village, n):
    kind, _, plain = NOTES[n][:3]
    if n == 0:
        return plain[::-1]
    if kind == "wheel":
        return shift(plain, SHIFTS[n])
    if kind == "rails":
        return zigzag(_only(plain), RAILS)
    if kind == "key":
        return with_word(plain, WORD)
    if n == 6:
        return SHOPPING
    if n == 9:
        return PAGES
    return _swap(plain, _code(village, n))


def _book(village):
    return dict(dict(read=[], maps={}, asked={}, star=False), **(village.owls or {}))


def _at(book, n):
    """The one that you're on is the first that you haven't read. The next isn't found until you have."""
    if type(n) is not int or n != len(book["read"]) or n >= len(NOTES):
        raise ValueError("that isn’t the one that you’re on")
    return NOTES[n]


def keep(village, n, letters):
    """What you've put in so far, so that it's still there tomorrow."""
    book = _book(village)
    if _at(book, n)[0] != "letters":
        raise ValueError("this one doesn’t work like that")
    if type(letters) is not dict or len(letters) > 26 or any(type(k) is not str or type(w) is not str or len(k) != 1 or len(w) != 1 or k not in LETTERS or w not in LETTERS for k, w in letters.items()) or len(set(letters.values())) != len(letters):
        raise ValueError("those aren’t letters")
    book["maps"] = {str(n): dict(letters)}
    village.owls = book


def read(village, n, text):
    """What you think it says."""
    book = _book(village)
    kind, _, plain, after, _ = _at(book, n)
    if type(text) is not str or len(text) > 600:
        raise ValueError("that’s more than anybody could get on a note")
    said, real = _only(text), _only(plain)
    if not said:
        raise ValueError("you haven’t put anything")
    if said != real:
        if kind == "letters" and len(said) == len(real):
            wrong = len({b for a, b in zip(said, real) if a != b})
            raise ValueError("it nearly makes sense. One of the letters is wrong" if wrong == 1 else f"it doesn’t make sense yet. {'A few' if wrong < 5 else 'Quite a lot'} of the letters are wrong")
        raise ValueError("it doesn’t make sense yet" if kind != "type" else "that isn’t what it says")
    book.update(read=book["read"] + [village.minute], maps={})
    if len(book["read"]) == len(NOTES):
        book["star"] = True
        for p in village.living():
            p.mood += 3
        village.tell("Somebody has mended the bench, the bus shelter, the hall tap and the vicar’s bicycle, all in one night. Nobody saw anything, except for an owl.", "village", 5, [])
    village.owls = book
    return after


def ask(village, n):
    """A bit of help. For most of them it's something to think about. For the others it's a letter."""
    book = _book(village)
    kind, _, plain, _, hints = _at(book, n)
    asked = book["asked"].get(str(n), 0)
    if kind == "letters":
        code, letters = _code(village, n), dict(book["maps"].get(str(n), {}))
        real = _only(plain)
        need = sorted((c for c in set(real) if letters.get(code[c]) != c), key=lambda c: (-real.count(c), c))
        if not need:
            raise ValueError("you’ve got all of them. Read it again")
        letters = {k: w for k, w in letters.items() if w != need[0]}
        letters[code[need[0]]] = need[0]
        book["maps"] = {str(n): letters}
        said = f"One of them is {need[0]}. It’s been put in for you."
    else:
        said = hints[min(asked, len(hints) - 1)]
    book["asked"] = dict(book["asked"], **{str(n): asked + 1})
    village.owls = book
    return said


def tally(village):
    book = _book(village)
    return len(book["read"]), book["star"]


def page(village):
    book = _book(village)
    n = len(book["read"])
    now = None
    if n < len(NOTES):
        kind, where, plain = NOTES[n][:3]
        now = dict(n=n, kind=kind, name=NAMES[n], where=where, about=ABOUT[n], code=coded(village, n), letters=book["maps"].get(str(n), {}), asked=book["asked"].get(str(n), 0))
        if n in (4, 7):
            back = {w: k for k, w in _code(village, n).items()}
            now["signs"] = {c: LETTERS.index(back[c]) for c in sorted(set(_only(now["code"])))}
        if n == 7:
            now["stitches"] = list(SCARF.values())
    return dict(now=now, of=len(NOTES), star=book["star"], read=[dict(name=NAMES[i], where=NOTES[i][1], text=NOTES[i][2], after=NOTES[i][3]) for i in range(n)])
