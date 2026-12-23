"""
The quiz: six questions about your own village, once a village day.

The answers are all things you could have found out by watching, clicking on
people, or reading the news. Nobody has written them down for you.
"""
from . import ghosts, gossip, words
from .people import JOBS

DAY = 1440
ROUND = 6


def _choices(rng, right, wrong):
    """One right answer and three wrong ones, shuffled. None if there are not enough wrong ones."""
    wrong = [w for w in dict.fromkeys(wrong) if w != right]
    if len(wrong) < 3:
        return None
    options = rng.sample(wrong, 3) + [right]
    rng.shuffle(options)
    return dict(options=options, right=options.index(right))


def _possible(village):
    """Every question that could be asked today: (kind, question, right answer, wrong answers)."""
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
            _, text, right, wrong = rng.choice([p for p in possible if p[0] == kind])
            choices = _choices(rng, right, wrong)
            if choices:
                questions.append(dict(text=text, **choices))
        best = village.quiz["best"] if village.quiz else 0
        village.quiz = dict(day=day, questions=questions, answers=[], best=best)
    return village.quiz


def paper(village):
    """What the browser may see: right answers only for the questions already answered."""
    quiz = todays(village)
    done = len(quiz["answers"])
    questions = [dict(text=q["text"], options=q["options"], **(dict(right=q["right"], yours=quiz["answers"][i]) if i < done else {}))
                 for i, q in enumerate(quiz["questions"][:done + 1])]
    score = sum(q["right"] == a for q, a in zip(quiz["questions"], quiz["answers"]))
    finished = done == len(quiz["questions"])
    return dict(questions=questions, of=len(quiz["questions"]), score=score, finished=finished, best=quiz["best"],
                verdict=words.QUIZ_VERDICTS[min(score, len(words.QUIZ_VERDICTS) - 1)] if finished else "")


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
        village.tell(f"{who} got {result['score']} out of {result['of']} in the quiz at the {village.names['pub'].removeprefix('The ')}. "
                     f"{words.QUIZ_GOSSIP[result['score'] * 2 // result['of']]}", "quiz", 5, [entrant] if entrant else [])
    return paper(village)
