"""
Reads my_village.py, the file of your own additions, and adds them to the lists
in words.py. Anything that does not make sense is explained and left out.
"""
import traceback

from . import words

WHERE = ["green", "pond", "pub", "shop", "bakery", "church", "hall", "field", "wood", "bridge", "allotments", "school", "farm", "home"]
# The name in my_village.py, and the lists in words.py that it belongs in.
SIMPLE = {"WOMENS_NAMES": [words.FEMALE, words.YOUNG_FEMALE], "MENS_NAMES": [words.MALE, words.YOUNG_MALE],
          "SURNAMES": [words.SURNAMES], "DOGS": [words.DOGS], "LETTERS": [words.LETTERS]}


def load(file):
    """Add everything in the file. Returns (what was added, what was wrong)."""
    added, wrong, found = [], [], {}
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
    return added, wrong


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
