"""
The go-between. Two people aren't speaking, so they've got to do it through you.

One of them gives you a message for the other, and it's never a nice one. You're allowed to leave words
out, but you can't add any, or move them about. "I would not cross the road to help you" is a much better
message if you've got a bad memory for the third word.

What each message can be turned into is all written down here, in MESSAGES, and how well it goes down. If
what's left doesn't make sense, nobody passes it on, and it doesn't count against you.
"""
import random
import re

from . import resident

ROUNDS, NEEDED = 5, 6                    # how many messages there are, and how much they have to have liked them
ENOUGH, KEEPS = 4, 40                    # how many to get speaking again for a gold star, and how many good ones are remembered
LOVELY, FAIR, AS_IT_WAS, WORSE = 2, 1, -1, -2
# The message, and then everything that it's any use as. {cause} is whatever it was that they fell out over, and it counts as one word.
# They're known by their numbers, so new ones go at the end.
MESSAGES = [
    ("I would not cross the road to help you with anything",
     {2: ["I would cross the road to help you with anything", "I would cross the road to help you", "I would help you with anything", "I would help you"],
      -2: ["I would not help you with anything", "I would not help you"]}),
    ("I am not sorry about {cause}",
     {2: ["I am sorry about {cause}", "I am sorry"],
      -2: ["I am not sorry"]}),
    ("You can have your ladder back when pigs fly",
     {2: ["You can have your ladder back", "You can have your ladder"],
      1: ["You can have pigs", "You can fly", "Have your ladder back"]}),
    ("I never want to see your face at my door again",
     {2: ["I want to see your face at my door again", "I want to see your face again", "I want to see your face at my door", "I want to see your face"],
      1: ["I want to see your door"],
      -2: ["I never want to see your face again", "I never want to see your face"]}),
    ("Everybody says that your crumble is good for mending roads",
     {2: ["Everybody says that your crumble is good", "Everybody says your crumble is good", "Your crumble is good"],
      1: ["Everybody is good"],
      -2: ["Your crumble is mending roads"]}),
    ("I was wrong to think that you had any manners",
     {2: ["I was wrong"],
      1: ["I think that you had manners", "I think you had manners"]}),
    ("You were right at the bottom of the list of people I would ask to tea",
     {2: ["You were right"],
      1: ["You were at the list of people I would ask to tea"],
      -2: ["You were at the bottom of the list", "You were at the bottom", "You were right at the bottom"]}),
    ("The best thing about this street is your singing stopping at ten",
     {2: ["The best thing about this street is your singing", "The best thing is your singing"],
      -2: ["The best thing is your singing stopping"]}),
    ("I miss the days when you lived nowhere near me",
     {2: ["I miss you", "I miss the days when you lived near me"],
      1: ["I miss the days"],
      -2: ["I miss the days when you lived nowhere"]}),
    ("It was kind of you to show everybody how not to park",
     {2: ["It was kind of you", "It was kind of you to show everybody"],
      1: ["It was kind of you to show everybody how to park", "It was kind of you to park", "It was kind"]}),
    ("I hope you and your dog have a lovely time somewhere else for good",
     {2: ["I hope you and your dog have a lovely time", "I hope you have a lovely time", "I hope you and your dog have a lovely time somewhere"],
      1: ["Have a lovely time"],
      -2: ["I hope you have a lovely time somewhere else"]}),
    ("You are the last person I would ever ask for help",
     {2: ["You are the person I would ask for help", "You are the person I would ask", "You are the person I would ever ask for help"],
      1: ["You are the person"],
      -2: ["You are the last person I would ask for help", "You are the last person I would ask"]}),
    ("I have always thought of you as a friend of the devil",
     {2: ["I have always thought of you as a friend", "I thought of you as a friend", "I have thought of you as a friend", "I thought of you", "I have always thought of you", "I have thought of you"],
      -2: ["I have always thought of you as the devil", "I thought of you as the devil", "I have thought of you as the devil"]}),
    ("People like you pretending to be nice make me ill",
     {2: ["People like you"],
      1: ["People like me"],
      -2: ["People like you make me ill", "You make me ill", "People make me ill"]}),
    ("I love your garden gnome about as much as I love toothache",
     {2: ["I love your garden gnome", "I love your garden", "I love your gnome"],
      1: ["I love toothache"],
      -2: ["I love your garden as much as toothache", "I love your garden gnome as much as toothache"]}),
    ("Your hat would look good on a bonfire",
     {2: ["Your hat would look good"]}),
    ("I forgive you for nothing and I will remember it for ever",
     {2: ["I forgive you", "I forgive you for ever", "I forgive you and I will remember it for ever", "I forgive you and I will remember it"],
      -2: ["I will remember it for ever", "I will remember it", "I forgive nothing"]}),
    ("Come round any time you like and I will hide behind the sofa",
     {2: ["Come round any time you like", "Come round any time", "Come round", "Come any time you like", "Come any time"],
      1: ["Come round and hide behind the sofa", "Come and hide behind the sofa"],
      -2: ["Come round and I will hide", "I will hide behind the sofa"]}),
    ("You make the best excuses for bad cakes that I have ever known",
     {2: ["You make the best cakes that I have ever known", "You make the best cakes", "You make the best cakes that I have known", "You make the best cakes I have ever known", "You make the best cakes I have known"],
      1: ["You make cakes"],
      -2: ["You make bad cakes", "You make the best bad cakes that I have ever known", "You make the best bad cakes", "You make excuses for bad cakes", "You make excuses"]}),
    ("Thank you for absolutely nothing except a headache",
     {2: ["Thank you"],
      -2: ["Thank you for absolutely nothing", "Thank you for nothing", "Thank you for a headache"]}),
    ("I would like to borrow your lawnmower and drive it into the pond with you on it",
     {2: ["I would like you", "I like you", "I would like to drive with you"],
      1: ["I would like to borrow your lawnmower", "I would like to borrow your pond", "I like your lawnmower", "I like your pond", "I would like to borrow you"],
      -2: ["I would like to drive into the pond with you", "I would like to drive into you"]}),
    ("It is not too late to say that it was all your fault",
     {2: ["It is not too late", "It is not your fault", "It is not all your fault"],
      1: ["It is not too late to say it"],
      -2: ["It is too late", "It was all your fault", "It was your fault", "It is your fault", "It is all your fault"]}),
    ("I would be happy to talk to you if you were a hat stand",
     {2: ["I would be happy to talk to you", "I would be happy to talk", "I would talk to you"],
      1: ["I would be happy"],
      -2: ["I would be happy to talk to a hat stand", "I would talk to a hat stand", "I would be happy if you were a hat stand"]}),
    ("I can not forget the day we met and believe me I have tried",
     {2: ["I can not forget the day we met", "I can not forget the day"],
      1: ["Believe me", "Believe me I have tried", "I have tried"],
      -2: ["I can forget the day we met", "I forget the day we met"]}),
    ("There is always a place for you at the back of the queue",
     {2: ["There is always a place for you", "There is a place for you"],
      1: ["There is always a place", "There is always a queue"],
      -2: ["There is a place for you at the back"]}),
    ("My door is always open so that I can shout at you",
     {2: ["My door is always open", "My door is open"],
      -2: ["My door is open so I can shout", "I can shout at you"]}),
    ("You should be proud of yourself for getting everything so wrong",
     {2: ["You should be proud of yourself", "You should be proud", "Be proud of yourself"],
      1: ["You should be yourself", "Be yourself"]}),
    ("I could eat your jam all day if I had lost a bet",
     {2: ["I could eat your jam all day", "I could eat your jam"],
      1: ["I could eat all day"]}),
    ("You are a wonder that nobody has ever understood or wanted to",
     {2: ["You are a wonder"],
      1: ["You are a wonder that nobody has understood", "You are a wonder that nobody has ever understood", "You are understood"],
      -2: ["You are a wonder that nobody wanted", "You are a wonder that nobody has ever wanted", "You are a wonder that nobody has wanted"]}),
    ("It is a pity that you are not going further away",
     {2: ["It is a pity that you are going away", "It is a pity that you are going", "It is a pity you are going away", "It is a pity you are going", "It is a pity that you are going further away", "It is a pity you are going further away"],
      -2: ["It is a pity", "It is a pity that you are not going", "It is a pity you are not going", "It is a pity that you are not going away", "It is a pity you are not going away"]}),
    ("Let us agree to disagree until one of us moves",
     {2: ["Let us agree"],
      1: ["Let us agree until one of us moves"],
      -2: ["Let us disagree"]}),
    ("I will never say another nice word to you as long as I live",
     {2: ["I will say another nice word to you", "I will say another nice word", "I will say another nice word to you as long as I live"],
      1: ["I will say another word to you", "I will live", "I live"],
      -2: ["I will never say another word to you", "I will never say another word", "I will never say another word to you as long as I live"]}),
    ("You are as welcome in my house as a blocked drain",
     {2: ["You are welcome in my house", "You are welcome"],
      1: ["You are in my house"],
      -2: ["You are a blocked drain", "You are a drain"]}),
    ("I would sooner eat my own hat than have dinner with you",
     {2: ["I would sooner have dinner with you", "I would have dinner with you"],
      1: ["I would eat dinner with you", "I would eat with you"],
      -2: ["I would sooner eat you", "I would eat you", "I would sooner eat my own dinner"]}),
    ("Perhaps we were both wrong but you were wrong first",
     {2: ["Perhaps we were both wrong", "We were both wrong", "Perhaps we were wrong", "We were wrong"],
      -2: ["You were wrong", "Perhaps you were wrong", "You were wrong first"]}),
    ("I have kept every letter you sent me for lighting the fire",
     {2: ["I have kept every letter you sent me", "I have kept every letter", "I kept every letter you sent me", "I kept every letter"],
      1: ["I have the fire"]}),
    ("I heard your trombone last night and thought that something wonderful had died",
     {2: ["I heard something wonderful"],
      1: ["I heard your trombone last night", "I heard your trombone"],
      -2: ["Your trombone had died"]}),
    ("You have always been very good at making other people cross",
     {2: ["You have always been very good", "You have always been good", "You have been very good", "You have been good"],
      1: ["You have always been good at making people"],
      -2: ["You have always been very cross", "You have been very cross", "You have always been cross", "You have been cross"]}),
    ("If you were any more charming the milk would go off",
     {2: ["You were charming"],
      1: ["If you were charming the milk would go"],
      -2: ["You were off"]}),
    ("I would give anything to see you smile and fall in the duck pond",
     {2: ["I would give anything to see you smile", "I would give anything to see you"],
      1: ["I would give you the duck", "I would see you in the pond"],
      -2: ["I would give anything to see you fall in the duck pond", "I would give anything to see you in the duck pond", "I would give anything to see you fall"]}),
]
# How it went down. Each of them is used once before any of them comes round again.
HEARD = {
    2: ["{first} went quiet, and then said that it was the pollen.", "“Did {other} say that?” said {first}. “{other}? With the elbows?”", "{first} asked you to say it again, a bit slower.", "“Well,” said {first}, and had to sit down on the wall.", "{first} is going to write that down.", "“I always said that {other} was all right,” said {first}, who never has."],
    1: ["“That’s not like {other},” said {first}. “Is anything the matter?”", "{first} thought about that, and couldn’t find anything wrong with it.", "“Hm,” said {first}, but it was one of the better ones.", "{first} nodded, in a puzzled way."],
    -1: ["You passed it on exactly as it was. {first} has gone the colour of a postbox.", "“Oh, did {other}?” said {first}. “Did {other} really?”", "{first} has shut the window. Then {first} opened it, so as to shut it harder."],
    -2: ["You’ve somehow made it worse. {first} would like a word with {other}, and it isn’t a nice one.", "“I see,” said {first}, in the voice that’s for wasps.", "{first} said something back, but it can’t be passed on, and there’d be nothing left if you tried."],
}


def _words(text, cause):
    """The message as a list of words. Whatever it was all about stays in one piece."""
    cause = re.sub(r"^an? ", "the ", cause)
    return [cause if word == "{cause}" else word for word in text.split()]


def _plain(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def worth(number, keep):
    """How well it goes down, if you only pass on these words. None is for when it doesn't make sense."""
    text, out = MESSAGES[number]
    said = _plain(" ".join(text.split()[n] for n in keep))
    if said == _plain(text):
        return AS_IT_WAS
    return next((score for score, ways in out.items() if said in [_plain(way) for way in ways]), None)


def best(number):
    return max(MESSAGES[number][1])


def _book(village):
    return dict(dict(now=None, sulking={}, mended=0, deck=0, kept=[]), **(village.gobetween or {}))


def _key(a, b):
    return "|".join(sorted((a, b)))


def pairs(village):
    """Who isn't speaking. If everybody is, then it's the people who only just are."""
    def about(p):
        return p and p.alive and not (p.dog or p.you or p.guest or p.visiting or p.left)
    found = []
    for key, bond in sorted(village.bonds.items(), key=lambda pair: (-pair[1]["since"], pair[0])):
        a, b = (village.people.get(who) for who in key.split("|"))
        if bond["kind"] == "feud" and about(a) and about(b):
            found.append(dict(a=a.id, b=b.id, feud=True, cause=bond.get("cause") or "something", days=(village.minute - bond["since"]) // 1440))
    found = found[:4]
    grown = sorted((p for p in village.living() if about(p) and village.is_adult(p)), key=lambda p: int(p.id[1:]))
    cool = sorted((a.relations.get(b.id, 0) + b.relations.get(a.id, 0), a.id, b.id) for n, a in enumerate(grown) for b in grown[n + 1:] if not village.related(a, b) and _key(a.id, b.id) not in village.bonds)
    for _, a, b in cool:
        if len(found) >= 3:
            break
        if not any({a, b} & {one["a"], one["b"]} for one in found):
            cause = random.Random(f"cool {village.seed} {a} {b}").choice(["the bins", "a wheelbarrow", "somebody’s leaves", "the church flowers", "what was said about the trifle", "a cat"])
            found.append(dict(a=a, b=b, feud=False, cause=cause, days=0))
    return found


def _sulking(village, book, one):
    return book["sulking"].get(_key(one["a"], one["b"])) == village.minute // 1440


def start(village, which):
    book, found = _book(village), pairs(village)
    if type(which) is not int or not 0 <= which < len(found):
        raise ValueError("they’re speaking already")
    one = found[which]
    if _sulking(village, book, one):
        raise ValueError("neither of them will come to the door today. Try them tomorrow")
    # The whole lot goes round once, in an order of its own, before anybody hears the same one twice.
    order = list(range(len(MESSAGES)))
    chosen = []
    while len(chosen) < ROUNDS:
        turn, place = divmod(book["deck"], len(order))
        number = random.Random(f"between {village.seed} {turn}").sample(order, len(order))[place]
        book["deck"] += 1
        if number not in chosen:
            chosen.append(number)
    village.gobetween = dict(book, now=dict(one, messages=chosen, passed=[], over=False, well=False, end=""))


def pass_on(village, turn, keep):
    """Say it, or as much of it as you'd like to. Says whether it made any sense."""
    book = _book(village)
    now = book["now"]
    if not now or now["over"]:
        raise ValueError("nobody’s given you a message")
    if type(turn) is not int or turn != len(now["passed"]):
        raise ValueError("you’ve passed that one on already")
    number = now["messages"][turn]
    words = _words(MESSAGES[number][0], now["cause"])
    if type(keep) is not list or any(type(n) is not int or not 0 <= n < len(words) for n in keep) or any(a >= b for a, b in zip(keep, keep[1:])):
        raise ValueError("you can only leave words out")
    if not keep:
        raise ValueError("you’ve got to say something")
    score = worth(number, keep)
    if score is None:
        return False
    a, b = village.people[now["a"]], village.people[now["b"]]
    teller, hearer = (b, a) if turn % 2 else (a, b)
    dice = random.Random(f"heard {village.seed} {book['deck']} {turn}")
    used = [one["how"] for one in now["passed"]]
    lines = [n for n in range(len(HEARD[score])) if [score, n] not in used] or list(range(len(HEARD[score])))
    n = dice.choice(lines)
    said = " ".join(words[i] for i in keep)
    said = said[0].upper() + said[1:] + "."
    passed = now["passed"] + [dict(number=number, keep=keep, said=said, score=score, how=[score, n], to=hearer.id, reply=HEARD[score][n].format(first=hearer.first, other=teller.first))]
    now = dict(now, passed=passed)
    if score == LOVELY:
        book["kept"] = (book["kept"] + [dict(said=said, by=teller.name, id=teller.id)])[-KEEPS:]
    book["now"] = now
    if len(passed) == ROUNDS:
        _finish(village, book, now, a, b)
    village.gobetween = book
    return True


def _finish(village, book, now, a, b):
    total = sum(one["score"] for one in now["passed"])
    now["over"], now["well"] = True, total >= NEEDED
    if not now["well"]:
        book["sulking"] = {_key(a.id, b.id): village.minute // 1440, **{k: day for k, day in book["sulking"].items() if day == village.minute // 1440}}
        now["end"] = f"They’ve each gone in, and shut the door. You could try again tomorrow, when it’s worn off." if total < 3 else "They very nearly looked at each other. It’s worth another try tomorrow."
        return
    book["mended"] += 1
    key, was = _key(a.id, b.id), book["mended"] - 1
    if village.bonds.get(key, {}).get("kind") == "feud":
        del village.bonds[key]
    for one, other in ((a, b), (b, a)):
        one.relations[other.id] = max(one.relations.get(other.id, 0) + 30, 25)
        if village.you:
            resident.noticed(village, one, 8, "{me} got everybody speaking again")
    now["end"] = f"They came out at the same time, and met at the gate. Each of them thinks that the other one said sorry first, and you’re the only person who knows. {a.first} has asked {b.first} in for a cup of tea."
    if now["feud"]:
        village.tell(f"{a.name} and {b.name} are speaking again, after {now['cause']}. Each of them says that the other one has got a lovely way with words.", "friendship", 6, [a, b])
    else:
        village.tell(f"{a.name} and {b.name} have been seen talking over a gate, for longer than it takes to say good morning.", "friendship", 4, [a, b])
    if was < ENOUGH <= book["mended"]:
        village.tell("Somebody has been going from door to door, saying nice things on behalf of other people. The vicar would like to know how it’s done.", "village", 4, [])


def stop(village):
    book = _book(village)
    if book["now"]:
        now = book["now"]
        if now["passed"] and not now["over"]:                 # you can't start again just because it's going badly
            book["sulking"] = {**book["sulking"], _key(now["a"], now["b"]): village.minute // 1440}
        village.gobetween = dict(book, now=None)


def tally(village):
    book = _book(village)
    return book["mended"], book["mended"] >= ENOUGH


def page(village):
    book = _book(village)
    now = book["now"]

    def who(key):
        p = village.people[key]
        return dict(id=p.id, name=p.name, first=p.first)
    if now:
        turn = len(now["passed"])
        shown = dict(a=who(now["a"]), b=who(now["b"]), feud=now["feud"], cause=now["cause"], over=now["over"], well=now["well"], end=now["end"], turn=turn, rounds=ROUNDS, needed=NEEDED, score=sum(one["score"] for one in now["passed"]),
                     passed=[dict(said=one["said"], score=one["score"], reply=one["reply"], original=" ".join(_words(MESSAGES[one["number"]][0], now["cause"])) + ".", best=best(one["number"]) == one["score"], by=who(now["b"] if n % 2 else now["a"])) for n, one in enumerate(now["passed"])],
                     words=None if now["over"] else _words(MESSAGES[now["messages"][turn]][0], now["cause"]))
    return dict(now=shown if now else None, pairs=[dict(a=who(one["a"]), b=who(one["b"]), feud=one["feud"], cause=one["cause"], days=one["days"], sulking=_sulking(village, book, one)) for one in pairs(village)],
                mended=book["mended"], enough=ENOUGH, kept=book["kept"][::-1])
