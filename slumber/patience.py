"""
Patience, with somebody looking over your shoulder.

It is the ordinary sort: seven piles, one card at a time from the pack, and as many
times through it as you like. The village has only one rule of its own, which is that
the pack has been looked at first, so there is always at least one way for it to come out.

A card is a number from 0 to 51, as it is in crib.py. A move is one number too: the card
that is moved, times eight, plus where it goes (0 to 6 is a pile, and 7 is up at the top),
or -1 for turning a card over. The table isn't kept anywhere. It is worked out from the
pack and the moves, so taking a move back is only a matter of forgetting it.

The browser is never told what is face down.
"""
import random

from . import crib, resident

TURN, HOME, STAR, MOST = -1, 7, 3, 3000              # turning one over, up at the top, packs for a gold star, and more moves than anybody needs
LOOKS = 60                                           # how many times somebody will think it through for you

BEGIN = ["{who} has come to stand behind you.", "{who} says that you won’t know they’re there.", "{who} is not going to say anything.", "{who} only came in for some change.", "{who} has pulled up a chair, but only to rest."]
SEEN = ["“I didn’t like to say.”", "“I saw that ages ago.”", "“It’s your game, though.”", "“I’m not saying anything.”", "“Don’t mind me.”", "“You’d have got there.”", "“I was only looking.”"]
LOST_IT = "{who} breathes in. “Ooh. I wouldn’t have done that.” It was all right {n} ago."
SIGH = "{who} can’t see a way, but thinks that it was all right {n} ago."
OUT = ["It’s come out! {who} says that it was the black ones that did it.", "It’s come out! {who} would have done it in fewer, and is being very good about it.", "It’s come out! {who} has gone to tell somebody, and has said “we”.", "It’s come out! {who} says that it never does that for them."]
_NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def _red(card):
    return card // 13 in (1, 2)


def _goes(card, on):
    """Whether one card can go on another, in a pile. Only a king goes where there's nothing."""
    return card % 13 == 12 if on is None else on % 13 == card % 13 + 1 and _red(on) != _red(card)


# -- the table ----------------------------------------------------------------------------------
class Table:
    """What it looks like at the moment. `pack` and `waste` have the next card at the end."""

    def __init__(self, deck):
        deck = list(deck)
        self.down, self.up, self.home, self.waste = [], [], [0, 0, 0, 0], []
        for n in range(7):
            self.down.append([deck.pop() for _ in range(n)])
            self.up.append([deck.pop()])
        self.pack = deck

    def copy(self):
        other = Table.__new__(Table)
        other.down, other.up = [list(p) for p in self.down], [list(p) for p in self.up]
        other.home, other.waste, other.pack = list(self.home), list(self.waste), list(self.pack)
        return other

    def where(self, card):
        """Which pile a card is face up in, and how far along; or (None, 0) if it's the one that was turned over."""
        if self.waste and self.waste[-1] == card:
            return None, 0
        for n, pile in enumerate(self.up):
            if card in pile:
                return n, pile.index(card)
        raise ValueError("you can’t get at that one")

    def may(self, card, to):
        pile, at = self.where(card)
        if to == HOME:
            return (pile is None or at == len(self.up[pile]) - 1) and self.home[card // 13] == card % 13
        return to != pile and _goes(card, self.up[to][-1] if self.up[to] else None)

    def play(self, move):
        """Make a move that has been checked already."""
        if move == TURN:
            if self.pack:
                self.waste.append(self.pack.pop())
            else:
                self.pack, self.waste = self.waste[::-1], []
            return
        card, to = divmod(move, 8)
        pile, at = self.where(card)
        if pile is None:
            moving = [self.waste.pop()]
        else:
            moving, self.up[pile] = self.up[pile][at:], self.up[pile][:at]
            if not self.up[pile] and self.down[pile]:
                self.up[pile].append(self.down[pile].pop())
        if to == HOME:
            self.home[card // 13] += 1
        else:
            self.up[to] += moving

    @property
    def won(self):
        return sum(self.home) == 52

    @property
    def certain(self):
        """With nothing face down, it can only come out."""
        return not any(self.down) and not self.won


def table(game):
    now = Table(game["deck"])
    for move in game["moves"]:
        now.play(move)
    return now


# -- thinking it through --------------------------------------------------------------------------
def _choices(t, rest):
    """What is worth doing, as (how much, move). Any card in the pack can be got at, so where it has been turned to doesn't matter."""
    tops = [pile[-1] if pile else None for pile in t.up]
    kings = any(c % 13 == 12 for c in rest) or any(t.up[n] and t.up[n][0] % 13 == 12 and t.down[n] for n in range(7))
    found = []
    for card in [c for c in tops if c is not None] + rest:
        rank, suit = card % 13, card // 13
        if t.home[suit] == rank:
            others = [t.home[s] for s in ((0, 3) if _red(card) else (1, 2))]
            if rank < 2 or min(others) >= rank - 1:
                return [(1, card * 8 + HOME)]                    # nothing could ever want it for anything else
            found.append((3, card * 8 + HOME))
    empty = next((n for n in range(7) if not t.up[n]), None)
    for n in range(7):
        if not t.up[n]:
            continue
        for at, card in enumerate(t.up[n]):
            if at and t.home[t.up[n][at - 1] // 13] != t.up[n][at - 1] % 13:
                continue                                         # only worth splitting a pile if what is under it can go up
            if not at and not t.down[n] and (card % 13 == 12 or not kings):
                continue
            for to in range(7):
                if to != n and (t.up[to] and _goes(card, tops[to]) or to == empty and card % 13 == 12):
                    found.append((3 if at else 12 + 2 * len(t.down[n]), card * 8 + to))
    for card in rest:
        for to in range(7):
            if t.up[to] and _goes(card, tops[to]) or to == empty and card % 13 == 12:
                found.append((4, card * 8 + to))
    return found


def _think(t, dice):
    """Play it to the end, without counting the turning over. Gives the moves back if it comes out."""
    t, rest, line = t.copy(), sorted(t.pack + t.waste), []
    while not t.won:
        found = _choices(t, rest)
        if not found or len(line) > 160:
            return None
        move = found[0][1] if len(found) == 1 else dice.choices([m for _, m in found], [w for w, _ in found])[0]
        card = move // 8
        if card in rest:
            rest.remove(card)
            t.waste.append(card)                                 # as if it had just been turned over
        t.play(move)
        line.append(move)
    return line


def solve(t, dice, looks=LOOKS):
    for _ in range(looks):
        line = _think(t, dice)
        if line is not None:
            return line
    return None


# -- playing it ---------------------------------------------------------------------------------
def name(card):
    return f"{crib.RANKS[card % 13]} of {crib.SUITS[card // 13]}"


def _several(n):
    return "one move" if n == 1 else f"{_NUMBERS[n] if n < len(_NUMBERS) else n} moves"


def current(village):
    game = (village.patience or {}).get("game")
    return game if game and not game["done"] else None


def _playing(village):
    game = current(village)
    if not game:
        raise ValueError("there aren’t any cards on the table")
    return game


def start(village):
    """Deal. You can have a new one whenever you like, and nobody counts the ones that you gave up on."""
    book = village.patience or dict(number=0, won=0, game=None)
    number = book["number"] + 1
    dice = random.Random(f"patience {village.seed} {number}")
    who = dice.choice([p for p in village.living() if village.is_adult(p) and not p.guest and not p.you and not p.visiting])
    while True:
        deck = list(range(52))
        dice.shuffle(deck)
        line = solve(Table(deck), dice, 20)
        if line is not None:
            break
    village.patience = dict(book, number=number, game=dict(number=number, who=who.first, deck=deck, moves=[], way=line, done=False, helped=0))
    return dice.choice(BEGIN).format(who=who.first)


def _finished(village, game):
    book = village.patience
    game["done"], book["won"] = True, book["won"] + 1
    if book["won"] == STAR:
        me = resident.you(village) if village.you else None
        village.tell(f"{me.name if me else 'Somebody'} has had the patience come out {_NUMBERS[STAR]} times, and has been asked not to go on about it.", "village", 3, [me] if me else [])
    return random.Random(f"out {village.seed} {game['number']}").choice(OUT).format(who=game["who"])


def turn(village):
    game = _playing(village)
    now = table(game)
    if not now.pack and not now.waste:
        raise ValueError("there’s nothing left in the pack")
    if len(game["moves"]) >= MOST:
        raise ValueError("the cards have had enough, and need to be put away or dealt again")
    game["moves"].append(TURN)
    return ""


def move(village, card, to):
    game = _playing(village)
    if type(card) is not int or not 0 <= card < 52 or type(to) is not int or not 0 <= to <= HOME:
        raise ValueError("that isn’t one of the cards")
    now = table(game)
    if not now.may(card, to):
        raise ValueError("that won’t go there")
    if len(game["moves"]) >= MOST:
        raise ValueError("the cards have had enough, and need to be put away or dealt again")
    game["moves"].append(card * 8 + to)
    now.play(card * 8 + to)
    return _finished(village, game) if now.won else ""


def _all_right(game):
    """How many of your moves were still on the way to its coming out, not counting the turning over, and how many there have been."""
    mine = [m for m in game["moves"] if m != TURN]
    same = 0
    while same < len(mine) and mine[same] == game["way"][same]:
        same += 1
    return same, len(mine)


def _to_take_back(game):
    """How many moves to take back, to get to where it was last known to be all right."""
    same, seen = _all_right(game)[0], 0
    for n, one in enumerate(game["moves"]):
        if one != TURN:
            seen += 1
            if seen > same:
                return len(game["moves"]) - n
    return 0


def _look_back(game, same, dice):
    """It won't come out from here, as far as they can see. Find the last place that it would have done."""
    before, now = [], Table(game["deck"])                        # how the table was before each of your moves
    for one in game["moves"]:
        if one != TURN:
            before.append(now.copy())
        now.play(one)
    mine = [m for m in game["moves"] if m != TURN]
    for n in range(len(mine) - 1, same, -1):
        line = solve(before[n], dice, 25)
        if line is not None:
            game["way"] = mine[:n] + line
            return


def ask(village):
    """What would you do? They have been waiting to be asked."""
    game = _playing(village)
    now, who = table(game), game["who"]
    dice = random.Random(f"asked {village.seed} {game['number']} {len(game['moves'])}")
    same, mine = _all_right(game)
    game["helped"] += 1
    if same < mine:
        line = solve(now, dice)
        if line is None:
            _look_back(game, same, dice)
            back = _to_take_back(game)
            return dict(said=dice.choice([LOST_IT, SIGH]).format(who=who, n=_several(back)), back=back)
        game["way"] = [m for m in game["moves"] if m != TURN] + line
    card, to = divmod(game["way"][mine], 8)
    try:
        now.where(card)
    except ValueError:
        return dict(said=f"“Keep turning them over,” says {who}. “There’s one in there that you want.”", card=None, to=None)
    if to == HOME:
        what = f"“The {name(card)} can go up,”"
    elif now.up[to]:
        what = f"“The {name(card)} goes on the {name(now.up[to][-1])},”"
    else:
        what = f"“The {name(card)} could have that space,”"
    return dict(said=f"{what} says {who}. {dice.choice(SEEN)}", card=card, to=to)


def back(village, all_right=False):
    game = _playing(village)
    if not game["moves"]:
        raise ValueError("there’s nothing to take back")
    n = _to_take_back(game) if all_right else 1
    if n:
        del game["moves"][-n:]
    return ""


def finish(village):
    """Everything is face up, so somebody may as well put them away. Gives back what it looks like on the way."""
    game = _playing(village)
    now, seen = table(game), []
    if not now.certain:
        raise ValueError("there are still some that nobody has seen")
    while not now.won:
        card = next((c for c in [p[-1] for p in now.up if p] + now.waste[-1:] if now.home[c // 13] == c % 13), None)
        one = TURN if card is None else card * 8 + HOME
        now.play(one)
        game["moves"].append(one)
        if card is not None:
            seen.append(_looks(now))
    return _finished(village, game), seen


def tally(village):
    won = village.patience["won"] if village.patience else 0
    return won, won >= STAR


# -- what the browser is told -------------------------------------------------------------------
def _looks(now):
    return dict(pack=len(now.pack), waste=now.waste[-3:], under=len(now.waste), home=now.home, down=[len(p) for p in now.down], up=now.up)


def _places(now):
    """Everywhere that each card could sensibly go. One empty space is as good as another."""
    found = {}
    for card in [c for pile in now.up for c in pile] + now.waste[-1:]:
        pile, at = now.where(card)
        places, space = [HOME] if now.may(card, HOME) else [], False
        for to in range(7):
            if not now.may(card, to) or not now.up[to] and (space or pile is not None and not at and not now.down[pile]):
                continue
            space = space or not now.up[to]
            places.append(to)
        found[str(card)] = places
    return found


def page(village):
    book = village.patience or dict(won=0, game=None)
    game = book["game"]
    if not game:
        return dict(won=book["won"], star=book["won"] >= STAR, need=STAR, game=None)
    now = table(game)
    return dict(won=book["won"], star=book["won"] >= STAR, need=STAR,
                game=dict(_looks(now), who=game["who"], done=game["done"], places={} if game["done"] else _places(now), certain=now.certain, moves=len(game["moves"])))
