"""
The flick book, which is the bottom corner of an old exercise book.

You draw on one page after another, and then you flick them. All of the drawing is done in
web/flickbook.js, and so are the pages in between, although somebody else will say that they did
them. This keeps your books, and decides what people say when you show them one. They have
really looked: if something jumps, they'll tell you which page it was on.
"""
import random

from . import words
from .villagesign import SPELLING

DAY = 1440
WIDE, HIGH = 900, 600                                    # the size of a page
BOOKS, PAGES, LINES, POINTS, IN_ALL = 6, 24, 60, 200, 6000       # as many as there's room for: books, pages in a book, lines on a page, points in a line, and points in a book
COLOURS, WIDTHS, SPEEDS = 7, 3, (5, 8, 12)
LONGEST = 30                                             # letters in a title
SHORT, PROPER = 3, 12                                    # pages, before it can be flicked, and before there's a gold star for it
FAR = 150                                                # how far something can go from one page to the next, before people notice that it has jumped

SMOOTH = ["“Do it again.”", "“How did you get it to do that?”", "“I’ve seen worse at the pictures.”", "“It went! Did you see it go?”", "“Slower. I want to see how it’s done.”"]
STILL = ["“It’s very good. Is it a photograph?”", "“I expect it’s resting.”", "“I was looking at it the whole time, and I still missed it.”"]
AFTER = {
    "chatty": "They’ve told four people about it, and you haven’t got to the gate yet.", "nosy": "They wanted to know what was on the other pages. It was sums.", "kind": "They said that you should send it to somebody.",
    "grumpy": "They said that it was a waste of a good exercise book, and then they did it twice more.", "shy": "They didn’t say anything else, but they went pink, and smiled at it.", "proud": "They said that they used to do them at school, and that theirs were longer.",
    "dreamy": "They’re still looking at the last page.", "tidy": "They straightened the corners before they gave it back.", "daring": "They did it so fast that it nearly caught fire.", "honest": "They said that they’d have gone on for one more page, themselves.",
    "early": "They said that it would be good for getting children up in the morning.", "nightowl": "They tried it by torchlight, and said that it was better.",
}
THEIRS = ("jump", "marrow", "sun")                       # the ones that other people have done, which are drawn in web/flickbook.js


def _book(village):
    return dict(dict(books=[], next=1, shown=0, stars=0, told=-1), **(village.flicks or {}))


def _hands(village):
    """Whoever does the pages in between, and whoever did the other three. It's the same people all year."""
    dice = random.Random(f"flick books {village.seed} {village.today().year}")
    able = [p for p in village.living() if not p.you and not p.guest and not p.visiting and p.age(village.today()) >= 7]
    young = [p for p in able if not village.is_adult(p)]
    dice.shuffle(able)
    dice.shuffle(young)
    chosen = young[:2] + [p for p in able if p not in young[:2]]
    return chosen[0] if chosen else None, chosen[1:4]


def _title(name):
    if type(name) is not str or len(name) > 200:
        raise ValueError("that won’t go on the front")
    name = " ".join(name.split())
    if len(name) > LONGEST:
        raise ValueError(f"there’s only room for {LONGEST} letters on the front")
    if not all(letter.isalnum() or letter in SPELLING for letter in name):
        raise ValueError("that won’t go on the front")
    return name or "Sums"


def _tidy(pages):
    """Only lines, on paper: nobody is taking a browser's word for it."""
    if type(pages) is not list or not 1 <= len(pages) <= PAGES:
        raise ValueError(f"there are only {PAGES} pages")
    whole, in_all = (lambda n, low, high: type(n) is int and low <= n <= high), 0
    for page in pages:
        if type(page) is not list or len(page) > LINES:
            raise ValueError("there’s no more room on that page")
        for line in page:
            if type(line) is not list or len(line) != 5:
                raise ValueError("that isn’t a line")
            number, thing, colour, width, points = line
            if not (whole(number, 1, 10 ** 7) and whole(thing, 0, 10 ** 7) and whole(colour, 0, COLOURS - 1) and whole(width, 0, WIDTHS - 1)):
                raise ValueError("that isn’t a line")
            if type(points) is not list or len(points) % 2 or not 4 <= len(points) <= POINTS * 2 or not all(whole(n, -2000, 3000) for n in points):
                raise ValueError("that isn’t a line")
            in_all += len(points) // 2
        if len({line[0] for line in page}) != len(page):
            raise ValueError("that isn’t a line")
    if in_all > IN_ALL:
        raise ValueError("the pencil has run out. Take something off one of the pages")
    return pages


def _find(book, number):
    one = next((b for b in book["books"] if type(number) is int and b["n"] == number), None)
    if not one:
        raise ValueError("that one isn’t here")
    return one


def start(village, name, pages=None):
    """A new one. It can be a copy of somebody else's, if you'd like something to start from."""
    book = _book(village)
    if len(book["books"]) >= BOOKS:
        raise ValueError("you’ve used up all of the exercise books. You’ll have to throw one away")
    new = dict(n=book["next"], name=_title(name), speed=1, pages=_tidy([[]] if pages is None else pages))
    village.flicks = dict(book, books=book["books"] + [new], next=book["next"] + 1)
    return new["n"]


def keep(village, number, name, speed, pages):
    book = _book(village)
    _find(book, number)
    if type(speed) is not int or not 0 <= speed < len(SPEEDS):
        raise ValueError("nobody’s thumb goes at that speed")
    new = dict(n=number, name=_title(name), speed=speed, pages=_tidy(pages))
    village.flicks = dict(book, books=[new if b["n"] == number else b for b in book["books"]])
    return ""


def lose(village, number):
    book = _book(village)
    gone = _find(book, number)
    village.flicks = dict(book, books=[b for b in book["books"] if b is not gone])
    return f"“{gone['name']}” has gone on the fire."


def _middle(line):
    xs, ys = line[4][::2], line[4][1::2]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def watch(pages):
    """What anybody would see: how many times something moves, the furthest that anything jumps, and what isn't there any more."""
    moves, furthest, gone = 0, (0, 0), 0
    for number, (before, after) in enumerate(zip(pages, pages[1:]), 1):
        was, now = {line[0]: line for line in before}, {line[0]: line for line in after}
        moves += was != now
        for key in [k for k in was if k in now]:
            (a, b), (c, d) = _middle(was[key]), _middle(now[key])
            furthest = max(furthest, (((a - c) ** 2 + (b - d) ** 2) ** .5, number))
        if not gone and len(before) > 2 and not after:
            gone = number + 1
    return moves, furthest, gone


def show(village, number):
    book = _book(village)
    pages = _find(book, number)["pages"]
    if len(pages) < SHORT:
        raise ValueError(f"it wants {words.NUMBERS[SHORT]} pages at least, or there’s nothing to flick")
    if not any(pages):
        raise ValueError("there’s nothing in it yet")
    dice = random.Random(f"flick book {village.seed} {book['shown']}")
    people = [p for p in village.living() if not p.you and not p.guest and not p.visiting and p.age(village.today()) >= 5]
    if not people:
        raise ValueError("there’s nobody to show it to")
    who, (moves, (far, where), gone) = dice.choice(people), watch(pages)
    if not moves:
        said = dice.choice(STILL)
    elif gone:
        said = f"“It was all going very well, and then there was nothing on page {gone}. Was that sad? I thought it was sad.”"
    elif far > FAR:
        said = f"“Something jumped. It was between page {where} and page {where + 1}. It wants another page or two in there.”"
    elif len(pages) < PROPER:
        said = f"“Is that the end?” They looked on the back. It had {words.NUMBERS[len(pages)]} pages, and they wanted {words.NUMBERS[PROPER]}."
    else:
        said = dice.choice(SMOOTH)
    proper, today = bool(moves) and len(pages) >= PROPER, village.minute // DAY
    after = next((AFTER[t] for t in who.traits if t in AFTER), "") if proper and not gone else ""
    village.flicks = dict(book, shown=book["shown"] + 1, stars=book["stars"] + proper, told=today if proper else book["told"])
    if proper and book["told"] != today:
        who.mood += 4
        if not book["stars"]:
            village.tell(f"Somebody has made a flick book, in the corner of an old exercise book. {who.name} has seen it, and says that it really goes.", "village", 4, [who])
    return dict(id=who.id, name=who.name, text=f"{said} {after}".strip(), star=proper)


def tally(village):
    book = _book(village)
    return book["stars"], book["stars"] > 0


def page(village):
    book, (helper, others) = _book(village), _hands(village)
    return dict(books=book["books"], room=BOOKS - len(book["books"]), stars=book["stars"], helper=dict(id=helper.id, name=helper.name, first=helper.first) if helper else None,
                theirs=[dict(key=key, id=p.id, name=p.name) for key, p in zip(THEIRS, others)], pages=PAGES, lines=LINES, points=POINTS, all=IN_ALL, speeds=SPEEDS, proper=PROPER, short=SHORT, longest=LONGEST)
