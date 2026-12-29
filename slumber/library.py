"""
The library van. It stops here on Wednesdays, and leaves a shelf of books behind it.

They're all in bookshelf.py, and every one of them can be read from end to end, except for the one
with the last page missing. Whoever had it before you has written in the margins, though you aren't
supposed to. Once you've finished a book you can lend it to somebody, and in a day or two they'll
bring it back, and say what they thought of it. That depends on who they are.
"""
import random

from . import resident, words
from .bookshelf import BOOKS

DAY = 1440
KEYS = list(BOOKS)
CHOICE = 6                                      # how many people might like to borrow it, at any one time
SOSO = ["says that it was all right, and that the cover was nice", "got as far as the third page, and then the kettle boiled", "liked the middle", "says that it was a book, there’s no denying it",
        "says that they’ve read worse, and that some of those were longer", "enjoyed it, but would have liked a dog in it", "is keeping an open mind", "says that you can tell it was written by somebody from away"]
MARKERS = ["a bus ticket", "a pressed daisy", "a rasher of bacon", "a playing card, the four of clubs", "a knitting needle", "a receipt for a very small amount of string", "a feather", "a stamp that somebody had thought better of", "a photograph of a sheep",
           "a raffle ticket, number 88", "a long grey hair, tied in a bow", "half a biscuit"]


def _book(village):
    return dict(dict(finished=[], open={}, lent=None, back=[], well=[]), **(village.library or {}))


def _readers(village):
    return [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]


def _check(key):
    if type(key) is not str or key not in BOOKS:
        raise ValueError("there isn’t a book of that name on the shelf")
    return key


def _scribblers(village, key):
    """Who wrote the notes in this one. It's somebody of the right sort, if there's anybody of the right sort."""
    dice, everybody, found, before = random.Random(f"margins {village.seed} {key}"), _readers(village), [], []
    for _, trait, _, reply in BOOKS[key]["notes"]:
        pair = []
        for t in (trait, reply[0] if reply else None):
            able = [p for p in everybody if p.id not in pair]
            who = dice.choice([p for p in able if t in p.traits and p.id not in before] or [p for p in able if t in p.traits] or able) if t and able else None
            pair.append(who.id if who else None)
        before += pair
        found.append(pair)
    return found


def read(village, key):
    """Take one down. The first time, we make a note of who has been writing in it, because they may not live here for ever."""
    book = _book(village)
    if _check(key) not in book["open"]:
        names = [[village.people[i].name if i else "" for i in pair] for pair in _scribblers(village, key)]
        book["open"] = dict(book["open"], **{key: dict(names=names, page=0)})
        village.library = book
    return ""


def turn(village, key, page):
    """You've got to this page. When it's the last one, then you have read it."""
    book = _book(village)
    if _check(key) not in book["open"]:
        raise ValueError("you’ll have to take it off the shelf first")
    if type(page) is not int or not 0 <= page < len(BOOKS[key]["pages"]):
        raise ValueError("there isn’t a page of that number")
    book["open"] = dict(book["open"], **{key: dict(book["open"][key], page=page)})
    first = page == len(BOOKS[key]["pages"]) - 1 and key not in book["finished"]
    if first:
        book["finished"] = book["finished"] + [key]
    village.library = book
    return "That’s all twelve. The driver of the library van says that nobody has ever done that before, and has given you a gold star, out of the box for the under-fives." if first and len(book["finished"]) == len(BOOKS) else ""


def _borrowers(village, key):
    """A few people who'd take it, and it's always possible that one of them will like it."""
    everybody, had = _readers(village), [b["who"] for b in _book(village)["back"] if b["key"] == key]
    dice, able = random.Random(f"lending {village.seed} {key} {len(had)}"), [p for p in everybody if p.id not in had]
    dice.shuffle(able)
    fond = [p for p in able if _score(p, key) > 0]
    chosen = fond[:2] + [p for p in able if p not in fond[:2]][:max(0, CHOICE - len(fond[:2]))]
    dice.shuffle(chosen)
    return chosen


def _score(person, key):
    return sum(t in BOOKS[key]["likes"] for t in person.traits)


def lend(village, key, who):
    book = _book(village)
    if _check(key) not in book["finished"]:
        raise ValueError("you ought to read it yourself first")
    if book["lent"]:
        raise ValueError("you’ve lent one to somebody already, and the van only trusts you with one at a time")
    person = next((p for p in _borrowers(village, key) if type(who) is type(p.id) and p.id == who), None)
    if not person:
        raise ValueError("they’ve got something to read already")
    dice = random.Random(f"loan {village.seed} {key} {person.id}")
    village.library = dict(book, lent=dict(key=key, who=person.id, name=person.name, due=village.minute + dice.randint(18, 50) * 60))
    return f"You’ve lent “{BOOKS[key]['title']}” to {person.name}. They’ve looked at the back, and then at you, and then at the back again."


def watch(village):
    """See whether anybody has finished with one."""
    book = _book(village)
    loan = book["lent"]
    if not loan or village.minute < loan["due"]:
        return
    key, person = loan["key"], village.people.get(loan["who"])
    dice, book["lent"] = random.Random(f"back {village.seed} {key} {loan['who']}"), None
    if not person or not person.alive:
        village.library = dict(book, back=([dict(key=key, who=loan["who"], name=loan["name"], how=1, text="didn’t get to the end of it. Somebody put it back on the shelf for them", left="", t=village.minute)] + book["back"])[:60])
        return
    score, left = _score(person, key), dice.choice(MARKERS)
    how = 2 if score else 0 if dice.random() < .45 else 1
    text = (BOOKS[key]["hated"], dice.choice(SOSO), BOOKS[key]["loved"])[how]
    person.mood += (-2, 2, 9)[how]
    if how == 2 and key not in book["well"]:
        book["well"] = book["well"] + [key]
    village.library = dict(book, back=([dict(key=key, who=person.id, name=person.name, how=how, text=text, left=left, t=village.minute)] + book["back"])[:60])
    you = resident.you(village) if village.you else None
    if you and how != 1:
        village.recall(person, you, 6 if how == 2 else -1, f"{you.first} lent them “{BOOKS[key]['title']}”")
    if how != 1:
        village.tell(f"{person.name} has been reading “{BOOKS[key]['title']}”, and {text}.", "village", 3, [person])


def tally(village):
    """How many you've read, and whether that's all of them. Then how many of them have found somebody to like them, and whether that's all."""
    book = _book(village)
    return len(book["finished"]), len(book["finished"]) == len(BOOKS), len(book["well"]), len(book["well"]) == len(BOOKS)


def shelf(village):
    book, today = _book(village), village.today()
    loan, person = book["lent"], book["lent"] and village.people.get(book["lent"]["who"])
    return dict(books=[dict(key=k, title=b["title"], by=b["by"], kind=b["kind"], about=b["about"], pages=len(b["pages"]), at=book["open"].get(k, {}).get("page", -1), read=k in book["finished"], well=k in book["well"]) for k, b in BOOKS.items()],
                lent=dict(loan, title=BOOKS[loan["key"]]["title"], here=bool(person)) if loan else None, wednesday=today.weekday() == 2, star=tally(village)[1], heart=tally(village)[3],
                back=[dict(b, title=BOOKS[b["key"]]["title"], here=b["who"] in village.people) for b in book["back"][:8]])


def page(village, key=None):
    """The shelf, or one of the books, if you've taken it down."""
    book = _book(village)
    if key not in book["open"]:
        return dict(shelf(village), book=None)
    b, mine = BOOKS[key], book["open"][key]
    notes = [dict(page=p, text=text, name=names[0], reply=dict(text=reply[1], name=names[1]) if reply else None) for (p, _, text, reply), names in zip(b["notes"], mine["names"])]
    return dict(shelf(village), book=dict(key=key, title=b["title"], by=b["by"], kind=b["kind"], pages=[text.split("\n") for text in b["pages"]], notes=notes, at=mine["page"], read=key in book["finished"], left=random.Random(f"left {village.seed} {key}").choice(MARKERS), torn=key == "flowershow",
                                          borrowers=[dict(id=p.id, name=p.name, traits=[words.TRAITS[t] for t in p.traits]) for p in _borrowers(village, key)] if key in book["finished"] and not book["lent"] else []))
