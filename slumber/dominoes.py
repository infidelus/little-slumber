"""
Dominoes in the pub: fives and threes, and the first to thirty-one.

Add up the two ends of the line. Every five in the total is worth a hole on the cribbage
board, and so is every three, which makes fifteen the best there is. A double lies across
the end, and both halves of it count.

How somebody plays depends on who they are, and you can work it out by watching. One or
two of them will peg more than they should, if nobody is counting.

A game that has been started waits under a tea towel for as long as you like. What the
other person is holding stays on this side of things until the hand is over. It uses dice
of its own, so that nothing else depends on it.
"""
import random

from . import chatter, gossip, words

DAY = 1440
TARGET = 31
EACH = 7
WORTH = (3, 5, 6, 9, 10, 12, 15, 18, 20)      # every total that can happen and is any use
WAKES = 20 * 60 + 30           # when the early risers begin to yawn, and the night owls sit up
FORGOTTEN = 60                 # how many minutes before anybody puts the tea towel on
BOX = [[a, b] for a in range(7) for b in range(a, 7)]
BUSY = ("asleep", "delivering the post", "on the beat")


# -- the rules ------------------------------------------------------------------
def points(number):
    return (0 if number % 5 else number // 5) + (0 if number % 3 else number // 3)


def total(line):
    """What the two ends come to. A double counts twice over, for as long as it is on the end."""
    if len(line) < 2:
        return sum(line[0]) if line else 0
    left, right = line[0], line[-1]
    return left[0] * (2 if left[0] == left[1] else 1) + right[1] * (2 if right[0] == right[1] else 1)


def laid(line, tile, end):
    """The line with one more domino on it, turned round if need be. Nothing, if it does not go there."""
    a, b = tile
    if not line:
        return [[a, b]]
    if end == "left":
        inside = line[0][0]
        return [[a, b]] + line if b == inside else [[b, a]] + line if a == inside else None
    inside = line[-1][1]
    return line + [[a, b]] if a == inside else line + [[b, a]] if b == inside else None


def moves(line, hand):
    """Everything that could be done with these: which domino, at which end, what it makes, and what that is worth."""
    found = []
    for tile in hand:
        for end in ("left", "right") if line else ("right",):
            after = laid(line, tile, end)
            if after:
                made = total(after)
                found.append(dict(tile=tile, end=end, line=after, total=made, points=points(made)))
    return found


def _ends(line):
    return sorted([(line[0][0], line[0][0] == line[0][1]), (line[-1][1], line[-1][0] == line[-1][1])])


def _choices(line, tile):
    """Where one domino could go. If it comes to the same thing at either end, there is nothing to ask."""
    found = moves(line, [tile])
    return found[:1] if len(found) == 2 and _ends(found[0]["line"]) == _ends(found[1]["line"]) else found


# -- who is there -----------------------------------------------------------------
def here(village):
    """Everybody in the pub who would give you a game. The landlord will, if it is quiet."""
    there = [p for p in village.living() if p.place == "pub" and p.activity not in BUSY and village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    sitting = [p for p in there if not p.activity.startswith("at ")]
    return sitting or [p for p in there if p.activity == "at work" and not _event(village)]


def _event(village):
    now = village.minute % DAY
    return next((e for e in village.events if e["place"] == "pub" and e["start"] <= now < e["end"]), None)


def _why_not(village):
    if here(village):
        return ""
    event = _event(village)
    if event:
        return f"it is {event['name']}, and nobody will play until it is over"
    return "there is nobody in the pub to play. It fills up from about seven in the evening"


def ways(person):
    """How they play, for anybody who has sat opposite them and paid attention."""
    steady = _steady(person)
    return [words.DOMINO_STEADY[t] if steady and t in words.DOMINO_STEADY else words.DOMINO_WAYS[t] for t in person.traits] + ([words.DOMINO_CRIBBAGE] if person.hobby == "cribbage" else [])


def _steady(person):
    """Whether their pegging can be trusted."""
    return "honest" in person.traits or person.hobby == "cribbage"


# -- how they play ----------------------------------------------------------------
def _hidden(game):
    """What they cannot see. If you have knocked, they know that you have none of what was on the ends."""
    seen = game["theirs"] + [sorted(t) for t in game["line"]]
    return [t for t in BOX if t not in seen and not set(t) & set(game["cannot"])]


def _reply(game, person, line):
    """What you are likely to do about it. Most people have to guess, but the nosy ones can see your dominoes in the window."""
    if "nosy" in person.traits:
        return max([m["points"] for m in moves(line, game["yours"])], default=0)
    hidden = _hidden(game)
    share, chance, likely = min(1, len(game["yours"]) / max(1, len(hidden))), 1.0, 0.0
    for best in sorted((max([m["points"] for m in moves(line, [t])], default=0) for t in hidden), reverse=True):
        likely += chance * share * best
        chance *= 1 - share
    return likely


def _awake(village, person):
    """Whether this is a good time of day for them. It only matters to some people."""
    evening = not 5 * 60 <= village.minute % DAY < WAKES
    return not ("early" in person.traits and evening or "nightowl" in person.traits and not evening)


def _fancies(village, game, person, move, dice):
    """How much they like the look of a move."""
    traits, holes, (yours, theirs) = person.traits, move["points"] + (len(game["theirs"]) == 1), game["score"]
    easing = "kind" in traits and theirs - yours >= 6
    if theirs + holes >= TARGET and not easing:
        return 100.0
    worth = 0.5 if "shy" in traits and holes > 4 else float(holes)
    if "proud" in traits and move["points"] == 8:
        worth += 4
    if "daring" not in traits:
        worth -= (0.8 if "nosy" in traits or _steady(person) else 0.35) * _reply(game, person, move["line"])
    if easing:
        worth = -worth
    if "grumpy" in traits:
        hidden = _hidden(game)
        worth -= 4 * sum(bool(moves(move["line"], [t])) for t in hidden) / max(1, len(hidden))
    if "tidy" in traits:
        worth += sum(move["tile"]) * 0.25 + (move["tile"][0] == move["tile"][1]) * 0.5
    return worth + dice.gauss(0, 6 if "dreamy" in traits else 0.6 if _awake(village, person) else 4)


def _choose(village, game, person, dice):
    found = moves(game["line"], game["theirs"])
    if "chatty" in person.traits and dice.random() < 0.2:
        return dice.choice(found)
    fancied = [_fancies(village, game, person, m, dice) for m in found]
    return found[fancied.index(max(fancied))]


def _claims(game, person, right, dice):
    """How many holes they say that it is worth, which is not always how many it is worth."""
    if _steady(person) or not 0 < right < 7:
        return right
    if "daring" in person.traits and not game["caught"] and dice.random() < 0.3:
        return right + 1
    if "dreamy" in person.traits and dice.random() < 0.25:
        return right + dice.choice((-1, 1))
    return right


# -- what is said -------------------------------------------------------------------
def spots(tile):
    low, high = sorted(tile)
    return f"double {words.SPOTS[low]}" if low == high else f"{words.SPOTS[high]}-{words.SPOTS[low]}"


def _holes(number):
    return f"{words.COUNTING[number]} hole{'s' if number != 1 else ''}"


def _remark(village, game, occasion, lines=None, **more):
    """Something to go with it, and not the same thing twice in a game, if that can be helped."""
    lines, used, person = lines or words.DOMINO_TALK[occasion], game["used"].get(occasion, 0), village.people[game["who"]]
    game["used"][occasion] = used + 1
    order = random.Random(f"remarks {village.seed} {game['number']} {occasion}").sample(range(len(lines)), len(lines))
    return lines[order[used % len(lines)]].format(a=person.first, their=person.their, them=person.them, **more)


def _habit(village, game, person, dice):
    """The sort of thing that they in particular would do."""
    trait = dice.choice(person.traits)
    key = f"{trait} late" if f"{trait} late" in words.DOMINO_HABITS and not 5 * 60 <= village.minute % DAY < WAKES else trait
    return _remark(village, game, key, words.DOMINO_HABITS[key], tile=spots(dice.choice(game["yours"])) if game["yours"] else "last one")


def _gossip(village, game):
    """While the dominoes are being shuffled, they pass something on. It is something that they have really heard."""
    teller, sitting = game["who"], (game["who"], village.you["id"] if village.you else "")
    heard = [(s["id"], s["versions"][s["heard"][teller]]) for s in village.stories
             if teller in s["heard"] and s["who"] not in sitting and s["id"] not in game["told"] and village.minute - s["t"] < gossip.SHELF_LIFE]
    heard = [(number, version) for number, version in heard if version["who"] not in sitting]
    if not heard:
        return ""
    dice = random.Random(f"shuffling {village.seed} {game['number']} {game['hand']}")
    number, version = dice.choice(heard)
    game["told"].append(number)
    told = dice.choice(chatter.TELLING).format(w=gossip.wording(village.people, version))
    return _remark(village, game, "shuffling", told=told)


def _step(game, steps, who, said, tile=None, end="", **more):
    steps.append(dict(who=who, said=said, tile=tile, end=end, score=game["score"][:], was=game["was"][:], **more))
    game["said"].append(said)


# -- the game --------------------------------------------------------------------------
def _record(village):
    if not village.dominoes:
        village.dominoes = dict(number=0, slate={}, counting=True, game=None, day=-1, said="", champion=False)
    return village.dominoes


def current(village):
    """The game that is on, if there is one. It can be left for weeks, but not if there is nobody to finish it with."""
    record = village.dominoes
    if record and record["game"] and not village.people[record["game"]["who"]].alive:
        if not record["game"]["done"]:
            record["said"] = f"The landlord has put away the game that you were having with {village.people[record['game']['who']].name}, and has not said anything about it."
        record["game"] = None
    return record["game"] if record else None


def _playing(village, turn):
    game = current(village)
    if not game or game["done"]:
        raise ValueError("there is no game on")
    if type(turn) is not int or turn != game["turn"]:
        raise ValueError("that has been done already")
    return game


def _peg(game, side, holes):
    if holes:
        game["was"][side], game["score"][side] = game["score"][side], min(TARGET, game["score"][side] + holes)
        if game["score"][side] == TARGET:
            game["won"] = ("you", "them")[side]


def _deal(village, game):
    tiles = [t[:] for t in BOX]
    random.Random(f"deal {village.seed} {game['number']} {game['hand']}").shuffle(tiles)
    game.update(yours=sorted(tiles[:EACH]), theirs=sorted(tiles[EACH:2 * EACH]), line=[], first=0, cannot=[], result="", claim=None)


def start(village, pid):
    """Sit down opposite somebody."""
    record, game = _record(village), current(village)
    if game and not game["done"]:
        raise ValueError("you are in the middle of a game already")
    person = next((p for p in here(village) if p.id == pid), None)
    if not person:
        raise ValueError(words.DOMINO_GONE.format(a=village.people[pid].first) if type(pid) is str and pid in village.people else "there is nobody of that name to play")
    record["number"] += 1
    record["said"] = ""
    game = record["game"] = dict(number=record["number"], who=person.id, score=[0, 0], was=[0, 0], hand=1, turn=0, won="", done=False, used={}, told=[], said=[], caught=0, slipped=0, spared=0, at=village.minute,
                                 leads=random.Random(f"who goes first {village.seed} {record['number']}").choice(("you", "them")))
    _deal(village, game)
    if person.activity != "at work":
        person.activity, person.until = "playing dominoes", max(person.until, village.minute + 45)
    steps = []
    _step(game, steps, "", _remark(village, game, "begin") + (" You are to go first." if game["leads"] == "you" else ""))
    if game["leads"] == "them":
        _answer(village, game, steps)
    return dict(steps=steps)


def play(village, turn, tile, end):
    """Put one down."""
    game = _playing(village, turn)
    if game["result"] or game["won"]:
        raise ValueError("that hand is over")
    options = moves(game["line"], game["yours"])
    move = next((m for m in options if m["tile"] == tile and m["end"] == end), None)
    if not move:
        raise ValueError("it does not go there")
    best = max(m["points"] for m in options)
    _begin(village, game)
    steps, out, holes = [], len(game["yours"]) == 1, move["points"]
    _lay(game, "yours", move)
    _peg(game, 0, holes + out)
    said = f"You play the {spots(move['tile'])}, which makes {words.COUNTING[move['total']]}. {_holes(holes).capitalize() + '.' if holes else 'Nothing.'}"
    if out:
        game["result"] = "you"
        said += " " + _remark(village, game, "you out")
    elif not game["won"]:
        dice, watching = random.Random(f"yours {village.seed} {game['number']} {game['turn']}"), [p for p in here(village) if p.id != game["who"]]
        if holes >= 4:
            said += " " + _remark(village, game, "yours")
        elif best - holes >= 3 and watching and dice.random() < 0.6:
            onlooker = dice.choice(watching)
            said += " " + _remark(village, game, "missed", b=onlooker.first, btheir=onlooker.their)
    _step(game, steps, "you", said, move["line"][0 if end == "left" and len(move["line"]) > 1 else -1], end)
    if game["won"]:
        _finish(village, game, steps)
    elif not out:
        _answer(village, game, steps)
    return dict(steps=steps)


def knock(village, turn):
    """You cannot go, and have to say so."""
    game = _playing(village, turn)
    if game["result"] or game["won"]:
        raise ValueError("that hand is over")
    if moves(game["line"], game["yours"]):
        raise ValueError("you can go, so you have to")
    _begin(village, game)
    game["cannot"] = sorted(set(game["cannot"]) | {game["line"][0][0], game["line"][-1][1]})
    steps = []
    _step(game, steps, "you", _remark(village, game, "you knock"))
    _answer(village, game, steps)
    return dict(steps=steps)


def _begin(village, game):
    game["turn"] += 1
    game["at"], game["said"], game["claim"] = village.minute, [], None


def _lay(game, hand, move):
    game[hand].remove(move["tile"])
    game["first"] += move["end"] == "left" and len(move["line"]) > 1
    game["line"] = move["line"]


def _answer(village, game, steps):
    """Their go. After that it is yours, unless the hand is over."""
    person, dice = village.people[game["who"]], random.Random(f"theirs {village.seed} {game['number']} {game['turn']}")
    if not moves(game["line"], game["theirs"]):
        _step(game, steps, "them", _remark(village, game, "knock"))
    else:
        move, out = _choose(village, game, person, dice), len(game["theirs"]) == 1
        leads = not game["line"]
        _lay(game, "theirs", move)
        said = _claims(game, person, move["points"], dice)
        game["claim"] = dict(said=said, right=move["points"], total=move["total"], before=game["score"][1], out=out)
        game["slipped"] += max(0, said - move["points"])
        game["spared"] += max(0, move["points"] - said)
        _peg(game, 1, said + out)
        text = dice.choice(words.DOMINO_CLAIMS if said else words.DOMINO_NOTHING).format(total=words.COUNTING[move["total"]].capitalize(), n=words.COUNTING[said], N=words.COUNTING[said].capitalize())
        text = f"{person.first} {'starts with' if leads else 'plays'} the {spots(move['tile'])}. \u201c{text}\u201d"
        if out:
            game["result"] = "them"
            text += " " + _remark(village, game, "they out")
        elif said >= 4:
            text += " " + _remark(village, game, "big")
        elif dice.random() < 0.5:
            text += " " + (_habit(village, game, person, dice) if dice.random() < 0.6 else _remark(village, game, "small" if said else "nothing"))
        _step(game, steps, "them", text, move["line"][0 if move["end"] == "left" and len(move["line"]) > 1 else -1], move["end"])
    if not (game["result"] or game["won"] or moves(game["line"], game["yours"]) or moves(game["line"], game["theirs"])):
        game["result"] = "stuck"
        _step(game, steps, "", _remark(village, game, "stuck"))


def check(village, turn):
    """Ask them to count that again. It had better be wrong."""
    game = _playing(village, turn)
    claim, person, me = game["claim"], village.people[game["who"]], village.people[village.you["id"]] if village.you else None
    if not claim:
        raise ValueError("there is nothing to count")
    _begin(village, game)
    steps, right, more = [], claim["right"], dict(total=words.COUNTING[claim["total"]], n=_holes(claim["right"]) if claim["right"] else "nothing at all", said=words.COUNTING[claim["said"]])
    if claim["said"] > right:
        over = claim["said"] - right
        game["caught"] += 1
        game["slipped"] -= over
        game["won"], game["score"][1] = "", claim["before"]
        _peg(game, 1, right + claim["out"])
        if not game["won"]:
            _peg(game, 0, over)
        said = _remark(village, game, "caught", **more)
        if me and me.alive:
            village.recall(person, me, -7, f"{me.first} counted {person.first}\u2019s pegs")
    elif claim["said"] < right:
        game["spared"] -= right - claim["said"]
        _peg(game, 1, right - claim["said"])
        said = _remark(village, game, "owned up", **more)
        if me and me.alive:
            village.recall(person, me, 9, f"{me.first} pointed out a hole that {person.first} had missed")
    else:
        _peg(game, 1, 1)
        said = _remark(village, game, "right after all", **more)
    _step(game, steps, "", said)
    if game["won"] == "you":
        _finish(village, game, steps)
    return dict(steps=steps)


def carry_on(village, turn):
    """Shuffle and deal again, or shake hands, if that was the end of it."""
    game = _playing(village, turn)
    if not game["result"] and not game["won"]:
        raise ValueError("this hand is not over")
    _begin(village, game)
    steps = []
    if game["won"]:
        _finish(village, game, steps)
        return dict(steps=steps)
    game["hand"] += 1
    game["leads"] = "them" if game["leads"] == "you" else "you"
    _deal(village, game)
    _step(game, steps, "", _gossip(village, game) or _remark(village, game, "again"))
    if game["leads"] == "them":
        _answer(village, game, steps)
    return dict(steps=steps)


def stop(village):
    """Put them back in the box, and say no more about it."""
    game = current(village)
    if not game:
        raise ValueError("there is no game on")
    if game["won"] and not game["done"]:
        raise ValueError("you ought to shake hands first")
    if not game["done"]:
        village.dominoes["said"] = words.DOMINO_STOPPED[game["number"] % len(words.DOMINO_STOPPED)].format(a=village.people[game["who"]].first)
    village.dominoes["game"] = None
    return dict(steps=[])


def count(village, on):
    """Whether you would like to be told what everything is worth before you play it."""
    if type(on) is not bool:
        raise ValueError("it is one or the other")
    _record(village)["counting"] = on
    return dict(steps=[])


def beaten(village):
    """Everybody whom you have beaten, and who is still about to be reminded of it."""
    slate = (village.dominoes or {}).get("slate", {})
    return [pid for pid, (won, _) in slate.items() if won and village.people[pid].alive]


def _players(village):
    return [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]


def _finish(village, game, steps):
    """Chalk it up."""
    record, person, won = village.dominoes, village.people[game["who"]], game["won"] == "you"
    me = village.people[village.you["id"]] if village.you else None
    game["done"], record["day"] = True, village.minute // DAY
    tally = record["slate"].setdefault(person.id, [0, 0])
    tally[0 if won else 1] += 1
    record["slate"] = dict(sorted(record["slate"].items(), key=lambda s: s[0] == person.id))      # the latest goes at the bottom
    said = _remark(village, game, "won" if won else "lost")
    if game["slipped"] > 0:
        said += f" You may like to know that {person.first} pegged {_holes(game['slipped'])} more than was right, and that nobody said a word."
    if game["spared"] > 0:
        said += f" {person.first} could have had {words.COUNTING[game['spared']]} more, and you never mentioned it."
    _step(game, steps, "", said)
    dice, name = random.Random(f"news {village.seed} {game['number']}"), me.name if me else "a visitor"
    village.tell(dice.choice(words.DOMINO_WON if won else words.DOMINO_LOST).format(you=name, a=person.name, first=person.first, best=max(game["score"]), least=min(game["score"])), "village", 4, [person] + ([me] if me else []))
    if me and me.alive:
        village.adjust(person, me, (0 if "proud" in person.traits or "grumpy" in person.traits else 2) if won else 4)
        village.adjust(me, person, 2)
    down = beaten(village)
    if won and not record["champion"] and all(p.id in down for p in _players(village)):
        record["champion"] = True
        village.tell(words.DOMINO_CHAMPION.format(you=name, pub=village.names["pub"]), "village", 7, [me] if me else [])


# -- what you can see ----------------------------------------------------------------------
def _seen(village, game):
    """The table from your side of it."""
    person, over = village.people[game["who"]], bool(game["result"] or game["won"])
    note = "" if game["done"] or person.place == "pub" else f"{person.first} is supposed to be {person.activity or 'somewhere else'}, but would like to finish this first."
    yours = [dict(tile=t, name=spots(t), moves=[dict(end=m["end"], total=m["total"], points=m["points"]) for m in _choices(game["line"], t)] if not over else []) for t in game["yours"]]
    return dict(number=game["number"], turn=game["turn"], who=dict(id=person.id, name=person.name, first=person.first), score=game["score"], was=game["was"], hand=game["hand"], line=game["line"], first=game["first"], yours=yours,
                theirs=len(game["theirs"]), shown=game["theirs"] if over else [], total=total(game["line"]), knock=not over and not any(t["moves"] for t in yours), claim=bool(game["claim"]) and not game["done"],
                result=game["result"], won=game["won"], done=game["done"], said=game["said"], note=note, waited=village.minute - game["at"] > FORGOTTEN and not game["done"])


def page(village):
    game, record = current(village), village.dominoes or {}
    slate, players, down = record.get("slate", {}), _players(village), beaten(village)
    present = here(village)
    watching = [p.id for p in present if not game or p.id != game["who"]][:2]
    rank = next(text for many, text in reversed(words.DOMINO_RANKS) if len(down) >= many) if not record.get("champion") else words.DOMINO_BEST
    return dict(pub=village.names["pub"], target=TARGET, why=_why_not(village), counting=record.get("counting", True), said=record.get("said", ""), watching=watching, rank=rank, beaten=len(down), players=len(players),
                here=[dict(id=p.id, name=p.name, first=p.first, tally=slate.get(p.id), ways=ways(p) if p.id in slate else []) for p in present],
                slate=[dict(id=pid, name=village.people[pid].name, first=village.people[pid].first, won=won, lost=lost, ways=ways(village.people[pid])) for pid, (won, lost) in reversed(list(slate.items()))],
                worth=[[n, points(n)] for n in WORTH], game=_seen(village, game) if game else None)
