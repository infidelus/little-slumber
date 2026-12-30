"""A postcard from somebody who lives here, about what they have really been doing.

It is only a first go at it. Whoever is sending it can change every word, on the page (see web/theircard.js), and then
save it as a picture. Nothing about it is kept, and working it out changes nothing.
"""

import random
import re

from . import seaside, visiting, words

LONGEST = 420
HELLO = {
    "chatty": ["I’ve got such a lot to tell you that I’ll have to write small.", "Well! Where do I start?"],
    "nosy": ["I’m not one to pry, but how much was your stamp?", "I’ve read all of the other postcards in the shop, and yours is the best."],
    "kind": ["I hope that you’re warm enough, and having proper dinners.", "I saw this and thought of you."],
    "grumpy": ["They made me send this.", "The pen in the post office is on a string, and the string’s too short."],
    "shy": ["It’s only me. You don’t have to write back.", "I nearly didn’t send this."],
    "proud": ["You’ll have heard about me by now.", "I chose this card myself, and everybody said what good taste I’ve got."],
    "dreamy": ["I’ve been meaning to write since the clouds were the other shape.", "I forget what I was going to say, but it was lovely."],
    "tidy": ["I’m writing this with a ruler underneath, so that it’s straight.", "I’ve cleaned the postbox. Somebody had to."],
    "daring": ["I’m writing this on one leg, for a bet.", "Don’t worry, it’s only a sprain."],
    "honest": ["I’ve got nothing much to say, but it was a nice card.", "I’ll be honest. This card was in the bargain box."],
    "early": ["It’s ten past five in the morning, and I’ve done everything.", "I’ve been up for hours. You can hear the worms."],
    "nightowl": ["It’s gone midnight, and somebody’s light is still on. It’s mine.", "I’ve just got up. Good afternoon."],
}
WEATHER = {"clear": "It’s been lovely out", "cloud": "It’s been grey, but dry", "rain": "It’s raining", "drizzle": "It’s that thin sort of rain", "snow": "It’s snowing", "fog": "I can’t see the end of the road for fog", "storm": "There’s thunder about", "wind": "It’s blowing a gale"}
AND = {"clear": "and everybody’s complaining that it’s too hot", "cloud": "and that’s the best that anybody will say for it", "rain": "and everybody says that the gardens need it", "drizzle": "and it doesn’t show until you’re soaked",
       "snow": "and the duck’s walking about looking let down", "fog": "and I’ve said good morning to a gatepost", "storm": "and the vicar’s gone round unplugging things", "wind": "and there’s a pair of long johns on the church"}
COLD = "It’s been bright, and so cold that you can see what everybody’s saying."
HOBBY = {
    "vegetables": "My leeks are coming on. I talk to them, and they’ve never once interrupted.", "fishing": "I’ve been fishing. I haven’t caught anything, but nor has anybody else.", "birdwatching": "I’ve seen a chaffinch. It saw me first.",
    "bell-ringing": "I’m still ringing the bells. You might have heard.", "darts": "I nearly got a double top. The wall’s going to be all right.", "painting": "I’ve painted the pond again. I think that it moved.",
    "knitting": "I’m knitting you something. It was going to be a hat, but it’s got longer.", "baking": "I’ve made a sponge. It’s holding a door open.", "model trains": "The 4.15 to Paddington was on time. It’s only got to get round the bedroom.",
    "metal detecting": "I’ve found another ring-pull. That makes a set.", "poetry": "I’ve written a poem, but nothing rhymes with “allotment”.", "cribbage": "I’ve been playing cribbage, and I’m owed four pence.",
}
AFTER = ["People are still talking about it.", "It was nobody’s fault.", "You had to be there.", "I’d do it again.", "It’s all round the village now, and most of it’s wrong.", "It might be in the paper."]
FEUD = "I’m not speaking to {name}. It’s about {cause}, so you’ll understand."
FRIEND = "{name} says hello. We’re great friends now."
MISSED = ["Come and see us. There’s a bed, if you don’t mind sharing with the marrows.", "You’d like it here. Nothing happens, and then they talk about it for a week.", "I wish that you were here. You could carry the shopping.", "Come soon, and bring some decent biscuits."]
PRONOUNS = re.compile(r"\b(he|him|his|she|her|hers|they|them|their|theirs|himself|herself|themselves)\b", re.I)


def _in_my_words(person, text):
    """A line of the news, as somebody would say it about themselves. It gives up if it would come out wrong."""
    first = re.split(r"(?<=[.!?])\s", text)[0]
    if not first.startswith(person.name + " "):
        return ""
    rest = first[len(person.name) + 1:].rstrip(".")
    if person.first in rest or PRONOUNS.search(rest) or "“" in rest or len(rest) > 90 or not re.match(r"[a-z]", rest):
        return ""
    for theirs, mine in (("has ", "have "), ("is ", "am "), ("was ", "was ")):
        if rest.startswith(theirs):
            rest = mine + rest[len(theirs):]
    return f"I {rest}."


def write(village, person, go=0):
    """What they would put. Every go is different, until they run out of things to say."""
    dice, today = random.Random(f"card {village.seed} {person.id} {village.minute // 1440} {go}"), village.today()
    if person.age(today) < 5:
        near = next((p for p in village.living() if p.home == person.home and village.is_adult(p)), None)
        return f"{person.first} can’t write yet, so this is {near.first if near else 'the postie'}. {person.first} has asked me to say “duck”. {dice.choice(['There was more, but it was also “duck”.', 'I hope that you know what it means.', 'The mark in the corner is a kiss, or it might be jam.'])}"
    out = [dice.choice(HELLO[dice.choice(person.traits)])]
    news = [said for line in village.chronicle[-400:] if line["kind"] == "incident" and line["who"][:1] == [person.id] for said in [_in_my_words(person, line["text"])] if said]
    if news:
        out.append(f"{dice.choice(news[-6:])} {dice.choice(AFTER)}")
    more = [HOBBY[person.hobby]]
    if village.sky() in WEATHER:
        cold = village.sky() == "clear" and village.weather["temp"] < 13
        more.append(COLD if cold else f"{WEATHER[village.sky()]}, {AND[village.sky()]}.")
    for key, bond in sorted(village.bonds.items()):
        pair = key.split("|")
        if person.id in pair and bond["kind"] in ("friends", "feud"):
            other = village.people[pair[0] if pair[1] == person.id else pair[1]]
            if other.alive and (bond["kind"] == "friends" or bond.get("cause")):
                more.append(FEUD.format(name=other.first, cause=bond["cause"]) if bond["kind"] == "feud" else FRIEND.format(name=other.first))
    fond = []
    for _, who, amount, what in person.memories[-6:]:
        other = village.people.get(who)
        if other and person.first not in what and what.startswith("the time ") and len(what) < 90:
            said = what[len("the time "):]
            fond.append(f"{said[0].upper() + said[1:]}, and I haven’t forgotten it.")
    if fond:
        more.append(dice.choice(fond))
    if person.dog:
        more.append(f"{person.dog} sends a lick, and has already licked the stamp.")
    dice.shuffle(more)
    end = dice.choice(MISSED)
    for one in more[:3]:
        if len(" ".join(out + [one, end])) <= LONGEST:
            out.append(one)
    return " ".join(out + [end])


def page(village, who, go):
    person = village.people.get(who)
    if not person or not person.alive or person.guest or person.visiting or (person.id in seaside.away(village) and not person.you) or person.id in visiting.away(village):
        raise ValueError("they are not here to write one")
    return dict(id=person.id, name=person.name, first=person.first, text=write(village, person, go), longest=LONGEST, love="Love from" if village.is_adult(person) else "From", you=person.you)
