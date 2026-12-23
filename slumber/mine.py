"""
Reads my_village.py, the file of your own additions, and adds them to the lists
in words.py. Anything that does not make sense is explained and left out.
"""
import random
import traceback
from types import SimpleNamespace

from . import words
from .people import JOBS

WHERE = ["green", "pond", "pub", "shop", "bakery", "church", "hall", "field", "wood", "bridge", "allotments", "school", "farm", "home"]
# The name in my_village.py, and the lists in words.py that it belongs in.
SIMPLE = {"WOMENS_NAMES": [words.FEMALE, words.YOUNG_FEMALE], "MENS_NAMES": [words.MALE, words.YOUNG_MALE],
          "SURNAMES": [words.SURNAMES], "DOGS": [words.DOGS], "LETTERS": [words.LETTERS]}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
JOB_NAMES = {title: job for job, (title, *_) in JOBS.items()}

habits = []                    # from HABITS
rule = None                    # the what_next function, if there is one


def load(file):
    """Add everything in the file. Returns (what was added, what was wrong)."""
    global rule
    added, wrong, found = [], [], {}
    habits[:], rule = [], None
    if not file.exists():
        return added, wrong
    try:
        exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), found)
    except SyntaxError as problem:
        return added, [f"Python got stuck at line {problem.lineno} ({problem.msg}). Look there, and at the line above, "
                       "for a missing comma, bracket or speech mark."]
    except Exception as problem:
        line = traceback.extract_tb(problem.__traceback__)[-1].lineno
        return added, [f"Line {line} did not work: {problem}."]

    def items(name):
        value = found.get(name, [])
        if isinstance(value, (list, tuple)):
            return value
        wrong.append(f"{name} should be a list, in [square brackets].")
        return []

    for name, lists in SIMPLE.items():
        for item in items(name):
            if not isinstance(item, str) or not item.strip():
                wrong.append(f"{name}: {item!r} should be some words in \"speech marks\".")
            elif name == "LETTERS" and not _letter_works(item):
                wrong.append(f"LETTERS: \u201c{item[:40]}...\u201d may only use {{fact}} and {{name}} in curly brackets.")
            else:
                for words_list in lists:
                    if item not in words_list:
                        words_list.append(item)
                added.append(f"{name}: {item}")
    for item in items("PRESENTS"):
        if isinstance(item, (list, tuple)) and len(item) == 2 and all(isinstance(i, str) for i in item):
            words.GIFTS["anybody"].append(tuple(item))
            added.append(f"PRESENTS: {item[0]} ({item[1]})")
        else:
            wrong.append(f"PRESENTS: {item!r} should be two pieces of text in (round brackets).")
    for number, item in enumerate(items("MISHAPS"), 1):
        problem = _what_is_wrong(item)
        if problem:
            wrong.append(f"MISHAPS, number {number}: {problem}")
            continue
        words.INCIDENTS.append(dict(key=f"mine: {item['thing'][0]}", where=item["where"], did=list(item["did"]),
                                    thing=list(item["thing"]), mood=item.get("mood", 0)))
        added.append("MISHAPS: " + " / ".join(f"Somebody {d} {t}" for d, t in zip(item["did"], item["thing"])))
    for number, item in enumerate(items("HABITS"), 1):
        problem = _what_is_wrong_with_habit(item)
        if problem:
            wrong.append(f"HABITS, number {number}: {problem}")
            continue
        habits.append(dict(item))
        added.append(f"HABITS: {item['who']}, {item['doing']} ({item['where']}, {item['start']} to {item['end']}"
                     f"{', ' + ' and '.join(item['days']) if item.get('days') else ''})")
    if "what_next" in found:
        if callable(found["what_next"]):
            rule = found["what_next"]
            problem = _try_out(file)
            if problem:
                rule = None
                wrong.append(problem)
        else:
            wrong.append("what_next should be a function, beginning with def what_next(person, now):")
    return added, wrong


# ---------------------------------------------------------------------------
# Habits, and the function
# ---------------------------------------------------------------------------
def _what_is_wrong_with_habit(item):
    if not isinstance(item, dict):
        return "it should begin with dict( and end with )."
    for part in ("who", "where", "doing", "start", "end"):
        if part not in item:
            return f"it needs a \u2018{part}\u2019."
    if item["where"] not in WHERE + ["churchyard"]:
        return f"\u2018where\u2019 should be one of {', '.join(WHERE + ['churchyard'])}."
    if not all(isinstance(item[part], str) and item[part].strip() for part in ("who", "doing")):
        return "\u2018who\u2019 and \u2018doing\u2019 should be some words in \"speech marks\"."
    if " " not in item["who"] and item["who"] not in ("everybody", "children", "adults", *words.HOBBIES, *words.TRAITS, *JOBS, *JOB_NAMES):
        return f"there is no hobby, trait or job called {item['who']!r}. For one person, use their full name."
    if not all(isinstance(item[part], (int, float)) and 0 <= item[part] <= 24 for part in ("start", "end")) or item["start"] >= item["end"]:
        return "\u2018start\u2019 and \u2018end\u2019 should be hours from 0 to 24, with the start first."
    days = item.get("days", [])
    if not isinstance(days, (list, tuple)) or not all(day in DAYS for day in days):
        return "\u2018days\u2019 should be a list of days, such as [\"Tuesday\", \"Friday\"]."
    chance = item.get("chance", 0.5)
    if not isinstance(chance, (int, float)) or not 0 <= chance <= 1:
        return "\u2018chance\u2019 should be a number from 0 to 1."
    return ""


def _fits(who, person):
    if who in ("everybody", "children", "adults"):
        return who == "everybody" or (person.age < 16) == (who == "children")
    return who in (person.hobby, person.job, person.name, *person.traits) or JOB_NAMES.get(who, "-") == person.job


def _trouble(problem, file=None):
    """Say what went wrong in what_next, and which line to look at."""
    lines = [f.lineno for f in traceback.extract_tb(problem.__traceback__) if f.filename.endswith("my_village.py")]
    return f"what_next: line {lines[-1] if lines else '?'} did not work: {problem}. The village is managing without it."


def _ask(person, now):
    """What the function says, checked, because it is easy to give back something odd."""
    answer = rule(person, now)
    if answer is None:
        return None
    if not isinstance(answer, (tuple, list)) or len(answer) != 2 or not all(isinstance(part, str) and part for part in answer):
        raise ValueError(f"it gave back {answer!r}, instead of a place and what they are doing, or None")
    if answer[0] not in WHERE + ["churchyard"]:
        raise ValueError(f"there is nowhere called {answer[0]!r}")
    return answer[0], answer[1]


def _try_out(file):
    """Ask the function about a few hundred made-up people, so that most mistakes are found before the village opens."""
    dice = random.Random(1)
    for _ in range(300):
        person = SimpleNamespace(first="Olive", last="Crumb", name="Olive Crumb", age=dice.randint(3, 95), job=dice.choice(["", *JOBS]),
                                 hobby=dice.choice(list(words.HOBBIES)), traits=dice.sample(list(words.TRAITS), 2), mood=dice.uniform(-30, 30),
                                 dog=dice.choice(["", "Biscuit"]), place=dice.choice(["", *WHERE]))
        now = SimpleNamespace(hour=dice.uniform(6, 23), weekday=dice.choice(DAYS), day=dice.randint(1, 28), month=dice.randint(1, 12), year=2026,
                              weather=dice.choice(["clear", "cloud", "drizzle", "rain", "storm", "fog", "snow", "wind"]),
                              temperature=dice.randint(-5, 28), dark=dice.random() < 0.4, christmas=dice.random() < 0.2)
        try:
            _ask(person, now)
        except Exception as problem:
            return _trouble(problem)
    return ""


def suggest(village, person):
    """Whether my_village.py has any ideas about what this person should do now. Returns (place, doing), or None."""
    global rule
    if not habits and not rule:
        return None                              # and no dice are rolled, so nothing else changes
    today, hour = village.today(), village.minute % 1440 / 60
    weekday = DAYS[today.weekday()]
    # A copy, so that nothing written in my_village.py can damage the real person.
    about = SimpleNamespace(first=person.first, last=person.last, name=person.name, age=person.age(today), job=person.job, hobby=person.hobby,
                            traits=list(person.traits), mood=person.mood, dog=person.dog, place="home" if person.place == person.home else person.place)
    idea = None
    if rule:
        now = SimpleNamespace(hour=hour, weekday=weekday, day=today.day, month=today.month, year=today.year, weather=village.sky(),
                              temperature=village.weather["temp"], dark=village.is_dark(), christmas=(today.month, today.day) == (12, 25))
        try:
            idea = _ask(about, now)
        except Exception as problem:
            print(f"In my_village.py - {_trouble(problem)}")
            rule = None
    for habit in habits:
        if idea:
            break
        if habit["start"] <= hour < habit["end"] and (not habit.get("days") or weekday in habit["days"]) and _fits(habit["who"], about) \
                and village.rng.random() < habit.get("chance", 0.5):
            idea = habit["where"], habit["doing"]
    return idea and (person.home if idea[0] == "home" else idea[0], idea[1])


def _letter_works(text):
    try:
        text.format(fact="", name="")
        return True
    except (KeyError, ValueError, IndexError, AttributeError):
        return False


def _what_is_wrong(item):
    if not isinstance(item, dict):
        return "it should begin with dict( and end with )."
    if item.get("where") not in WHERE:
        return f"\u2018where\u2019 should be one of {', '.join(WHERE)}."
    for part in ("did", "thing"):
        value = item.get(part)
        if not isinstance(value, (list, tuple)) or len(value) != 4 or not all(isinstance(v, str) for v in value):
            return f"\u2018{part}\u2019 should be a list of exactly four pieces of text."
    mood = item.get("mood", 0)
    if not isinstance(mood, (int, float)) or not -15 <= mood <= 15:
        return "\u2018mood\u2019 should be a number from -15 to 15."
    return ""
