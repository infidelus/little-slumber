"""Three overs of cricket: on the green in summer, and in the village hall in winter, with a bucket for a wicket.

You bat. Three people from the village bowl an over each, and they bowl the way that they are. There are so many runs to get,
and if you're out three times, that's the end of it.

There are four strokes, and which is best depends on where the ball pitches and which side of you it's on. The browser only
says which stroke you played, and how many thousandths of a second early or late it was. What came of it is worked out here.
"""

import random

from . import resident

DAY = 1440
OVERS, OVER, LIVES, STAR = 3, 6, 3, 3
STROKES = ["block", "drive", "cut", "pull"]
SIDES = ["off", "straight", "leg"]
WHERE = {"drive": 1, "cut": 0, "pull": 2}                             # which part of the field each stroke goes to
LATEST = 600

# How good an idea each stroke is, for a ball that's full, or a good length, or short. In each: on the off side, straight, and on the leg side.
SUITS = {
    "drive": dict(full=[1, 1, .8], good=[.68, .72, .55], short=[.3, .32, .3]),
    "cut": dict(full=[.45, .1, .05], good=[.78, .3, .05], short=[1, .6, .1]),
    "pull": dict(full=[.1, .25, .5], good=[.15, .45, .78], short=[.4, .95, 1]),
}

# How people bowl: what it looks like, how long it takes to get to you, how often each length and line comes, and how often it turns when it pitches.
WAYS = {
    "quick": ("bowls quick ones, and grunts", 820, (3, 4, 4), (3, 5, 2), 0),
    "neat": ("bowls straight, and never says anything", 1000, (3, 7, 1), (2, 8, 1), .1),
    "wild": ("shuts both eyes and lets go", 950, (5, 2, 5), (4, 3, 4), .1),
    "slow": ("bowls slow ones that turn", 1350, (4, 6, 1), (3, 5, 3), .6),
    "kind": ("bowls underarm, because it’s only a game", 1450, (7, 3, 1), (2, 6, 2), 0),
}

BOWLED = ["Bowled. {b} is trying not to look pleased.", "There’s a noise behind you. You don’t need to look.", "Bowled. The bails haven’t been found yet."]
CAUGHT = ["Up it goes, and down it comes, into the hands of {f}.", "{f} has caught it, and is more surprised than anybody.", "Caught by {f}, with one hand. The other one had a sandwich in it."]
EDGED = ["It came off the edge, and {f} was underneath it.", "A thin one. {f} heard it, and so did the vicar."]
MISSED = ["You missed it. So did everything else.", "Fresh air. {b} says that it was a good shape, though.", "It went past. {b} has put both hands on hips."]
LEFT = ["You let that one go.", "You watch it all the way past. Very wise.", "You leave it alone, and it does the same for you."]
BLOCKED = ["You put the bat in the way.", "Dead. Somebody claps, once.", "Straight down at your feet."]
STOPPED = ["Straight to {f}.", "{f} has stopped it with a shin.", "Well hit, and {f} was standing there."]
RUNS = {1: ["You run one.", "They were slow to pick it up. One."], 2: ["You run two, and have to sit down on the bat.", "Two, and nearly three, and nearly none."],
        4: ["Four! It’s gone through the hedge.", "Four. The ducks have moved up.", "Four! Somebody has thrown it back, eventually."], 6: ["Six! It’s in the allotments.", "Six! It has gone over the pub.", "Six! There was a crash, a long way off."]}
INDOORS = {4: ["Four! It’s hit the back wall.", "Four, off the piano.", "Four! It’s gone in among the chairs."], 6: ["Six! It’s on the stage.", "Six! It’s stuck behind the clock.", "Six, through the serving hatch."]}
WON = ["You’ve got them, with {left} to spare. {b} has shaken your hand and said that it was the light.", "That’s it! You’ve done it, with {left} to spare."]
LOST = ["That’s the end of it. You were {short} short. {b} says that it was closer than it looked.", "You were {short} short. There’ll be a tea, whatever happens."]
NEWS = ["{you} got {n} on the green, when {need} were wanted, and hit {b} for a six that nobody has found.", "{you} batted for three overs, and won with {left} to spare. {b} bowled the last one, and would rather not talk about it."]
NEWS_IN = ["{you} got {n} in the village hall, when {need} were wanted. The bucket has a dent in it.", "There was cricket in the village hall, and {you} won it with {left} to spare. The piano will be looked at."]
MANY = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def outdoors(day):
    return 5 <= day.month <= 9


def _able(village):
    return sorted((p for p in village.living() if 9 <= p.age(village.today()) <= 78 and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)


def way_of(village, person):
    traits = person.traits
    return "kind" if "kind" in traits else "quick" if "daring" in traits else "neat" if "tidy" in traits else "wild" if "dreamy" in traits else "slow" if person.age(village.today()) > 55 else ["quick", "neat", "wild", "slow"][int(person.id[1:]) % 4]


# -- who is bowling, and what they bowl ----------------------------------------------------------
def start(village):
    if current(village):
        raise ValueError("you are at the wicket already")
    book = village.batting or dict(number=0, won=0, lost=0, best=0, told=-99, game=None)
    number = book["number"] + 1
    dice, able = random.Random(f"batting {village.seed} {number}"), _able(village)
    bowlers = dice.sample(able, OVERS)
    rest = [p for p in able if p not in bowlers]
    game = dict(number=number, bowlers=[p.id for p in bowlers], fielders=[p.id for p in dice.sample(rest, min(6, len(rest)))], need=min(28, 13 + 2 * min(book["won"], 7) + dice.randint(0, 2)), n=0, runs=0, out=0, log=[], done=False, won=False, inside=not outdoors(village.today()), said="")
    village.batting = dict(book, number=number, game=game)
    return f"{bowlers[0].first} has the ball."


def current(village):
    """The game that is on, if there is one. Nobody goes home until it's over."""
    game = (village.batting or {}).get("game")
    return game if game and not game["done"] else None


def ball(village, game, n):
    """What comes next: how it's bowled, and where they're all standing. It's the same one however many times you ask."""
    dice = random.Random(f"ball {village.seed} {game['number']} {n}")
    _, takes, lengths, lines, turns = WAYS[way_of(village, village.people[game["bowlers"][n // OVER]])]
    length, line = dice.choices(["full", "good", "short"], lengths)[0], dice.choices([0, 1, 2], lines)[0]
    turn = dice.choice([-1, 1]) if dice.random() < turns else 0
    return dict(length=length, line=line, ends=min(2, max(0, line + turn)), takes=round(takes * dice.uniform(.94, 1.06)))


def field(village, game, over):
    """How many are on each side of you: off, straight and leg. There are always more in one of them, and hardly anybody in another."""
    dice = random.Random(f"field {village.seed} {game['number']} {over}")
    return dice.sample([1, 2, 3], 3)


# -- hitting it --------------------------------------------------------------------------------
def result(b, where, stroke, late, dice):
    """What happens: (how it ends, how many runs). It's all chance and arithmetic, so it can be tried a thousand times over."""
    straight = b["ends"] == 1 and b["length"] != "short"
    if not stroke:
        return ("bowled", 0) if straight else ("left", 0)
    suits = 1 if stroke == "block" else SUITS[stroke][b["length"]][b["ends"]]
    timing = max(0.0, 1 - max(0, abs(late) - 40) / (330 if stroke == "block" else 240))
    if not timing or suits < .2:
        return ("bowled" if straight else "missed", 0)
    if stroke == "block":
        return ("ran", 1) if timing > .9 and dice.random() < .25 else ("blocked", 0)
    power, there = suits * timing + dice.gauss(0, .05), where[WHERE[stroke]]
    if power >= .82:
        if there == 3:
            return ("ran", 4) if dice.random() < .3 else ("ran", 2) if dice.random() < .4 else ("stopped", 0)
        return ("ran", 6 if power > .97 and dice.random() < .35 else 4)
    if power >= .58:
        return ("stopped", 0) if there == 3 and dice.random() < .6 else ("ran", 2 if there == 1 else 1)
    if power >= .36:
        return ("caught", 0) if dice.random() < there * .15 else ("ran", 1) if dice.random() < .5 else ("stopped", 0)
    return ("edged", 0) if dice.random() < .3 else ("bowled", 0) if straight and dice.random() < .4 else ("missed", 0)


def play(village, n, stroke, late):
    """One ball. No stroke at all is also a way of playing it."""
    game = current(village)
    if not game:
        raise ValueError("there’s no game on")
    if type(n) is not int or n != game["n"]:
        raise ValueError("that one has been bowled already")
    if stroke is not None and (type(stroke) is not str or stroke not in STROKES) or type(late) is not int or not -LATEST <= late <= LATEST:
        raise ValueError("that isn’t cricket")
    b, where, dice = ball(village, game, n), field(village, game, n // OVER), random.Random(f"stroke {village.seed} {game['number']} {n}")
    how, runs = result(b, where, stroke, late, dice)
    bowler, catcher = village.people[game["bowlers"][n // OVER]], village.people[dice.choice(game["fielders"] or game["bowlers"])]
    lines = {"bowled": BOWLED, "caught": CAUGHT, "edged": EDGED, "missed": MISSED, "left": LEFT, "blocked": BLOCKED, "stopped": STOPPED}.get(how) or (INDOORS if game["inside"] else {}).get(runs) or RUNS[runs]
    said = dice.choice(lines).format(b=bowler.first, f=catcher.first)
    if stroke and how in ("missed", "bowled", "edged") and abs(late) > 90:
        said += " You were too early." if late < 0 else " You were too late."
    out = how in ("bowled", "caught", "edged")
    game.update(n=n + 1, runs=game["runs"] + runs, out=game["out"] + out, said=said)
    game["log"].append("W" if out else str(runs))
    if game["runs"] >= game["need"] or game["out"] >= LIVES or game["n"] >= OVERS * OVER:
        _finish(village, game, bowler, dice)
    return dict(said=said, how=how, runs=runs, out=out)


def _finish(village, game, bowler, dice):
    book, me = village.batting, resident.you(village) if village.you else None
    won, left = game["runs"] >= game["need"], OVERS * OVER - game["n"]
    spare = "one ball" if left == 1 else f"{MANY[left] if left < len(MANY) else left} balls" if left else "nothing"
    short = game["need"] - game["runs"]
    game.update(done=True, won=won, end=dice.choice(WON if won else LOST).format(b=bowler.first, left=spare, short="one run" if short == 1 else f"{short} runs"))
    book["won" if won else "lost"] += 1
    book["best"] = max(book["best"], game["runs"])
    day = village.minute // DAY
    if won and day - book["told"] >= 6:
        book["told"] = day
        lines = NEWS_IN if game["inside"] else NEWS if "6" in game["log"] and left else NEWS[1:]
        village.tell(dice.choice(lines).format(you=me.name if me else "A visitor", b=bowler.name, n=game["runs"], need=game["need"], left=spare), "sport", 3, [bowler] + ([me] if me else []))
    if me:
        village.recall(bowler, me, 5, f"{me.first} played cricket with {bowler.first}")


def stop(village):
    game = current(village)
    if not game:
        raise ValueError("there’s no game on")
    village.batting["game"] = None
    return "You say that it’s coming on to rain, and everybody agrees that it might be." if not game["inside"] else "You say that somebody will be wanting the hall, and everybody agrees."


def tally(village):
    won = village.batting["won"] if village.batting else 0
    return won, won >= STAR


def page(village):
    book, (won, star) = village.batting or dict(lost=0, best=0, game=None), tally(village)
    out = dict(won=won, lost=book["lost"], best=book["best"], star=star, inside=not outdoors(village.today()), overs=OVERS, over=OVER, lives=LIVES, game=None)
    game = book["game"]
    if game:
        over = min(game["n"], OVERS * OVER - 1) // OVER
        people = [village.people[one] for one in game["bowlers"]]
        out["game"] = dict({key: game[key] for key in ("number", "need", "n", "runs", "out", "log", "done", "won", "inside", "said")}, end=game.get("end", ""), at=over,
                           bowlers=[dict(id=p.id, name=p.name, first=p.first, coat=p.coat, hat=p.hat, height=p.height, age=p.age(village.today()), how=WAYS[way_of(village, p)][0]) for p in people],
                           field=field(village, game, over), ball=ball(village, game, game["n"]) if not game["done"] else None)
    return out
