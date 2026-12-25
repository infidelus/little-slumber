"""
What people say about the small things that happen to them.

The first half of the line in the news is what really happened, and it is usually rather
dull. That is on purpose, because the gossip has to have something to improve upon. This
is the second half: what the person had to say about it, or whoever was watching.

About a third of the time, nobody says anything.

It uses dice of its own, so that nothing else depends on it.
"""
import random

BAD = ["“It could have happened to anybody,” said {a}. It has only ever happened to {a}.", "{a} would like it to go no further.", "“I meant to do that,” said {a}.", "{a} has blamed the weather.", "{a} has blamed the council.", "“That’s the last time,” said {a}, in the voice of somebody who has said it before.",
       "{a} looked round to see who had noticed. Everybody had.", "“Things can only get better,” said {a}. There was a loud noise.", "{a} would like to go home and change.", "Nothing was hurt except for {a}’s feelings.", "{a} is thinking of moving to Wales.", "“I’m not laughing,” said {a}, “so I don’t see why anybody else should.”",
       "{a} has decided to call it exercise.", "There was a short silence, and then somebody clapped.", "“You didn’t see that,” said {a}, to a duck.", "{a} says that it was like that already.", "{a} blames the shoes.", "It took a good deal longer than it sounds."]
GOOD = ["{a} has been smiling ever since.", "“You have to make your own fun,” said {a}.", "{a} would do it again tomorrow.", "It has quite made {a}’s week.", "{a} is thinking of making it a regular thing.", "{a} says that there is an art to it.", "“That’s one off the list,” said {a}.",
        "{a} has told four people already, and is looking for a fifth.", "{a} says that it is all in the wrists.", "It isn’t much, but it was {a}’s own idea.", "“I feel ten years younger,” said {a}. “I feel sixty.”", "{a} means to go home by the long way, to make it last.", "{a} has written it on the calendar, afterwards.", "It was the best bit of the day, and {a} said so."]
SEEN_BAD = ["{b} saw the whole thing, and has asked to see it again.", "“I shan’t say a word,” said {b}, putting on a coat.", "{b} was very good about it, and only laughed when they got round the corner.", "{b} has offered to draw a diagram.", "“Are you all right?” said {b}, when it had stopped being funny.",
            "{b} held out a hand, and then a handkerchief, and then gave up.", "{b} pretended to be looking at a tree.", "“I’d have done it the other way up,” said {b}.", "{b} says that it was worth coming out for.", "{b} gave it six out of ten.", "{b} said “Oh dear” in a way that didn’t help.", "{b} has promised not to tell anybody that {a} knows."]
SEEN_GOOD = ["{b} wants to know why nobody ever asks {b}.", "“I could have done that,” said {b}, who couldn’t.", "{b} joined in, and then remembered being busy.", "{b} says that you don’t see enough of that sort of thing.", "“Well, somebody’s happy,” said {b}.", "{b} watched from start to finish, and has asked when the next one is.",
             "{b} gave it nine out of ten.", "{b} said nothing, but went away looking thoughtful.", "“It’s the quiet ones,” said {b}.", "{b} has asked to be told in advance another time."]
OWN = {
    "chatty": ["{a} will tell you about it. {a} will tell you about it now, in fact.", "It took {a} a minute to do, and forty to describe."],
    "nosy": ["{a} was watching somebody else at the time, and won’t say whom.", "{a} is more interested in what you were doing."],
    "kind": ["{a} said sorry to everybody, and then to a bench.", "{a} hopes that nobody else was put to any trouble."],
    "grumpy": ["“Typical,” said {a}.", "“I suppose you’ll be putting that in the paper,” said {a}. Yes."],
    "shy": ["{a} would rather not talk about it, and went behind a hedge.", "{a} went pink as far as the elbows."],
    "proud": ["{a} says that very few people could have done it so well.", "{a} has asked for the word “gracefully” to go in here."],
    "dreamy": ["{a} hasn’t noticed yet.", "{a} was thinking about clouds."],
    "tidy": ["{a} put everything back exactly as it was, and then did next door’s.", "{a} has already swept up."],
    "daring": ["“Faster next time,” said {a}.", "{a} wonders if it could be done from the roof."],
    "honest": ["“Yes, that was me,” said {a}, before anybody had asked.", "{a} says that it was every bit as silly as it looked."],
    "early": ["{a} had already been up for hours, and says that it shows.", "{a} says that you should have seen the sunrise."],
    "nightowl": ["{a} says that things go better after midnight.", "{a} was not really awake."]}
QUIET = 0.35


def _turn(village, name, lines, n):
    """The next line in the pile. They all have a turn before any of them comes round again."""
    pile = list(range(len(lines)))
    random.Random(f"{name} {village.seed}").shuffle(pile)
    return lines[pile[n % len(pile)]]


def about(village, person, incident, witnesses, n):
    """A sentence to go after the truth, or nothing. The number is how many small things have ever happened here."""
    dice = random.Random(f"remark {village.seed} {n}")
    if dice.random() < QUIET:
        return ""
    bad, seen = incident["mood"] < 0, [w for w in witnesses if w.age(village.today()) >= 8 and w.first != person.first]
    which = dice.random()
    traits = [t for t in person.traits if t in OWN]
    if seen and which < 0.4:
        line = _turn(village, "seen", SEEN_BAD if bad else SEEN_GOOD, n)
    elif traits and which < 0.7:
        line = dice.choice(OWN[dice.choice(traits)])
    else:
        line = _turn(village, "said", BAD if bad else GOOD, n)
    return " " + line.format(a=person.first, b=dice.choice(seen).first if seen else "")
