"""Saying goodbye.

You've been round to see somebody, and it was very nice, and now you'd like to go home. It's five steps from the sofa to the gate, and it
can take all evening. They say something, and you have to say or do the right thing back. Nobody can leave in the middle of a story.
When there's a gap you can slap your knees and say "Right", which is how it has always been done. If you're offered another cup, then
you have to refuse it. And so on, past the coats and down the path.

There are also two things that you can only try once: looking at the clock, and saying that you've left something in the oven. They work on
some sorts of people, and hurt the feelings of others, and nosy people know perfectly well that there's nothing in your oven.

A perfect goodbye always gets you out in time: there are never more than three stories, and there are ten minutes.
"""
import random

from . import resident

DAY = 1440
VISITS, NEED = 3, 5                  # how many people would have you round in a day, and how many good goodbyes for the star
MINUTES, STEPS, STORIES, FEELINGS = 10, 5, 3, 3
MOVES = ("right", "laugh", "no", "fine", "take", "round", "clock", "oven")
ONCE = ("clock", "oven")
ANSWER = {"story": "laugh", "pause": "right", "offer": "no", "question": "fine", "before": "take", "sad": "round"}
# How likely each of them is, for anybody, and then what each sort of person does more of.
USUAL = {"story": 3, "pause": 3, "offer": 2, "question": 2, "before": 2, "sad": 1}
MORE = {"chatty": "story", "nosy": "question", "kind": "offer", "grumpy": "pause", "shy": "sad", "proud": "story", "dreamy": "pause", "tidy": "before", "daring": "story", "honest": "question", "early": "pause", "nightowl": "offer"}

LINES = {
    "story": [
        "And the man said, “That’s not a marrow,” and I said, “Well, what is it, then?”, and he went ever so quiet, and then he said…", "So there I was, up the ladder, with the bucket, and who should come round the corner but…",
        "This was the other one, mind, not the one with the leg. Anyway, the one with the leg comes in, and she says…", "You’ll like this. It was raining, and it was a Tuesday. No, I tell a lie. It was a Wednesday, because the bins…",
        "Of course, in those days you could take a goose on the bus. So we’re sitting there, and the goose looks at the driver…", "I said to the vicar, I said, “You can’t put that there.” And do you know where he’d put it? Well…",
        "We’d got as far as Upper Muttering when the wheel came off. Only the one. So my cousin gets out, and…", "It was wrapped in newspaper, and it was still warm. I thought, hello. So I unwrapped one end of it, and…",
    ],
    "pause": ["Anyway.", "So there we are.", "Well. That’s that, I suppose.", "Mm. Yes. Still.", "It’s getting dark earlier. Or later. One of them.", "Oh well. Mustn’t grumble."],
    "offer": ["There’s another cup in the pot.", "You’ll have a slice of this, won’t you? It only wants eating.", "I’ve just put the kettle on.", "There’s a crumpet with nobody’s name on it.", "You’ll stop for a sandwich. It’s only ham."],
    "question": ["And how’s your back?", "How are you finding the cottage?", "And are you keeping well?", "How was the journey? You only live over there, I know, but how was it?", "And how are things in general?", "Are you warm enough?"],
    "before": ["Oh! Before you go. I’ve got a marrow for you.", "Hang on, I’ve still got your dish. It’s here somewhere. Here it is.", "You’ll take some eggs, won’t you? They keep coming.", "Wait there. I cut something out of the paper for you, in March.", "Here, take this. I don’t know what it is, but it’s been in the way."],
    "sad": ["It goes very quiet, when people have gone.", "I don’t suppose I’ll see anybody else until Thursday.", "It’s been lovely, having somebody here. The clock’s no company.", "I always get too many biscuits in. You never know who might come."],
}
# What happens when you get it right.
WELL = {
    "story": ["You laugh, and it’s in the right place. {a} is delighted, and runs out of story.", "You say “No!”, and then you laugh. {a} couldn’t have asked for more.", "You laugh, and shake your head slowly. That seems to have been the end."],
    "pause": ["You slap both knees, and say “Right.” {a} knows what that means. Everybody does.", "“Right,” you say. “Right,” says {a}. It’s going very well.", "You say “Right, then,” in the proper way, as if it had only just occurred to you."],
    "offer": ["You say that you couldn’t, really. {a} says “Are you sure?” You say that you’re sure. {a} says “Are you sure, though?” You are.", "“No, I couldn’t,” you say, with a hand on your stomach. {a} looks sorry, but it’s the right sort of sorry."],
    "question": ["“Fine, thank you,” you say. It’s the only answer there is, and {a} nods.", "“Fine, thank you.” That’s that done. Nobody wants to know about it really."],
    "before": ["You hold your hands out, and something is put in them. You say that {a} shouldn’t have. You mean it.", "You take it, and say that it’s just what you wanted. You’re a bit nearer the door, and a bit heavier."],
    "sad": ["You say that {a} must come round to you, and that you mean it. {a} goes and finds a coat to see you out in.", "You say “You must come round to me, next time.” {a} writes it on the calendar, in pen."],
}
# And when you don't. A star means that it has hurt their feelings, a minus that you're having another cup of tea, and a plus that it sets them off on another story.
BADLY = {
    ("story", "right"): "*You slap your knees and say “Right.” {a} stops, in the middle of a word.", ("story", "no"): "*“No, I couldn’t, really,” you say. {a} hadn’t asked you to do anything. {a} was telling you something.",
    ("story", "fine"): "You say “Fine, thank you.” {a} says “What is?”, and has to go back to the beginning.", ("story", "take"): "You hold out your hands. {a} thinks that you’re doing the goose, and is very impressed, and does it as well.", ("story", "round"): "You say “You must come round to me.” {a} says “I will. I’ll tell you the rest of it then, as well.”",
    ("pause", "laugh"): "+You laugh. Nobody had said anything. “That reminds me,” says {a}.", ("pause", "no"): "You say that you couldn’t, really. {a} says “Couldn’t what?” You don’t know.", ("pause", "fine"): "“Fine, thank you,” you say, to nobody. {a} looks behind the sofa.",
    ("pause", "take"): "You hold out your hands. {a} looks at them, and then shakes one of them, and then sits back down.", ("pause", "round"): "+“You must come round to me,” you say. “That reminds me,” says {a}, “of when I went round to somebody’s.”",
    ("offer", "right"): "-“Right!” you say. {a} takes it for a yes. You’ve got another cup of tea now, and it’s full.", ("offer", "laugh"): "-You laugh. {a} laughs, and pours you one.", ("offer", "fine"): "-You say “Fine, thank you.” It turns out that that’s a yes.",
    ("offer", "take"): "-You hold out your hands, and {a} puts a cup in one and a plate in the other. You’ll have to sit down.", ("offer", "round"): "You say “You must come round to me.” {a} says “What, now? I’ve just made this.”",
    ("question", "right"): "*“Right,” you say. {a} had asked you a question, and was hoping for an answer.", ("question", "laugh"): "You laugh. {a} looks worried, and asks you again, more slowly.", ("question", "no"): "“No,” you say, “I couldn’t, really.” {a} says “Oh dear,” and wants to know how long it’s been going on.",
    ("question", "take"): "You hold out your hands. {a} has a look at them, and says that they seem all right.", ("question", "round"): "+You say “You must come round to me, and see.” {a} says that the last time anybody said that, there was a flood.",
    ("before", "right"): "“Right,” you say. “It was on the left, I thought,” says {a}, and goes to look for it again.", ("before", "laugh"): "*You laugh. {a} looks at it, and then at you, and puts it behind the curtain.", ("before", "no"): "*You say that you couldn’t, really. {a} says that it’s no trouble, and then that it doesn’t matter, and then nothing.",
    ("before", "fine"): "You say “Fine, thank you.” {a} says “Yes, but do you want it?”", ("before", "round"): "You say “Bring it round to me.” {a} says that it’s here now, though, isn’t it?",
    ("sad", "right"): "*You slap your knees and say “Right!” The clock ticks. It’s very loud.", ("sad", "laugh"): "*You laugh. It wasn’t that sort of remark.", ("sad", "no"): "*You say that you couldn’t, really. {a} says “No. No, of course not. You’ll be busy.”", ("sad", "fine"): "“Fine, thank you,” you say. {a} says “Good. That’s good. One of us ought to be.”", ("sad", "take"): "-You hold out your hands, and {a} takes them, and you both sit down again for a bit.",
}
CLOCK = {
    "early": "You look at the clock. “Is that the time?” says {a}, who’d like to have been in bed an hour ago. You’re halfway out already.", "tidy": "You look at the clock. “Twenty past,” says {a}, standing up. “I do like things to finish when they finish.”", "honest": "You look at the clock. {a} says “You’d like to go, wouldn’t you?” You would. “Well, say so, then,” says {a}, and gets up.", "grumpy": "You look at the clock. So does {a}. “I wasn’t going to say anything,” says {a}.",
    "kind": "*You look at the clock. “Oh, I’m keeping you,” says {a}, and goes pink.", "shy": "*You look at the clock. {a} sees you do it, and will think about it for three weeks.",
    "chatty": "You look at the clock. {a} tells you where it came from, and how much it was.", "": "You look at the clock. “It’s fast,” says {a}. “It’s always been fast.”",
}
OVEN = {
    "nosy": "*You say that you’ve left something in the oven. “No, you haven’t,” says {a}. “I walked past at two. It was off.”", "kind": "-You say that you’ve left something in the oven. {a} rings next door, and has it turned off for you, and you can sit down again now.", "honest": "*You say that you’ve left something in the oven. {a} looks at you. You look at the carpet.",
    "daring": "+You say that you’ve left something in the oven. {a} says “Ha! I did that once,” and tells you about the roof.", "": "You say that you’ve left something in the oven. “You’d better run, then!” says {a}, and holds the door open.",
}
CLOCKED = ("early", "tidy", "honest", "grumpy")             # who takes the hint, when you look at the clock
AWAY = ["You’re out. {a} waves until you get to the corner, so you have to walk in a normal way until then.", "You’re out of the gate. {a} is still waving. You wave back. Neither of you can be the first to stop.", "“Mind how you go,” says {a}. You’ve done it. That was a proper goodbye, and nobody was hurt."]
BRUISED = "You’re out. {a} waves, once, and goes in. You might have been a bit quick in places."
HURT = "“No, no,” says {a}. “You get off. I expect you’re busy.” You’re out of the gate, and you’d give anything to be back on the sofa."
STUCK = "It’s ten o’clock. {a} has found the photographs. You’ll be here for the night, and it’s a very small sofa."
RECALLED = "{me} came round, and knew when to go home"
STARRED = "{a} has been to five people’s houses, and got away from all of them without hurting anybody’s feelings. It’s thought to be a record."


def _book(village):
    return {**dict(number=0, day=-1, today=0, now=None, good=0), **(village.goodbye or {})}


def _cue(now, traits, last=""):
    """What they say next, with the stories rationed. They don't do the same sort of thing twice running."""
    dice = random.Random(f"goodbye {now['seed']} {now['minutes']} {now['step']} {last}")
    likely = {cue: n + 3 * sum(MORE[t] == cue for t in traits) for cue, n in USUAL.items() if cue != last and not (cue == "story" and now["stories"] >= STORIES)}
    return _say(now, dice.choices(list(likely), list(likely.values()))[0], dice)


def _say(now, cue, dice=None):
    dice = dice or random.Random(f"goodbye {now['seed']} {now['minutes']} {cue}")
    lines = [line for line in LINES[cue] if line not in now["heard"]] or LINES[cue]
    line = dice.choice(lines)
    return dict(now, cue=cue, line=line, heard=[*now["heard"], line], stories=now["stories"] + (cue == "story"))


def visit(village):
    book, day = _book(village), village.minute // DAY
    today = book["today"] if book["day"] == day else 0
    if book["now"] and not book["now"]["over"]:
        raise ValueError("you’ll have to get away from this one first")
    if today >= VISITS:
        raise ValueError("that’s enough visiting for one day. You haven’t sat on your own sofa yet")
    dice = random.Random(f"visiting {village.seed} {book['number']}")
    last = (book["now"] or {}).get("id")
    hosts = [p for p in sorted(village.living(), key=lambda p: p.id) if village.is_adult(p) and not (p.you or p.guest or p.visiting) and p.home != "pub" and p.id != last]
    if not hosts:
        raise ValueError("there’s nobody in")
    p = dice.choice(hosts)
    now = dict(number=book["number"], seed=f"{village.seed} {book['number']}", id=p.id, first=p.first, name=p.name, house=village.place_name(p.home), traits=list(p.traits), step=0, minutes=MINUTES, hurt=0, stories=0, heard=[], used=[], said="", good=None, over="")
    village.goodbye = dict(book, number=book["number"] + 1, day=day, today=today + 1, now=_cue(now, p.traits))


def _happens(now, move):
    """What comes of it: the words, how far you get, whether it hurts, and what they'll do next, if that's certain."""
    cue, traits = now["cue"], now["traits"]
    if move in ONCE:
        table = CLOCK if move == "clock" else OVEN
        kind = next((t for t in traits if t in table), "")
        words = table[kind]
        step = 1 if words[0] not in "*-+" and (kind in CLOCKED if move == "clock" else True) else 0
    elif move == ANSWER[cue]:
        dice = random.Random(f"well {now['seed']} {now['minutes']}")
        return dice.choice(WELL[cue]), int(cue != "story"), 0, "pause" if cue == "story" else "", True
    else:
        words, step = BADLY[cue, move], 0
    mark = words[0] if words[0] in "*-+" else ""
    after = "story" if mark == "+" and now["stories"] < STORIES else ("pause" if mark == "+" else "")
    return words[len(mark):], -1 if mark == "-" else step, int(mark == "*"), after, step > 0


def reply(village, number, minutes, move):
    book = _book(village)
    now = book["now"]
    if not now or now["over"] or type(number) is not int or number != now["number"] or type(minutes) is not int or minutes != now["minutes"]:
        raise ValueError("it’s too late to say that now")
    if type(move) is not str or move not in MOVES:
        raise ValueError("nobody has ever got away by doing that")
    if move in now["used"]:
        raise ValueError("you’ve tried that one. It would look odd if you did it twice")
    words, step, hurt, after, good = _happens(now, move)
    now = dict(now, step=max(0, now["step"] + step), minutes=now["minutes"] - 1, hurt=now["hurt"] + hurt, said=words.format(a=now["first"]), good=good, used=[*now["used"], move] if move in ONCE else now["used"])
    done = book["good"]
    if now["step"] >= STEPS or now["hurt"] >= FEELINGS or not now["minutes"]:
        over = "hurt" if now["hurt"] >= FEELINGS else "stuck" if now["step"] < STEPS else "bruised" if now["hurt"] else "away"
        now = dict(now, over=over)
        if over == "away":
            done += 1
            p = village.people.get(now["id"])
            if p and p.alive:
                resident.noticed(village, p, 2, RECALLED)
            if done == NEED:
                me = next((p for p in village.living() if p.you), None)
                village.tell(STARRED.format(a=me.first if me else "Somebody"), "village", 3, [me] if me else [])
    else:
        now = _say(now, after) if after else _cue(now, now["traits"], now["cue"])
    village.goodbye = dict(book, good=done, now=now)


def tally(village):
    good = _book(village)["good"]
    return good, good >= NEED


def page(village):
    book = _book(village)
    now = book["now"]
    good, star = tally(village)
    if now:
        ends = {"away": lambda: random.Random(f"away {now['seed']}").choice(AWAY), "bruised": lambda: BRUISED, "hurt": lambda: HURT, "stuck": lambda: STUCK}
        now = {**{k: now[k] for k in ("number", "id", "first", "name", "house", "traits", "step", "minutes", "hurt", "said", "good", "used", "over")}, "line": "" if now["over"] else now["line"], "end": ends[now["over"]]().format(a=now["first"]) if now["over"] else ""}
    return dict(now=now, left=VISITS - (book["today"] if book["day"] == village.minute // DAY else 0), good=good, star=star, need=NEED, steps=STEPS, most=MINUTES, feelings=FEELINGS)
