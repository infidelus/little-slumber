"""
The quiz: six questions about your own village, once a village day.

The answers are all things you could have found out by watching, clicking on
people, or reading the news. Nobody has written them down for you.

There are three other tables in the pub, with three people at each. They know
about themselves, and they guess the rest. Once in each quiz you can have a look
at what one of them has put. That doesn't mean that it's right.
"""
import random

from . import ghosts, gossip, lostproperty, resident, words
from .people import JOBS

DAY = 1440
ROUND = 6
TABLES = ["The Don’t Knows", "Two Pints and a Pencil", "We Were Told There’d Be Pie", "Is It Haddock?", "The Table by the Door", "The Wrong Glasses", "Quite Possibly", "The Back Row", "Has It Started?", "One of Us Is a Doctor", "The Second Opinions", "Nobody Told Us"]
WEATHER = dict(clear="sunny", cloud="cloudy", drizzle="drizzle", rain="rain", storm="thunder", fog="fog", snow="snow", wind="windy")
TIMES = {600: "ten o’clock yesterday morning", 900: "three o’clock yesterday afternoon", 1170: "half past seven yesterday evening"}

# What you can hear from another table when the answer's read out. {a} is somebody at it, and {right} is what it was.
HEARD = {
    "right": ["“I said that,” says {a}. “Didn’t I say that?”", "{a} has written it down twice, to be on the safe side.", "“One more like that,” says {a}, “and we’ll be on seven.” They’re not on six.", "“Don’t look round,” says {a}. “They’ll want to know how we knew.”",
              "{a} does a small dance, sitting down.", "“That was a guess,” says {a}. Somebody kicks {a} under the table.", "“Easy,” says {a}, who’d gone quite white.", "“It’s all in the wrist,” says {a}, putting the pencil down."],
    "wrong": ["“I SAID it was {right},” says {a}. “Nobody ever writes down what I say.”", "“It’s a trick question,” says {a}.", "{a} would like to know who’s marking this.", "“That’s what I put,” says {a}. It isn’t what {a} put.", "“It was {right} in my day,” says {a}. It still is.",
              "“We’re only here for the pie,” says {a}.", "{a} is rubbing something out, very slowly, with an elbow over it.", "“It’s the pencil,” says {a}. “It’s never been the same since Christmas.”"],
    "knew": ["{a} did know that one. {a} would have been worried otherwise.", "“I’m in the quiz!” says {a}, and has to be asked to sit down."],
}
SEEN = ["Nobody saw.", "You drop a pencil, and it takes you quite a long time to find it.", "You say that you’re admiring the wallpaper."]


def _choices(rng, right, wrong):
    """One right answer and three wrong ones, shuffled. None if there are not enough wrong ones."""
    wrong = [w for w in dict.fromkeys(wrong) if w != right]
    if len(wrong) < 3:
        return None
    options = rng.sample(wrong, 3) + [right]
    rng.shuffle(options)
    return dict(options=options, right=options.index(right))


def _possible(village):
    """Every question that could be asked today: (kind, question, right answer, wrong answers), and whose picture to show, if there is one."""
    today, found = village.today(), []
    people = [p for p in village.living() if not p.guest]
    adults = [p for p in people if village.is_adult(p) and not p.you]
    names = [p.name for p in adults]
    for p in adults:
        if p.job:
            found.append(("job", f"What does {p.name} do for a living?", JOBS[p.job][0], [j[0] for j in JOBS.values()]))
        same = [q.name for q in adults if q.hobby != p.hobby]
        found.append(("hobby", f"Which of these people is keen on {p.hobby}?", p.name, same))
        housemates = [q.name for q in adults if q.home == p.home]
        found.append(("home", f"Who lives at {village.place_name(p.home)}?", p.name, [n for n in names if n not in housemates]))
        if p.partner and village.people[p.partner].alive:
            found.append(("married", f"Who is married to {p.name}?", village.people[p.partner].name, [n for n in names if n != p.name]))
        if p.dog:
            found.append(("dog", f"Whose dog is {p.dog}?", p.name, [q.name for q in adults if q.dog != p.dog]))
        trait = p.traits[0]
        found.append(("trait", f"Of whom is it true to say: \u201c{words.TRAITS[trait]}\u201d?", p.name, [q.name for q in adults if trait not in q.traits]))
        found.append(("face", "Who’s this?", p.name, names, p.id))
        found.append(("coat", f"What colour is {p.name}’s coat?", p.coat, [q.coat for q in adults]))
        age = p.age(today)
        found.append(("age", f"How old is {p.name}?", str(age), [str(age + n) for n in (-13, -9, -6, 5, 8, 12) if age + n >= 18]))
        close = {i for key, bond in village.bonds.items() if p.id in key.split("|") and bond["kind"] != "feud" for i in key.split("|")} | {p.partner}
        for i in sorted(close - {p.id, p.partner}):
            if village.people[i] in adults and "|".join(sorted((p.id, i))) in village.bonds and village.bonds["|".join(sorted((p.id, i)))]["kind"] == "friends":
                found.append(("friend", f"Which of these is a friend of {p.name}?", village.people[i].name, [q.name for q in adults if q.id not in close and q.id != p.id and not village.related(p, q)]))
    about = [k for k, place in village.map.places.items() if place["kind"] in lostproperty.IN]
    for pid, stops in lostproperty.yesterday(village).items():
        for at, when in TIMES.items():
            where = next((place for place, since, until in stops if since <= at <= until), None)
            if where in about and village.people[pid] in adults:
                found.append(("where", f"Where was {village.people[pid].name} at {when}?", lostproperty._where(village, where), [lostproperty._where(village, k) for k in about]))
    if village.almanac_log:
        found.append(("weather", "What was the weather like yesterday afternoon?", WEATHER[village.almanac_log[-1]["pm"]], list(WEATHER.values())))
    causes = [b["cause"] for b in village.bonds.values() if b["kind"] == "feud" and b.get("cause")]
    for key, bond in village.bonds.items():
        if bond["kind"] == "feud" and bond.get("cause"):
            a, b = (village.people[i].name for i in key.split("|"))
            found.append(("feud", f"What did {a} and {b} fall out over?", bond["cause"],
                          causes + ["the height of a hedge", "a borrowed ladder", "the correct way to make tea", "a parking space"]))
    for story in village.stories[-12:]:
        culprit = village.people[story["who"]]
        if culprit in adults and not story.get("invented"):
            did = gossip.wording(village.people, story["versions"][0]).replace(culprit.name + " ", "", 1)
            same = {s["who"] for s in village.stories if s["versions"][0]["key"] == story["versions"][0]["key"]}
            found.append(("story", f"Whatever you may have heard, who really {did}?", culprit.name, [p.name for p in adults if p.id not in same]))
    closed = [c for c in village.cases if c["status"] != "open"]
    if closed:
        case = closed[-1]
        thief = village.people[case["culprit"]].name
        found.append(("thief", f"Who took {case['item']}?", thief, names))
        found.append(("loot", f"What did {thief} steal?", case["item"], [l[0] for l in words.LOOT]))
    stones = ghosts.headstones(village)
    for s in stones:
        found.append(("stone", f"Whose headstone says \u201c{s['epitaph']}\u201d?", s["name"], [t["name"] for t in stones]))
    eldest = min(adults, key=lambda p: p.born)
    found.append(("oldest", "Who is the oldest person in the village?", eldest.name, names))
    found.append(("pub", "Which of these is the name of the pub?", village.names["pub"], ["The Three Ducks", "The Quiet Anvil", "The Vicar's Bicycle", "The Damp Otter"]))
    return found


def todays(village):
    """Today's paper, set the first time somebody asks for it."""
    day = village.minute // DAY
    if not village.quiz or village.quiz["day"] != day:
        rng, questions, kinds = village.rng, [], set()
        possible = _possible(village)
        # Choose the kind of question first, or every round would be about hobbies.
        while len(questions) < ROUND and len(kinds) < len({p[0] for p in possible}):
            kind = rng.choice(sorted({p[0] for p in possible} - kinds))
            kinds.add(kind)
            _, text, right, wrong, *pic = rng.choice([p for p in possible if p[0] == kind])
            choices = _choices(rng, right, wrong)
            if choices:
                questions.append(dict(text=text, **choices, **(dict(pic=pic[0]) if pic else {})))
        best = village.quiz["best"] if village.quiz else 0
        village.quiz = dict(day=day, questions=questions, answers=[], best=best, tables=_tables(village, questions))
    return village.quiz


def _tables(village, questions):
    """Who else is playing, and which of them they'll get right. If a question's about somebody at the table, then they know."""
    dice, adults = random.Random(f"quiz {village.seed} {village.minute // DAY}"), sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting) and p.job != "landlord"), key=lambda p: int(p.id[1:]))
    folk, names, out = dice.sample(adults, min(9, len(adults) // 3 * 3)), dice.sample(TABLES, 3), []
    for n in range(len(folk) // 3):
        three = folk[n * 3:n * 3 + 3]
        sharp = 0.35 + 0.1 * sum(bool({"nosy", "chatty", "honest"} & set(p.traits)) for p in three) - 0.05 * sum("dreamy" in p.traits for p in three)
        out.append(dict(name=names[n], who=[p.id for p in three], right=[any(p.name in q["text"] or p.name == q["options"][q["right"]] for p in three) or dice.random() < sharp for q in questions]))
    return out


def _put(village, quiz, table, number):
    """Which answer they wrote down. If they've got it wrong, then it's one of the others."""
    question = quiz["questions"][number]
    if quiz["tables"][table]["right"][number]:
        return question["right"]
    return random.Random(f"put {village.seed} {quiz['day']} {table} {number}").choice([n for n in range(len(question["options"])) if n != question["right"]])


def _heard(village, quiz, number):
    """What somebody at another table has to say about it."""
    dice, question = random.Random(f"heard {village.seed} {quiz['day']} {number}"), quiz["questions"][number]
    tables = [t for t in quiz.get("tables", []) if all(i in village.people for i in t["who"])]
    if not tables:
        return ""
    table = dice.choice(tables)
    who, right = [village.people[i] for i in table["who"]], question["options"][question["right"]]
    mine = [p for p in who if p.name in question["text"]]
    kind = "knew" if mine and table["right"][number] else "right" if table["right"][number] else "wrong"
    # Six answers, and eight things to say, so that nobody says the same thing twice in a night.
    lines = random.Random(f"heard {village.seed} {quiz['day']} {kind}").sample(HEARD[kind], len(HEARD[kind]))
    return lines[number % len(lines)].format(a=(mine[0] if kind == "knew" else dice.choice(who)).first, right=right)


def look(village, number, table):
    """Have a look at what somebody else has put. You only get the one."""
    quiz = todays(village)
    if number != len(quiz["answers"]) or number >= len(quiz["questions"]) or not 0 <= table < len(quiz.get("tables", [])):
        raise ValueError("there’s nothing to look at")
    if quiz.get("looked"):
        raise ValueError("you’ve had your look")
    dice, there = random.Random(f"look {village.seed} {quiz['day']}"), [village.people[i] for i in quiz["tables"][table]["who"] if i in village.people]
    sharp = [p for p in there if {"nosy", "honest"} & set(p.traits)]
    seen = bool(sharp) and dice.random() < .6
    if seen:
        resident.noticed(village, sharp[0], -2, "{me} had a look at our answers, in the quiz")
    quiz["looked"] = dict(number=number, table=table, said=f"{sharp[0].first} saw you, and has put an arm round the paper." if seen else dice.choice(SEEN))
    return paper(village)


def _in_the_middle(name):
    """What a table is called, if it isn't at the beginning of the sentence."""
    return name.replace("The ", "the ", 1) if name.startswith("The ") else f"“{name}”"


def _faces(village, question):
    """If the answers are all people who live here, whose faces they are."""
    known = {p.name: p.id for p in village.living() if not p.guest}
    return [known[name] for name in question["options"]] if all(name in known for name in question["options"]) else None


def _how_they_did(village, quiz, done, score):
    """The other tables, so far, and where that leaves you."""
    tables = [dict(name=t["name"], who=[dict(id=i, name=village.people[i].name) for i in t["who"] if i in village.people], right=t["right"][:done], put=[_put(village, quiz, n, i) for i in range(done)]) for n, t in enumerate(quiz.get("tables", []))]
    return dict(tables=tables, place=1 + sum(sum(t["right"]) > score for t in tables), level=sum(sum(t["right"]) == score for t in tables))


def paper(village):
    """What the browser may see: right answers only for the questions already answered."""
    quiz = todays(village)
    done = len(quiz["answers"])
    questions = [dict(text=q["text"], options=q["options"], **(dict(right=q["right"], yours=quiz["answers"][i], heard=_heard(village, quiz, i)) if i < done else {}), pic=q.get("pic", ""), faces=None if q.get("pic") and i >= done else _faces(village, q))
                 for i, q in enumerate(quiz["questions"][:done + 1])]
    score = sum(q["right"] == a for q, a in zip(quiz["questions"], quiz["answers"]))
    finished = done == len(quiz["questions"])
    looked, host = quiz.get("looked"), next((p for p in village.living() if p.job == "landlord"), None)
    shown = dict(table=looked["table"], put=_put(village, quiz, looked["table"], looked["number"]), said=looked["said"]) if looked and looked["number"] == done and not finished else None
    return dict(host=host.id if host else "", looked=shown, can_look=bool(quiz.get("tables")) and not looked and not finished, questions=questions, of=len(quiz["questions"]), score=score, finished=finished, best=quiz["best"],
                **_how_they_did(village, quiz, done, score), verdict=words.QUIZ_VERDICTS[min(score, len(words.QUIZ_VERDICTS) - 1)] if finished else "")


def answer(village, number, choice):
    quiz = todays(village)
    if number != len(quiz["answers"]) or not number < len(quiz["questions"]) or not 0 <= choice < 4:
        raise ValueError("not that one")
    quiz["answers"].append(choice)
    result = paper(village)
    if result["finished"]:
        quiz["best"] = max(quiz["best"], result["score"])
        entrant = village.people[village.you["id"]] if village.you else None
        who = entrant.name if entrant else "Somebody nobody recognised"
        best = max(result["tables"], key=lambda t: sum(t["right"]), default=None)
        end = "" if not best else f" That was the best in the room, and {_in_the_middle(best['name'])} would like a recount." if result["place"] == 1 and not result["level"] else f" So did {_in_the_middle(best['name'])}, and nobody will say who won." if result["place"] == 1 else f" {best['name']} won, with {sum(best['right'])}, and have been unbearable."
        village.tell(f"{who} got {result['score']} out of {result['of']} in the quiz at the {village.names['pub'].removeprefix('The ')}. "
                     f"{words.QUIZ_GOSSIP[result['score'] * 2 // result['of']]}{end}", "quiz", 5, [entrant] if entrant else [])
    return paper(village)
