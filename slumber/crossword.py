"""
The Gazette crossword: a new one every Saturday, about the village.

About half of the clues can only be answered by somebody who lives here, or who has been
paying attention, since they are about the villagers, their dogs and their houses. The
rest are the sort that you find in any small newspaper. The answers are settled when the
crossword is set, so it stays right even if somebody moves, or changes their coat.

It uses dice of its own, and it is only set when somebody first turns to it.
"""
import random

from . import words
from .people import JOBS

DAY = 1440
SIZE = 13                      # squares across and down
MOST = 17                      # clues
TRIES = 14                     # how many times the setter starts again before settling for the best


def _week(village):
    """Counted from Saturday to Saturday, since that is when the Gazette comes out."""
    return (village.today().toordinal() + 1) // 7 if village.today().weekday() != 5 or village.minute % DAY >= 6 * 60 else (village.today().toordinal() + 1) // 7 - 1


def _trade(job):
    return "whoever does something in computers" if job == "computers" else f"the {JOBS[job][0]}"


def _local(village):
    """Clues that are about this village, as (answer, clue)."""
    people = [p for p in village.living() if not (p.you or p.guest or p.visiting) and p.home]
    firsts, dogs, jobs = [p.first for p in people], [p.dog for p in people if p.dog], [p.job for p in people if p.job]
    homes, clues = {}, []
    for p in people:
        homes.setdefault(p.home, []).append(p)
        if firsts.count(p.first) == 1:
            if p.job and jobs.count(p.job) == 1:
                clues.append((p.first, words.CROSSWORD_JOB.format(job=_trade(p.job))))
            clues.append((p.first, f"{words.HOBBIES[p.hobby][1][0].upper()}{words.HOBBIES[p.hobby][1][1:]}, at {village.place_name(p.home)}. First name") if p.hobby in words.HOBBIES else (p.first, f"First name, at {village.place_name(p.home)}"))
        if p.dog and dogs.count(p.dog) == 1:
            clues.append((p.dog, f"Takes {p.name} for walks"))
        clues.append((p.hobby, f"What {p.name} does instead of the washing up"))
    for home, family in homes.items():
        lasts = sorted({p.last for p in family})
        name = village.map.places[home]["name"]
        if len(lasts) == 1:
            clues.append((lasts[0], f"Surname, at {name}"))
            for p in family:
                if firsts.count(p.first) == 1 and village.is_adult(p):
                    clues.append((lasts[0], f"{p.first} ___, who is {words.HOBBIES[p.hobby][1]}" if p.hobby in words.HOBBIES else f"{p.first} ___"))
                    if p.job and jobs.count(p.job) == 1:
                        clues.append((lasts[0], f"Surname of {_trade(p.job)}"))
        if name.endswith(" Cottage") and name.count(" ") == 1:
            clues.append((name.split()[0], f"___ Cottage, where you would find {family[0].name}"))
    for cat in village.cats:
        if cat["home"] in village.map.places:
            clues.append((cat["name"], f"Has whiskers, and is officially from {village.map.places[cat['home']]['name']}"))
    clues.append((village.names["village"].split()[-1], f"{village.names['village'].split()[0]} ___. You are in it"))
    clues.append((village.names["river"].split()[-1], "River ___. It goes under the bridge, mostly"))
    clues.append((village.names["pub"].split()[-1], f"{' '.join(village.names['pub'].split()[:-1])} ___. It is open"))
    return clues


def _fits(cells, word, x, y, down, box):
    """How many letters it would share, or None if it cannot go there."""
    dx, dy = (0, 1) if down else (1, 0)
    end = (x + dx * (len(word) - 1), y + dy * (len(word) - 1))
    left, top, right, bottom = min(box[0], x), min(box[1], y), max(box[2], end[0]), max(box[3], end[1])
    if right - left >= SIZE or bottom - top >= SIZE or (x - dx, y - dy) in cells or (end[0] + dx, end[1] + dy) in cells:
        return None
    shared = 0
    for i, letter in enumerate(word):
        at = (x + dx * i, y + dy * i)
        if at in cells:
            if cells[at][0] != letter or cells[at][1] in (down, None):
                return None
            shared += 1
        elif (at[0] + dy, at[1] + dx) in cells or (at[0] - dy, at[1] - dx) in cells:
            return None
    return shared


def _lay_out(dice, local, general, surnames):
    """Start in the middle, and add whatever will go on. Local words are tried first, and only a few surnames, or there would be nothing else."""
    surnames_with = [c for c in local if c[0] in surnames]
    first = sorted(dice.sample([c for c in local if c[0] not in surnames], len(local) - len(surnames)) + dice.sample(surnames_with, min(3, len(surnames_with))), key=lambda c: -len(c[0]) + dice.random() * 8)
    pool = first[:26] + dice.sample(general, len(general))
    cells, placed, box = {}, [], [0, 0, 0, 0]
    for word, clue in pool:
        if len(placed) >= MOST:
            break
        if any(word == p[0] for p in placed):
            continue
        spots = []
        if not placed:
            spots.append((0, 0, 0, False))
        else:
            for i, letter in enumerate(word):
                for (cx, cy), (there, way) in cells.items():
                    if there == letter and way is not None:
                        down = not way
                        x, y = (cx, cy - i) if down else (cx - i, cy)
                        shared = _fits(cells, word, x, y, down, box)
                        if shared:
                            spots.append((-shared, dice.random(), (x, y), down))
        if not spots:
            continue
        if placed:
            _, _, (x, y), down = min(spots)
        else:
            x, y, down = 0, 0, False
        for i, letter in enumerate(word):
            at = (x, y + i) if down else (x + i, y)
            cells[at] = (letter, None if at in cells else down)          # a square that is crossed already cannot be crossed again
            box = [min(box[0], at[0]), min(box[1], at[1]), max(box[2], at[0]), max(box[3], at[1])]
        placed.append((word, clue, x, y, down))
    return cells, placed, box


def _set(village, week):
    dice = random.Random(f"crossword {village.seed} {week}")
    local = {}
    for answer, clue in dice.sample(found := _local(village), len(found)):
        answer = answer.upper()
        if answer.isalpha() and answer.isascii() and 3 <= len(answer) <= 11 and answer not in local:
            local[answer] = clue
    before = village.crossword
    recent = before["recent"] if before else []
    general = [(answer, clue) for answer, clue in words.CROSSWORD if answer not in local and answer not in recent]
    surnames = sorted({p.last.upper() for p in village.living()} & set(local))
    best = None
    for _ in range(TRIES):
        cells, placed, box = _lay_out(dice, list(local.items()), general, surnames)
        score = len(placed) * 3 + sum(way is None for _, way in cells.values()) - len(cells) / 50
        if best is None or score > best[0]:
            best = (score, cells, placed, box)
    _, cells, placed, box = best
    across, down = box[2] - box[0] + 1, box[3] - box[1] + 1
    starts = sorted({(y, x) for _, _, x, y, _ in placed})
    clues = [dict(n=starts.index((y, x)) + 1, answer=word, clue=clue, x=x - box[0], y=y - box[1], down=way) for word, clue, x, y, way in placed]
    clues.sort(key=lambda c: (c["down"], c["n"]))
    keen = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    rival = dice.choice(keen)
    recent = (recent + [c["answer"] for c in clues if (c["answer"], c["clue"]) in general])[-50:]
    last = dict(done=before["done"], clues=[[c["n"], c["down"], c["answer"]] for c in before["clues"]]) if before and before["week"] == week - 1 else None
    return dict(week=week, across=across, down=down, clues=clues, letters="." * (across * down), helped=[], checks=0, done=False, rival=rival.id, rival_day=dice.randrange(1, 6), setter=dice.choice(words.CROSSWORD_SETTERS), last=last, recent=recent,
                many=before["many"] if before else 0)


def current(village):
    week = _week(village)
    if not village.crossword or village.crossword["week"] != week:
        village.crossword = _set(village, week)
    return village.crossword


def _answers(puzzle):
    """What ought to be in each square, by its place in the list of letters."""
    found = {}
    for c in puzzle["clues"]:
        for i, letter in enumerate(c["answer"]):
            found[(c["y"] + (i if c["down"] else 0)) * puzzle["across"] + c["x"] + (0 if c["down"] else i)] = letter
    return found


def _finished(village, puzzle):
    right = _answers(puzzle)
    if puzzle["done"] or any(puzzle["letters"][at] != letter for at, letter in right.items()):
        return ""
    puzzle["done"] = True
    puzzle["many"] += 1
    alone = not puzzle["helped"]
    text = "Somebody has finished the Gazette crossword" + (", without asking anybody, and in ink." if alone else ", with a certain amount of help.")
    if village.you:
        text = f"{village.people[village.you['id']].name} has finished the Gazette crossword" + (", without asking anybody, and in ink." if alone else ", with a certain amount of help.")
    village.tell(text, "village", 4)
    return random.Random(f"ink {village.seed} {puzzle['week']}").choice(words.CROSSWORD_DONE)


def fill(village, letters):
    """The whole grid, as it stands. Black squares are always left as dots."""
    puzzle = current(village)
    right = _answers(puzzle)
    if type(letters) is not str or len(letters) != len(puzzle["letters"]) or any(l != "." and (at not in right or l not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ") for at, l in enumerate(letters)):
        raise ValueError("that is not how you fill in a crossword")
    if puzzle["done"]:
        raise ValueError("it is finished, and has been cut out and kept")
    puzzle["letters"] = letters
    return dict(said=_finished(village, puzzle), done=puzzle["done"])


def check(village):
    puzzle = current(village)
    wrong = [at for at, letter in _answers(puzzle).items() if puzzle["letters"][at] not in (letter, ".")]
    puzzle["checks"] += 1
    return dict(wrong=sorted(wrong), said="Nothing is wrong so far." if not wrong else "One square is wrong." if len(wrong) == 1 else f"{len(wrong)} squares are wrong.")


def ask(village, n, down):
    """Somebody looks over your shoulder, and tells you, whether or not you wanted the whole of it."""
    puzzle = current(village)
    clue = next((c for c in puzzle["clues"] if type(n) is int and type(down) is bool and c["n"] == n and c["down"] == down), None)
    if not clue or puzzle["done"]:
        raise ValueError("nobody can help you with that")
    letters = list(puzzle["letters"])
    for i, letter in enumerate(clue["answer"]):
        letters[(clue["y"] + (i if down else 0)) * puzzle["across"] + clue["x"] + (0 if down else i)] = letter
    puzzle["letters"] = "".join(letters)
    if [n, down] not in puzzle["helped"]:
        puzzle["helped"].append([n, down])
    able = [p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)]
    who = random.Random(f"shoulder {village.seed} {puzzle['week']} {n} {down}").choice(able)
    done = _finished(village, puzzle)
    return dict(said=done or words.CROSSWORD_HELP[len(puzzle["helped"]) % len(words.CROSSWORD_HELP)].format(a=who.first, answer=clue["answer"].capitalize()), letters=puzzle["letters"], done=puzzle["done"])


def page(village):
    puzzle = current(village)
    right, rival = _answers(puzzle), village.people[puzzle["rival"]]
    since = (village.today().weekday() - 5) % 7
    beaten = since > puzzle["rival_day"] or since == puzzle["rival_day"] and village.minute % DAY >= 11 * 60
    return dict(week=puzzle["week"], across=puzzle["across"], down=puzzle["down"], squares="".join("#" if at in right else "." for at in range(len(puzzle["letters"]))), letters=puzzle["letters"],
                clues=[dict(n=c["n"], clue=c["clue"], x=c["x"], y=c["y"], down=c["down"], long=len(c["answer"])) for c in puzzle["clues"]], done=puzzle["done"], helped=len(puzzle["helped"]), many=puzzle["many"], setter=puzzle["setter"],
                rival=dict(id=rival.id, name=rival.name, day=words.CROSSWORD_DAYS[puzzle["rival_day"]]) if beaten and rival.alive else None, last=puzzle["last"])
