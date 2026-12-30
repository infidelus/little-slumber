"""What you have left half done.

Most things here will wait for you, and there are a lot of them, so this is where the noticeboard finds out which. It only
looks. Something counts if you have started it, and it can still be finished: not the shop's queue from yesterday, or a game
against somebody who isn't here any more.
"""

from . import introduce, labels, thoughts, topiary, draughts, surprise, gobetween, lostproperty, lardycake, ferry, tangram, auction, adventure, batting, bingo, bowls, clocks, company, crossword, dresser, exchange, fences, flags, foxgeese, ghostwalk, golf, milk, passage, patience, pulpit, quilt, marbles, owls, library, schoolphoto, ancestors, barndance, locks, sampler, swaps, window, words

DAY = 1440


def _against(village, name):
    """A game with somebody, or by yourself, that isn't over."""
    game = (getattr(village, name) or {}).get("game")
    if not game or game.get("done") or game.get("over"):         # the morris board has a word for how it ended, and the rest only say that it did
        return None
    them = village.people.get(game.get("who", ""))
    if game.get("who") in village.people and not them.alive:
        return None
    return them.first if them else "nobody"


def _game(name, what):
    def look(village):
        who = _against(village, name)
        return "" if who is None else f"{what} is still going on" + (f", against {who}." if who != "nobody" else ".")
    return look


def _guessing(village):
    game = (village.guessing or {}).get("game")
    return f"You’re half way through a game with {game['first']}." if game and not game["done"] else ""


def _crossword(village):
    puzzle = village.crossword
    if not puzzle or puzzle["done"] or puzzle["week"] != crossword._week(village):
        return ""
    empty = len(crossword._answers(puzzle)) - sum(letter != "." for letter in puzzle["letters"])
    return "" if empty == len(crossword._answers(puzzle)) else f"There {'is one square' if empty == 1 else f'are {empty} squares'} still empty." if empty else "It’s full, but it isn’t right."


def _knitting(village):
    now = village.needles
    return "It’s still on the needles." if now and not now["done"] and set(now["grid"]) != {"0"} else ""


def _railway(village):
    now = village.trains
    return "The train is only half made up." if now and not now["done"] and now["moves"] else ""


def _window(village):
    now = (village.window or {}).get("now")
    empty = now["glass"].count(0) if now and not now["day"] else 0
    return ("There is one pane to go." if empty == 1 else f"There are {empty} panes to go.") if empty else "It’s full, but it isn’t right." if now and not now["day"] else ""


def _flags(village):
    now = (village.flags or {}).get("now")
    return "They’re still waving, and you haven’t said what it means." if now and not now["day"] else ""


def _exchange(village):
    book = village.exchange
    if not book or book["day"] != (village.minute - exchange.MORNING) // DAY or not book["calls"] or not any(call["tries"] for call in book["calls"]):
        return ""
    left = len(book["calls"]) - exchange._at(book)
    return f"There {'is one more caller' if left == 1 else f'are {left} more callers'} to put through." if left else ""


def _marking(village):
    books = (village.marking or {}).get("books", [])
    left = sum(not one["marked"] for one in books)
    return f"You’ve marked {len(books) - left}, and there {'is' if left == 1 else 'are'} {left} to go." if 0 < left < len(books) else ""


def _counter(village):
    shop = village.counter
    if not shop or shop["day"] != village.minute // DAY or not (shop["at"] or shop["queue"] and shop["queue"][0]["tries"]):
        return ""
    left = len(shop["queue"]) - shop["at"]
    return f"There {'is one person' if left == 1 else f'are {left} people'} still in the queue." if left else ""


def _milk(village):
    book = village.milk
    tried = [n for n in range(len(milk.ROUNDS)) if book and book["code"].get(str(n)) and str(n) not in book["done"]]
    return f"You haven’t got the round called “{milk.ROUNDS[tried[0]]['name']}” to work yet." if tried else ""


def _company(village):
    game = company.current(village)
    return f"{village.people[game['who']].first} is sitting in your front room." if game and not game["over"] else ""


def _batting(village):
    game = batting.current(village)
    return f"You want {game['need'] - game['runs']} more to win, and {village.people[game['bowlers'][game['n'] // batting.OVER]].first} has the ball." if game else ""


def _pulpit(village):
    book = pulpit.current(village)
    left = pulpit.GOES - len(book["goes"]) if book else 0
    return f"The vicar is still a word short, and you have {left} go{'' if left == 1 else 'es'} left." if book else ""


def _dresser(village):
    game = dresser.current(village)
    return f"You have found {('none', 'one', 'two', 'three', 'four')[len(game['found'])]} of the five things on {game['whose']}’s dresser." if game else ""


def _patience(village):
    game = patience.current(village)
    if not game:
        return ""
    up = sum(patience.table(game).home)
    return f"Your game of patience is still on the table, with {up or 'none'} of the fifty-two up at the top."


def _golf(village):
    game = golf.current(village)
    return f"You’re on hole {len(game['mine']) + 1} at the crazy golf, and {game['who']} is waiting." if game else ""


def _barndance(village):
    game = barndance.current(village)
    if not game or not village.barndance["calls"] or barndance.finished(*game):
        return ""
    return "There are eight people standing in a barn, waiting for you to call something."


def _thoughts(village):
    game = thoughts._book(village)["game"]
    return f"There are six people on the churchyard wall, and you know what {words.NUMBERS[len(game['right'])]} of them {'is' if len(game['right']) == 1 else 'are'} thinking." if game and not game["over"] else None


def _cats(village):
    cat = labels.news(village)
    return f"Somebody has written on the label that you tied to {cat['name']}." if cat else None


def _topiary(village):
    leaves = sum(bin(int(row, 16)).count("1") for row in village.topiary["rows"]) if village.topiary else 0
    return "You’ve started on the hedge, and nobody has said what it is yet." if 0 < leaves < topiary.WIDE * topiary.HIGH and village.topiary["rows"] not in village.topiary["done"].values() else None


def _draughts(village):
    game = draughts.current(village)
    return None if not game or game["over"] else f"The draughts are still out, and it’s {'somebody’s' if game['who'] == draughts.FRIEND else 'your'} go. The landlord has been dusting round them."


def _surprise(village):
    now = surprise.page(village)["now"]
    return None if not now or now["over"] else f"{now['x']['first']} is having a surprise party, and nobody has been told about it. Not even you, officially."


def _introduce(village):
    now = introduce.page(village)["now"]
    return None if not now or now["over"] else f"{now['a']['first']} and {now['b']['first']} are still on that bench, and neither of them has said anything."


def _gobetween(village):
    now = gobetween.page(village)["now"]
    if not now or now["over"]:
        return None
    return f"{now['a']['first']} and {now['b']['first']} are standing on each side of a hedge, waiting for you to say something."


def _lostproperty(village):
    left = [one for one in lostproperty.page(village)["box"] if not one["done"]]
    if not left:
        return None
    return f"There’s still {left[0]['called']} in the lost property box, and the owner’s about somewhere."


def _lardycake(village):
    now = (village.lardycake or {}).get("now")
    if not now or now["over"] or not now["tries"]:
        return None
    whose = "the lardy cake" if now["cake"] == lardycake.LARDY else f"{now['first']}’s {now['cake']}"
    return f"You’ve still got an apron on. You were finding out what’s in {whose}."


def _ferry(village):
    now = (village.ferry or {}).get("now")
    if not now or now["over"] or not now["trips"]:
        return None
    return f"There are still people waiting for the ferry, on {'both sides' if now['near'] and len(now['near']) < len(ferry.JOBS[now['number']][0].split()) else 'one side'} of the river."


def _tangram(village):
    now = (village.tangram or {}).get("now")
    if not now or now["over"] or [list(piece) for piece in tangram.TRAY] == now["pieces"]:
        return None
    return f"There are bits of broken tile all over the table, from picture {now['number'] + 1}."


def _auction(village):
    now = auction.page(village)["now"]
    if not now or now["over"] or not now["turn"]:
        return None
    return f"You’re still at the auction, and they’ve got as far as {now['thing']['name']}."


def _ghostwalk(village):
    now = (village.ghostwalk or {}).get("now")
    if not now or not 0 < len(now["told"]) < 6:
        return None
    return f"You’ve left a ghost walk standing in the dark at {ghostwalk.page(village)['now']['place']}."


def _bingo(village):
    now = (village.bingo or {}).get("now")
    if not now or not now["n"] or now["stage"] > 2:
        return None
    return f"There’s a game of bingo going on in the hall. The last number was {bingo.page(village)['now']['called'][-1]}."


def _foldedpaper(village):
    now = (village.folded or {}).get("now")
    if not now or not 0 < now["line"] < 8:
        return None
    return f"There are four bits of paper on the table, and only {words.NUMBERS[now['line']]} {'line' if now['line'] == 1 else 'lines'} on each of them."


def _wordsearch(village):
    now = (village.hidden or {}).get("now")
    if not now or not 0 < len(now["found"]) < len(now["words"]):
        return None
    left = len(now["words"]) - len(now["found"])
    return f"There {'is' if left == 1 else 'are'} still {words.NUMBERS[left] if left < 13 else left} to find in the word search."


def _modelvillage(village):
    now = (village.miniature or {}).get("now")
    if not now or not 0 < now["found"] < len(now["wrong"]):
        return None
    return f"You’re {words.NUMBERS[now['found'] + 1]} model villages down, and there’s something wrong with the next one."


def _clocks(village):
    book = village.clocks or {}
    at = book.get("at")
    if at is None or at in book["done"] or not book["boards"].get(str(at)):
        return None
    what = clocks.LEVELS[at]["name"]
    return f"{what} is in bits on the clockmender’s bench, and some of the cogs are on."


def _hideseek(village):
    now = ((village.seek or {}).get("above") or {}).get("now")
    left = len(now["hid"]) - len(now["found"]) if now else 0
    return f"{'Somebody is' if left == 1 else 'There are people'} still hiding, and {'has' if left == 1 else 'they’ve'} got pins and needles." if left else None


def _schoolphoto(village):
    photo = (village.schoolphoto or {}).get("now")
    if not photo or photo["done"]:
        return None
    left = len(photo["kids"]) - len(photo["names"])
    return f"There’s a school photograph from {photo['year']}, and {'you’ve still to say whether that’s everybody' if not left else 'nobody’s written the names on yet'}."


def _owls(village):
    book = village.owls or {}
    n = len(book.get("read", []))
    if not 0 < n < len(owls.NOTES) and not book.get("maps"):
        return None
    return f"There’s a note in code that you haven’t read yet. It was {owls.NOTES[n][1]}."


def _marbles(village):
    book = village.marbles or {}
    at = book.get("at")
    if at is None or at >= len(marbles.LEVELS) or at in book["done"] or not book["boards"].get(str(at), "").strip(marbles.NOTHING):
        return None
    return f"There’s a marble run half built on the back of the hall door. It’s “{marbles.NAMES[at]}”, and nobody can hang their coat up."


def _library(village):
    book = village.library or {}
    halfway = [key for key, mine in book.get("open", {}).items() if mine["page"] and key not in book["finished"]]
    return f"You’re partway through “{library.BOOKS[halfway[-1]]['title']}”, and it’s lying open on its face." if halfway else None


def _ancestors(village):
    book = village.ancestors
    if not book or book["at"] is None or not any(book["put"]) or book["at"] in book["done"]:
        return None
    return f"There’s half a family tree on the vestry table, and {ancestors.WRITERS[book['at']][0]} is waiting for it."


def _roast(village):
    book = village.roast
    if not book or book["at"] is None or not any(book["starts"].values()) or book["at"] in book["done"]:
        return None
    return "Sunday dinner is half planned, and they’re coming at one."


def _locks(village):
    game = locks.current(village)
    if not game or not village.canal["moves"] or locks.finished(game[1]):
        return ""
    left = sum(at != locks.GONE for at in game[1][2])
    return f"There {'is a boat' if left == 1 else f'are {left} boats'} still waiting for you at the locks."


def _sampler(village):
    game = sampler.current(village)
    if not game or 1 not in game[1]:
        return ""
    return f"You’re in the middle of picture {game[0] + 1} on the sampler, and nobody knows what it is yet."


def _quilt(village):
    game = quilt.current(village)
    if not game:
        return ""
    if game["done"]:
        return "You’ve finished a quilt, and nobody has got it yet."
    left = game["now"].count(0)
    return f"There’s a quilt on the frame in the hall, with {left} patch{'' if left == 1 else 'es'} still to go in."


def _bowls(village):
    game = bowls.current(village)
    if not game:
        return ""
    a, b = (sum(end[k] for end in game["card"]) for k in (0, 1))
    return f"You’re playing bowls with {village.people[game['who']].first}, and it’s {a} to you and {b} to them."


def _swaps(village):
    game = swaps.current(village)
    return f"You’re still carrying {game['held'][-1]} about, and looking for somebody to swap with." if game else ""


def _foxgeese(village):
    game = foxgeese.current(village)
    return "" if not game or game["over"] else f"There’s a fox on the board, and {len(game['geese'])} geese, and it’s still {'somebody’s' if game['who'] == foxgeese.FRIEND else 'your'} turn."


def _fences(village):
    game = fences.current(village)
    return "" if not game or game["over"] else f"There’s a hammer where you left it, and {fences.COUNTED[game['plots'].count(fences.NOBODY)]} plots that nobody has got yet."


def _adventure(village):
    game = adventure.current(village)
    return f"You’re still waiting for a bus, on the old computer, with {adventure.score(game)} points out of 100." if game else ""


LOOK = {
    "adventure": _adventure,
    "fences": _fences,
    "foxgeese": _foxgeese,
    "swaps": _swaps,
    "barndance": _barndance,
    "thoughts": _thoughts,
    "cats": _cats,
    "topiary": _topiary,
    "draughts": _draughts,
    "surprise": _surprise,
    "introduce": _introduce,
    "gobetween": _gobetween,
    "lostproperty": _lostproperty,
    "lardycake": _lardycake,
    "ferry": _ferry,
    "tangram": _tangram,
    "auction": _auction,
    "ghostwalk": _ghostwalk,
    "bingo": _bingo,
    "foldedpaper": _foldedpaper,
    "wordsearch": _wordsearch,
    "modelvillage": _modelvillage,
    "clocks": _clocks,
    "hideseek": _hideseek,
    "schoolphoto": _schoolphoto,
    "owls": _owls,
    "marbles": _marbles,
    "library": _library,
    "ancestors": _ancestors,
    "roast": _roast,
    "locks": _locks,
    "sampler": _sampler,
    "quilt": _quilt,
    "bowls": _bowls,
    "golf": _golf,
    "patience": _patience,
    "dresser": _dresser,
    "pulpit": _pulpit,
    "batting": _batting,
    "company": _company,
    "passage": lambda v: f"You’re in {passage.ROOMS[passage.current(v)['room']][0][0].lower() + passage.ROOMS[passage.current(v)['room']][0][1:]}, under the village." if passage.is_waiting(v) else "",
    "skittles": _game("skittles", "Your game"), "morris": _game("morris", "Your game"), "hapenny": _game("hapenny", "Your game"), "dominoes": _game("dominoes", "Your game"), "crib": _game("crib", "Your game"), "darts": _game("darts", "Your game"),
    "guessing": _guessing, "crossword": _crossword, "window": _window, "flags": _flags, "knitting": _knitting, "railway": _railway, "milk": _milk, "exchange": _exchange, "marking": _marking, "counter": _counter,
}


def everything(village):
    """All of it: (which page, how far you had got)."""
    found = [(page, look(village)) for page, look in LOOK.items()]
    return [(page, text) for page, text in found if text]
