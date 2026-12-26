"""
The number 12, with you on it.

It goes round the other villages and comes back. At each stop some people get off, and some get on, and most
of them have brought something with them that ought not to be on a bus. At the end the conductor, who has been
asleep, asks you three questions about it.

There are three buses a day, and each stops at more places than the one before. Every question has just one
right answer among the ones that are offered, because the other answers are all wrong for this particular ride.
"""
import random

from . import traffic, words

DAY = 1440
STOPS = (4, 5, 6)              # how many places each of the three buses stops at
FEWEST, MOST = (5, 7, 9), (7, 10, 12)       # how many people get on
QUESTIONS = 3
# What they have got with them, and how it is said.
THINGS = {"hen": "a hen", "ladder": "a ladder", "cake": "a cake", "tuba": "a tuba", "fish": "a very large fish", "lamp": "a standard lamp", "clock": "a clock", "goose": "a goose", "oar": "one oar", "plant": "a tomato plant", "bucket": "a bucket"}
RESULTS = ["None of them were right. The conductor asks whether you were on this bus.", "One was right. The conductor writes it down as a draw.", "Two were right. The conductor is impressed, and hides it.",
           "All three were right. The conductor would like to know if you’re looking for a job."]
NEWS = ["{you} went all the way round on the last bus, and could tell the conductor everything that had got on it.", "{you} has been asked by the bus company to describe a goose. It was their goose."]


def _looks(person):
    return f"the {person['height']} one in {person['coat']}, with {person['hat']}"


def _on(events, upto):
    """Who is still aboard after so many stops."""
    aboard = []
    for event in events[:upto]:
        aboard = [n for n in aboard if n not in event["off"]] + event["on"]
    return aboard


def _attempt(seed, go):
    """Everything that happens on one bus: who the people are, and who gets on and off at each stop."""
    dice, stops = random.Random(f"number 12 {seed}"), STOPS[go]
    places = dice.sample(words.RIVALS, stops)
    dressed = [(coat, hat) for coat in words.COATS for hat in words.HATS]
    dice.shuffle(dressed)
    things = list(THINGS)
    dice.shuffle(things)
    people, events = [], []
    for n, place in enumerate(places):
        aboard, off = _on(events, n), []
        if n:
            off = dice.sample(aboard, min(len(aboard), dice.choice((1, 1, 2) if n < stops - 1 else (1, 2))))
        on = []
        for _ in range(dice.choice((2, 3) if n < 2 else (1, 1, 2, 3) if n < stops - 1 else (0, 1))):
            coat, hat = dressed.pop()
            on.append(len(people))
            people.append(dict(coat=coat, hat=hat, height=dice.choice(("short", "middling", "tall")), face=dice.randrange(900), thing=things.pop() if things and dice.random() < .75 else ""))
        events.append(dict(place=place, off=off, on=on))
    return dict(people=people, events=events)


def _asked(seed, ride):
    """Three things to be asked, each as (the question, the answers offered, which of them is right)."""
    dice, people, events = random.Random(f"tickets {seed}"), ride["people"], ride["events"]
    left = _on(events, len(events))
    places = [e["place"] for e in events]
    got_on = {n: e["place"] for e in events for n in e["on"]}
    got_off = {n: e["place"] for e in events for n in e["off"]}
    carried = [n for n, p in enumerate(people) if p["thing"]]
    found = []

    def ask(text, right, wrong):
        wrong = [w for w in dict.fromkeys(wrong) if w != right]
        dice.shuffle(wrong)
        options = wrong[:3] + [right]
        if len(options) < 3:
            return
        dice.shuffle(options)
        found.append((text, options, options.index(right)))

    count = len(left)
    options = [str(n) for n in range(max(0, count - dice.randrange(4)), count + 9)][:4]
    found.append(("How many people are still on the bus, not counting you, me and the driver?", options, options.index(str(count))))
    kinds = ["where", "who", "what", "off", "still"]
    dice.shuffle(kinds)
    used = set()
    for kind in kinds:
        spare = [n for n in carried if n not in used]
        if kind == "where" and spare:
            n = dice.choice(spare)
            ask(f"Where did {_the(people[n]['thing'])} get on?", got_on[n], places)
        elif kind == "who" and spare:
            n = dice.choice(spare)
            ask(f"Who had {_the(people[n]['thing'])}?", _looks(people[n]), [_looks(p) for p in people])
        elif kind == "what" and spare:
            n = dice.choice(spare)
            ask(f"What did {_looks(people[n])}, have with them?", THINGS[people[n]["thing"]], [THINGS[people[m]["thing"]] for m in carried])
        elif kind == "off" and [m for m in spare if m in got_off]:
            n = dice.choice([m for m in spare if m in got_off])
            ask(f"Where did {_the(people[n]['thing'])} get off?", got_off[n], places)
        elif kind == "still" and [m for m in spare if m in left] and len([m for m in carried if m in got_off]) >= 2:
            n = dice.choice([m for m in spare if m in left])
            ask("Which of these is still on the bus?", THINGS[people[n]["thing"]], [THINGS[people[m]["thing"]] for m in carried if m in got_off])
        else:
            continue
        used.add(n)
    return [found[0]] + found[1:QUESTIONS]


def _whole(village, day, go):
    """A ride and its questions. Now and then there is too little to ask about, or too much to remember, and that bus is sent back."""
    for turn in range(200):
        seed = f"{village.seed} {day} {go} {turn}"
        ride = _attempt(seed, go)
        asked = _asked(seed, ride)
        if len(asked) == QUESTIONS and FEWEST[go] <= len(ride["people"]) <= MOST[go]:
            break
    return ride, asked


def make(village, day, go):
    return _whole(village, day, go)[0]


def questions(village, day, go):
    return _whole(village, day, go)[1]


def _the(thing):
    return {"fish": "the very large fish", "oar": "the oar", "lamp": "the standard lamp", "plant": "the tomato plant"}.get(thing, f"the {thing}")


def _now(village):
    """Today’s page of the book, without writing anything down. A bus that you are on is still that bus, however many days go by."""
    day, book = village.minute // DAY, village.ride or dict(rides=0, right=0, full=0, told=-99)
    return dict(book) if book.get("day") == day or book.get("aboard") else dict(book, day=day, go=0, aboard=False, asking=False, marks=[])


def page(village):
    now = _now(village)
    found = dict(day=now["day"], go=now["go"], of=len(STOPS), asking=now["asking"], marks=now["marks"], rides=now["rides"], right=now["right"], full=now["full"], done=now["go"] >= len(STOPS))
    if found["done"]:
        return found
    if now["asking"]:
        return dict(found, questions=[dict(text=text, options=options) for text, options, _ in questions(village, now["day"], now["go"])])
    ride = make(village, now["day"], now["go"])
    found["extra"] = not traffic._runs(village, "bus")                        # it isn’t in the timetable
    return dict(found, people=[dict(p, name=THINGS.get(p["thing"], "")) for p in ride["people"]], events=ride["events"])


def _checked(village, day, go):
    now = _now(village)
    if type(day) is not int or type(go) is not int or day != now["day"]:
        raise ValueError("that bus went yesterday")
    if now["go"] >= len(STOPS):
        raise ValueError("that was the last bus. There are some more tomorrow")
    if go != now["go"]:
        raise ValueError("that isn’t this bus")
    return now


def board(village, day, go):
    """Get on. It won’t go without you now, even if it is still going at midnight."""
    now = _checked(village, day, go)
    now["aboard"] = True
    village.ride = now
    return page(village)


def arrive(village, day, go):
    """It is back at the green, and there is no more looking out of the window."""
    now = _checked(village, day, go)
    if not now["aboard"]:
        raise ValueError("you aren’t on it")
    now["asking"] = True
    village.ride = now
    return page(village)


def answer(village, day, go, answers):
    now = _checked(village, day, go)
    if not now["asking"]:
        raise ValueError("the conductor hasn’t woken up yet")
    asked = questions(village, day, go)
    if type(answers) is not list or len(answers) != len(asked) or any(type(a) is not int or not 0 <= a < len(options) for a, (_, options, _) in zip(answers, asked)):
        raise ValueError("you haven’t answered all of them")
    right = sum(a == best for a, (_, _, best) in zip(answers, asked))
    last, perfect = go == len(STOPS) - 1, right == len(asked)
    now.update(go=go + 1, aboard=False, asking=False, marks=now["marks"] + [right], rides=now["rides"] + 1, right=now["right"] + right, full=now["full"] + (last and perfect))
    if last and perfect and day - now["told"] >= 10:
        now["told"] = day
        you = village.people[village.you["id"]] if village.you else None
        village.tell(random.Random(f"depot {village.seed} {day}").choice(NEWS).format(you=you.name if you else "Somebody"), "village", 4, [you] if you else [])
    village.ride = now
    return dict(page(village), said=RESULTS[right], result=[dict(text=text, yours=options[a], best=options[best], right=a == best) for a, (text, options, best) in zip(answers, asked)])
