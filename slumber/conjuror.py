"""
The conjuror.

Five tricks, and all of them are real. Nobody is cheating, and nothing is up a sleeve: each of
them works because of the way that numbers are. Somebody in the village will do them to you,
and then they'll tell you how it's done, and then you do it to somebody else.

Two of them are how computers work. The six cards are the number that you thought of, written
in noughts and ones. The one with the turned tile is how a computer knows when a message has
been spoilt on the way, and which bit of it to mend.

The browser never knows the answer to anything. When it's your turn, what the other person is
thinking of is kept here, and all that's sent is what they'd have said out loud.
"""
import random

from . import resident

TOP = 60                       # the biggest number that anybody may think of
CARDS = [[n for n in range(1, TOP + 1) if n >> bit & 1] for bit in range(6)]
SIDE = 5                       # how many tiles each way, before the conjuror puts some more round the edge
RANKS = ["ace", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "jack", "queen", "king"]
SUITS = ["clubs", "diamonds", "hearts", "spades"]          # a card is its suit times thirteen, and then how far up it is

TRICKS = {
    "six": dict(name="The six cards", see="Think of a number from 1 to 60, and don’t tell anybody. Then say whether it’s on each of these six cards.",
                how=["Look at the number in the top left-hand corner of each card. They are 1, 2, 4, 8, 16 and 32.", "Every time that somebody says yes, add on that number. When they’ve been through all six, you’ve got the one that they thought of.",
                     "So if it’s yes to the cards that begin with 2, 8 and 32, they’re thinking of 42.", "It works because there’s only one way to make each number out of those six. It’s how a computer writes numbers down: yes is a one, and no is a nought."],
                do="{who} has thought of a number, and has said yes to the cards with a tick on. What is it?"),
    "piles": dict(name="Three piles", see="Choose one of these cards, and only look at it. Then say which pile it’s in.",
                  how=["Deal 21 cards into three piles of seven, face up, one to each pile in turn. Ask which pile it’s in.", "Pick up the piles, and always put the one that they said between the other two. Deal them out again, one to each pile in turn, and do it all twice more.",
                       "After the third time you’ve picked them up, their card is the eleventh, and there are ten on each side of it. Turn over ten, and then stop, and look as if you’re thinking.", "Each time, putting it in the middle squeezes their card nearer to the centre of the pack. After three goes, there’s only one place left where it could be."],
                  do="{who} has chosen a card. Ask which pile it’s in, pick them up in the right order, and do that three times. Then find it."),
    "nines": dict(name="The missing figure", see="You need a pencil for this one. Write down a number with four figures, and they can’t all be the same. Mix them up to make another number, and take the smaller one from the bigger one. Now cross out one figure of the answer, but not a nought. What figures are left?",
                  how=["Add up the figures that they tell you.", "Whatever you’d have to add to get to the next number in the nine times table is the one that they crossed out. If they say 3, 7 and 5, that’s 15, and the next is 18, so it was a 3.", "If it’s in the nine times table already, then it was a 9.",
                       "When you mix up the figures of a number, and take one from the other, what’s left can always be divided by nine. And the figures of anything that can be divided by nine add up to something else that can."],
                  do="{who} has done the sum, and crossed out one figure. These are the ones that are left, and they aren’t in any order. Which one is missing?"),
    "five": dict(name="The fifth card", see="Choose any five cards from the whole pack. {friend} will look at them, and show me four, one at a time, without saying a word. And I’ll tell you what the other one is.",
                 how=["This needs two of you, and you both have to know it. With five cards and four suits, there must be two of the same suit. One of those is hidden, and the other is the first to be shown. So that’s the suit.", "Now for the number. Count upwards from the first card, going round from king to ace. The card that’s hidden has to be from one to six further on. If it isn’t, hide the other one of the two instead, and it will be.",
                      "The three cards that are left say how many. Call them low, middle and high. (If two of them have the same number, then clubs are lowest, then diamonds, hearts and spades.) Then the order that you show them in is the number.", "Low, middle, high: 1\nLow, high, middle: 2\nMiddle, low, high: 3\nMiddle, high, low: 4\nHigh, low, middle: 5\nHigh, middle, low: 6",
                      "So if you’re shown the nine of hearts, and then the two, the king and the five, that’s low, high, middle, which is 2. Two more than nine is the jack of hearts."],
                 do="{who} has chosen five cards, and {friend}, who knows how it’s done, has shown you these four, in this order. What’s the fifth?"),
    "tiles": dict(name="The turned tile", see="Each tile is dark on one side and light on the other. Turn over as many as you like, so that they’re in a proper muddle. I’ll put some more round the edge, to make it harder. Then I’ll look away, and you turn over one.",
                  how=["The extra ones aren’t to make it harder. When you put them down, you make sure that every row has an even number of dark tiles in it, and every column does too. None at all counts as even.", "When one tile has been turned over, there’s one row with an odd number, and one column with an odd number. It’s the tile where they cross.",
                       "It works on the ones that you put down yourself, as well.", "Computers do this all day long. They send a few extra noughts and ones along with every message, and if one of them gets turned over on the way, the computer at the other end can find it, and turn it back."],
                  do="You put down the ones round the edge, so that every row and every column had an even number of dark tiles. Then you looked away, and {who} turned one over. Which was it?"),
}
RIGHT = ["{who} says nothing at all for quite a long time.", "“How?” says {who}. “No. How?”", "{who} looks under the table, and then behind you.", "{who} has asked you to do it again, slowly, and is watching your sleeves.", "“You’ve seen it in my glasses,” says {who}, who isn’t wearing any."]
WRONG = ["{who} is very nice about it.", "“Nearly,” says {who}, which isn’t true.", "{who} says that it was very good, all the same, and has another biscuit.", "“Was it meant to do that?” says {who}."]


# -- how they're done ------------------------------------------------------------------------
def add_up(said):
    """The six cards. Give it six yeses and noes."""
    number = sum(1 << bit for bit, yes in enumerate(said) if yes)
    if not 1 <= number <= TOP:
        raise ValueError("there’s no such number. Have another look, and mind the ones at the bottom")
    return number


def deal(pack):
    return [pack[n::3] for n in range(3)]


def pick_up(piles, middle):
    """The one that goes in the middle goes in the middle. The others stay in the order that they were in."""
    first, last = [n for n in range(3) if n != middle]
    return piles[first] + piles[middle] + piles[last]


def missing(figures):
    return 9 - sum(figures) % 9


def _low(card):
    return card % 13, card // 13


def arrange(cards):
    """What the friend does: gives the four to show, in order, and then the one to hide."""
    for first in cards:
        for hidden in cards:
            on = (hidden - first) % 13
            if first != hidden and first // 13 == hidden // 13 and 1 <= on <= 6:
                low, middle, high = sorted((card for card in cards if card not in (first, hidden)), key=_low)
                order = [(low, middle, high), (low, high, middle), (middle, low, high), (middle, high, low), (high, low, middle), (high, middle, low)][on - 1]
                return [first, *order], hidden


def work_out(shown):
    """What the conjuror does, who has only seen four of them."""
    first, *others = shown
    order = [sorted(others, key=_low).index(card) for card in others]
    on = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]].index(order) + 1
    return first // 13 * 13 + (first % 13 + on) % 13


def edge(tiles):
    """Put the extra ones round the edge. The tiles are in rows, and 1 is dark."""
    rows = [tiles[n * SIDE:(n + 1) * SIDE] for n in range(SIDE)]
    rows = [row + [sum(row) % 2] for row in rows]
    return [tile for row in rows + [[sum(column) % 2 for column in zip(*rows)]] for tile in row]


def odd_one(tiles):
    """Which one has been turned over, or None if none has, or too many have."""
    wide = SIDE + 1
    rows = [n for n in range(wide) if sum(tiles[n * wide:(n + 1) * wide]) % 2]
    columns = [n for n in range(wide) if sum(tiles[n::wide]) % 2]
    return rows[0] * wide + columns[0] if len(rows) == len(columns) == 1 else None


def called(card):
    return f"the {RANKS[card % 13]} of {SUITS[card // 13]}"


# -- done to you --------------------------------------------------------------------------------
def _whole(told, many, least, most):
    if type(told) is not list or len(told) != many or not all(type(one) is int and least <= one <= most for one in told):
        raise ValueError("that isn’t how it goes")
    return told


def show(village, trick, told):
    """The conjuror does it to you. This is all that they're told, and they aren't told what you were thinking of."""
    if trick == "six":
        return dict(answer=add_up(_whole(told, 6, 0, 1)))
    if trick == "piles":
        # Which pile it was in, each of the times. The pack begins in the same order for everybody on the same day.
        if type(told) is not list or len(told) > 3:
            raise ValueError("that isn’t how it goes")
        pack = _todays_pack(village)
        for pile in _whole(told, len(told), 0, 2):
            pack = pick_up(deal(pack), pile)
        return dict(answer=pack[10]) if len(told) == 3 else dict(piles=deal(pack))
    if trick == "nines":
        if type(told) is not str or not 1 <= len(told) <= 4 or not (told.isascii() and told.isdigit()):
            raise ValueError("just the figures that are left, please, and no more than four of them")
        return dict(answer=missing([int(one) for one in told]))
    if trick == "five":
        if len(set(_whole(told, 5, 0, 51))) < 5:
            raise ValueError("they have to be five different cards")
        shown, hidden = arrange(told)
        return dict(shown=shown, answer=work_out(shown), right=work_out(shown) == hidden)
    if trick == "tiles":
        if type(told) is list and len(told) == SIDE ** 2:
            return dict(tiles=edge(_whole(told, SIDE ** 2, 0, 1)))
        found = odd_one(_whole(told, (SIDE + 1) ** 2, 0, 1))
        if found is None:
            raise ValueError("either you haven’t turned one over, or you’ve turned over more than one")
        return dict(answer=found)
    raise ValueError("nobody has heard of that trick")


def _todays_pack(village):
    return random.Random(f"conjuror {village.seed} {village.minute // 1440}").sample(range(52), 21)


# -- done by you ---------------------------------------------------------------------------------
def _book(village):
    return village.conjuror or dict(learned=[], turns=0, turn=None)


def _company(village):
    """Who does them, and who holds the cards. It's the same two people for as long as they both live here."""
    grown = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    return sorted(grown, key=lambda p: random.Random(f"conjuror {village.seed} {p.id}").random())


def begin(village, trick):
    """Somebody has sat down in front of you, and is thinking of something."""
    if trick not in TRICKS:
        raise ValueError("nobody has heard of that trick")
    book = dict(_book(village))
    book["turns"] += 1
    dice, company = random.Random(f"conjuror {village.seed} turn {book['turns']}"), _company(village)
    turn = dict(trick=trick, who=dice.choice(company[2:] or company).id)
    if trick == "six":
        number = dice.randint(1, TOP)
        turn.update(answer=number, told=[number >> bit & 1 for bit in range(6)])
    elif trick == "piles":
        pack = dice.sample(range(52), 21)
        turn.update(answer=dice.choice(pack), told=pack, times=0)
    elif trick == "nines":
        while True:
            figures = [dice.randint(0, 9) for _ in range(4)]
            mixed = dice.sample(figures, 4)
            one, other = (int("".join(map(str, some))) for some in (figures, mixed))
            left = [int(figure) for figure in str(abs(one - other))]
            if figures[0] and len(left) > 2 and len([figure for figure in left if figure]) > 2:
                break
        gone = dice.choice([figure for figure in left if figure])
        left.remove(gone)
        turn.update(answer=gone, told=dice.sample(left, len(left)))
    elif trick == "five":
        shown, hidden = arrange(dice.sample(range(52), 5))
        turn.update(answer=hidden, told=shown)
    else:
        tiles, turned = edge([dice.randint(0, 1) for _ in range(SIDE ** 2)]), dice.randrange((SIDE + 1) ** 2)
        tiles[turned] ^= 1
        turn.update(answer=turned, told=tiles)
    book["turn"] = turn
    village.conjuror = book


def _turn(village, trick):
    turn = _book(village)["turn"]
    if not turn or turn["trick"] != trick:
        raise ValueError("nobody is thinking of anything")
    return turn


def gather(village, middle):
    """Pick up the piles, with this one in the middle, whether or not it ought to be."""
    turn = _turn(village, "piles")
    if type(middle) is not int or not 0 <= middle <= 2 or turn["times"] > 2:
        raise ValueError("there are only three piles, and you only do it three times")
    turn["told"] = pick_up(deal(turn["told"]), middle)
    turn["times"] += 1


def _named(trick, answer):
    if trick in ("piles", "five"):
        return called(answer)
    return f"the one in row {answer // (SIDE + 1) + 1}, {answer % (SIDE + 1) + 1} along" if trick == "tiles" else str(answer)


def answer(village, trick, said):
    """Say what it was, and look as if you'd known all the time. For the piles, it's how far along the row the card is."""
    turn, most = _turn(village, trick), dict(six=TOP, piles=20, nines=9, five=51, tiles=(SIDE + 1) ** 2 - 1)[trick]
    if type(said) is not int or not 0 <= said <= most:
        raise ValueError("that isn’t one of the things that it could be")
    if trick == "piles":
        if turn["times"] < 3:
            raise ValueError("you haven’t finished with the piles yet")
        said = turn["told"][said]
    book, person = _book(village), village.people.get(turn["who"])
    who = person.first if person else "Somebody"
    won, dice = said == turn["answer"], random.Random(f"conjuror {village.seed} said {book['turns']}")
    book["turn"] = None
    if not won:
        return dict(won=False, said=f"It wasn’t {_named(trick, said)}. It was {_named(trick, turn['answer'])}. {dice.choice(WRONG).format(who=who)}")
    if trick not in book["learned"]:
        book["learned"] = book["learned"] + [trick]
        if len(book["learned"]) == len(TRICKS):
            me = resident.you(village) if village.you else None
            village.tell(f"{me.name if me else 'A visitor'} did five conjuring tricks in the pub, one after another, and nobody could see how. {who} has gone home to count the spoons.", "village", 5, [p for p in (me, person) if p])
    if person:
        resident.noticed(village, person, 2, "{me} knew what I was thinking, and wouldn’t say how")
    return dict(won=True, said=f"It was {_named(trick, said)}! {dice.choice(RIGHT).format(who=who)}")


def tally(village):
    learned = len(_book(village)["learned"])
    return learned, learned == len(TRICKS)


def page(village):
    book, company = _book(village), _company(village)
    friend, turn = company[min(1, len(company) - 1)].first, book["turn"]
    now = None
    if turn:
        # Everything but the answer. For the piles, they say which one it's in, and then the cards are all face down.
        now = dict(trick=turn["trick"], told=turn["told"], who=village.people[turn["who"]].first if turn["who"] in village.people else "Somebody")
        if turn["trick"] == "piles":
            piles = deal(turn["told"])
            now.update(times=turn["times"], told=None if turn["times"] > 2 else piles, pile=next(n for n in range(3) if turn["answer"] in piles[n]) if turn["times"] < 3 else None)
    return dict(name=company[0].first, person=company[0].id, tricks=[dict(id=key, name=one["name"], see=one["see"].format(friend=friend), how=one["how"], do=one["do"].format(who=now["who"] if now else "Somebody", friend=friend), learned=key in book["learned"]) for key, one in TRICKS.items()],
                cards=CARDS, piles=deal(_todays_pack(village)), side=SIDE, turn=now)
