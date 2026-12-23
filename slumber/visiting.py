"""
Visits between villages.

Somebody from your village can go and stay in a friend's, on another computer
altogether. Nothing is sent over the internet by this program: the journey is a
short code in [square brackets], which you copy into a message to your friend.
They paste it into their village, your villager turns up at the pub for five
days, and when the visit is over they get a code to send back to you.

A code comes from outside, so nothing in it is trusted. It holds names, numbers
and choices from the lists in words.py, never sentences, and anything that does
not look right is refused.
"""
import base64
import json
import re
import secrets
import zlib

from . import gossip, words
from .resident import tidy_name

DAY = 1440
STAY = 5                    # days
LONGEST = 90                # days before somebody gives up waiting for a letter and catches the bus
LONGEST_CODE = 4000
ROOMS = 3


# -- the codes -------------------------------------------------------------------
def pack(contents):
    data = zlib.compress(json.dumps(contents, separators=(",", ":")).encode(), 9)
    return f"[slumber:{base64.urlsafe_b64encode(data).decode().rstrip('=')}]"


def unpack(text):
    """Find the code in whatever was pasted, and read it. Line breaks and a friendly message round it do no harm."""
    found = re.search(r"\[slumber:([^\]]*)\]", str(text))
    if not found:
        raise ValueError("there is no code in that. It starts with [slumber: and ends with a square bracket")
    code = re.sub(r"\s+", "", found.group(1))
    try:
        if len(code) > LONGEST_CODE or not re.fullmatch(r"[\w-]+", code, re.ASCII):
            raise ValueError
        opener = zlib.decompressobj()
        data = opener.decompress(base64.urlsafe_b64decode(code + "=" * (-len(code) % 4)), LONGEST_CODE * 2)
        if not opener.eof:
            raise ValueError
        contents = json.loads(data)
        if not isinstance(contents, dict) or contents.get("v") != 1 or contents["v"] is True:
            raise ValueError
    except (ValueError, zlib.error, RecursionError):
        raise ValueError("that code has been damaged on the way. Ask for it again") from None
    return contents


def _village_name(text):
    if not isinstance(text, str) or len(text) > 40 or not re.fullmatch(r"[^\W\d_]+(?:[ '\u2019-][^\W\d_]+)*", text):
        raise ValueError("that is not a village anybody has heard of")
    return text


def _plain(name, most=3):
    """A name as it goes into a code. People may have put all sorts in my_village.py."""
    tidied = [re.sub(r"[^\w'\u2019-]|[\d_]", "", word)[:20].strip("'\u2019-") for word in name.split()]
    return " ".join([word for word in tidied if word][:most]) or "Somebody"


def _name(text, most=3):
    """A name as it comes out of one: a few words, each of which looks like part of a name."""
    if not isinstance(text, str) or not 1 <= len(text.split(" ")) <= most:
        raise ValueError("that is not much of a name")
    return " ".join(tidy_name(word) for word in text.split(" "))


def _yes_or_no(value):
    if not isinstance(value, bool):
        raise ValueError("that is neither yes nor no")
    return value


def _number(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError("those numbers do not add up")
    return value


def _tale(village, story):
    """A piece of gossip as four small facts, using the wildest version anybody believes."""
    version = max((v for v in story["versions"] if v["who"] == story["who"]), key=gossip.how_wrong)
    return [version["key"], version["did"], version["thing"], _plain(village.people[version["who"]].name, 6)]


def _read_tale(tale):
    """Turn those back into (incident, how far up each ladder, whose), or None if this village has never heard of such a thing."""
    if tale is None:
        return None
    if not isinstance(tale, list) or len(tale) != 4 or not isinstance(tale[0], str):
        raise ValueError("that story does not hang together")
    incident = next((i for i in words.INCIDENTS if i["key"] == tale[0]), None)
    if not incident:
        return None                      # probably something from the other person's my_village.py
    return incident, _number(tale[1], 0, 3), _number(tale[2], 0, 3), _name(tale[3], 6)


def _read_news(news):
    if not isinstance(news, list) or len(news) > 2:
        raise ValueError("that news is no use to anybody")
    return [tale for tale in map(_read_tale, news) if tale]


def _words_for(incident, did, thing):
    return f"{incident['did'][did]} {incident['thing'][thing]}"


def _local_news(village, leaving_out):
    """The two best stories going round, to be carried off and told to strangers."""
    fresh = [s for s in village.stories if village.minute - s["t"] < gossip.SHELF_LIFE and not s.get("invented")
             and s["who"] != leaving_out and not s["versions"][0]["key"].startswith("mine: ")]
    fresh.sort(key=lambda s: -max(gossip.how_wrong(v) for v in s["versions"] if v["who"] == s["who"]))
    return [_tale(village, s) for s in fresh[:2]]


# -- setting off -----------------------------------------------------------------------
def away(village):
    """The ids of everybody who is staying somewhere else, and will be back."""
    return {t["who"] for t in village.trips["sent"] if t["status"] == "away"}


def why_not(village, person):
    """The reason somebody cannot travel, or nothing if they can."""
    from . import mystery
    if not person.alive or person.guest:
        return "they are not here"
    if not village.is_adult(person):
        return "they are too young to go by themselves"
    if not village._free_to_go(person) and not person.you:
        return "they cannot get away just now"
    case = mystery.open_case(village)
    if case and person.id in case["witnesses"]:
        return "the constable would like them to stay for the moment"
    at_home = [p for p in village.living() if p.home == person.home and p is not person]
    if any(p.age(village.today()) < 16 for p in at_home) and not any(village.is_adult(p) for p in at_home):
        return "there would be nobody to mind the children"
    return ""


def send(village, person):
    """Pack somebody's bag. Returns the code for your friend."""
    problem = why_not(village, person)
    if problem:
        raise ValueError(problem)
    if len(away(village)) >= ROOMS:
        raise ValueError("there are three people away already, and somebody has to do the bins")
    key = secrets.token_hex(4)
    code = pack(dict(v=1, sort="visit", key=key, village=village.names["village"], first=_plain(person.first), last=_plain(person.last), she=person.she,
                     plural=person.plural, age=person.age(village.today()), traits=person.traits, hobby=person.hobby,
                     coat=person.coat, height=person.height, hat=person.hat, news=_local_news(village, person.id)))
    if person.you:
        village.you["errand"] = None
    village.trips["sent"].append(dict(key=key, who=person.id, name=person.name, t=village.minute, status="away", code=code, to="", letter=[]))
    village.tell(f"{person.name} has gone to stay in another village. {village.rng.choice(words.BAGS)}", "visitor", 6, [person])
    person.alive, person.moved, person.left = False, "to stay in another village", village.minute
    person.place = person.place or person.home
    return code


def _back(village, trip):
    """Home again, to a cold house and a great many questions."""
    person = village.people[trip["who"]]
    person.alive, person.moved = True, ""
    door = village.map.places[person.home]["door"]
    person.x, person.y, person.place, person.going, person.spot = door[0], door[1], person.home, "", list(door)
    person.activity, person.until = "unpacking", village.minute + 40
    for q in village.living():
        if q is not person:                 # there may be people here they have never met
            q.relations.setdefault(person.id, village.rng.gauss(4, 8))
            person.relations.setdefault(q.id, village.rng.gauss(4, 8))
    trip["status"] = "home"
    return person


def call_home(village, key):
    trip = next((t for t in village.trips["sent"] if t["key"] == key and t["status"] == "away"), None)
    if not trip:
        raise ValueError("they are home already")
    person = _back(village, trip)
    village.tell(f"{person.name} is home again, and will say only that the bus was late.", "visitor", 5, [person])


# -- somebody arrives --------------------------------------------------------------------
def receive(village, text):
    """Whatever the code turns out to be. Returns a sentence for the page."""
    contents = unpack(text)
    try:
        key = contents["key"]
        if not isinstance(key, str) or not re.fullmatch(r"[0-9a-f]{8}", key):
            raise ValueError("that code has been damaged on the way. Ask for it again")
        if contents.get("sort") == "visit":
            return _arrive(village, key, contents)
        if contents.get("sort") == "home":
            return _read_letter(village, key, contents)
    except (KeyError, TypeError, AttributeError):
        pass
    raise ValueError("that code has been damaged on the way. Ask for it again")


def _arrive(village, key, c):
    if any(t["key"] == key for t in village.trips["sent"]):
        raise ValueError("that is the code for your own friend to use, in their village")
    if any(t["key"] == key for t in village.trips["hosted"]):
        raise ValueError("they have been already")
    if sum(t["status"] == "here" for t in village.trips["hosted"]) >= ROOMS:
        raise ValueError("the pub is full. Try again when somebody has gone home")
    first, last, age, place = _name(c["first"]), _name(c["last"]), _number(c["age"], 18, 120), _village_name(c["village"])
    traits = c["traits"]
    if not (isinstance(traits, list) and len(traits) == 2 and all(isinstance(t, str) and t in words.TRAITS for t in traits)
            and c["hobby"] in words.HOBBIES and c["coat"] in words.COATS and c["height"] in words.HEIGHTS and c["hat"] in words.HATS):
        raise ValueError("nobody here can make head or tail of that")
    she, plural, news = _yes_or_no(c["she"]), _yes_or_no(c["plural"]), _read_news(c["news"])
    maker = village._maker()
    guest = maker.person(village.today(), age, last, "pub", she)
    guest.first, guest.traits, guest.plural = first, list(traits), plural
    for name in ("hobby", "coat", "height", "hat"):
        setattr(guest, name, c[name])
    maker.set_hours(guest, age)
    guest.guest, guest.visiting = True, place
    village.counters["person"] = maker.next_id
    village._settle([guest])
    village.trips["hosted"].append(dict(
        key=key, who=guest.id, name=guest.name, village=place, t=village.minute, status="here", code="", mishap=False,
        tales=[f"in {place}, {name} {_words_for(i, did, thing)}" for i, did, thing, name in news]))
    _twin(village, place)
    village.tell(f"{guest.name} has come to stay, all the way from {place}. {village.rng.choice(words.ROOM_ABOVE_THE_PUB)}", "visitor", 8, [guest])
    return f"{guest.name} has arrived from {place}, and is staying at {village.names['pub']} for {STAY} days."


def _twin(village, place):
    if place not in village.trips["twins"]:
        village.trips["twins"].append(place)


def watch(village):
    """Called every ten minutes, to see how the visitors are getting on."""
    for trip in village.trips["sent"]:
        if trip["status"] == "away" and village.minute - trip["t"] > LONGEST * DAY:
            call_home(village, trip["key"])
    for trip in village.trips["hosted"]:
        if trip["status"] != "here":
            continue
        guest, days = village.people[trip["who"]], (village.minute - trip["t"]) / DAY
        hour = village.hour()
        if guest.activity == "asleep" or not guest.place:
            continue
        company = [p for p in village.living() if p is not guest and p.place == guest.place and p.activity != "asleep"
                   and p.age(village.today()) >= 5]
        if trip["tales"] and company and days > 0.2 + (2 - len(trip["tales"])):
            listener = village.rng.choice(company)
            village.tell(f"{guest.name} told {listener.name} that {trip['tales'].pop()}. {listener.first} "
                         f"{village.rng.choice(words.HEARD_ABOUT_ELSEWHERE)}", "visitor", 5, [guest, listener])
        elif not trip["mishap"] and days > 1 and 9 < hour < 21:
            trip["mishap"] = village._incident(only=guest)
        elif days >= STAY and 10 <= hour < 17:
            _leave(village, trip, guest)


def _leave(village, trip, guest):
    """Time for the bus. Work out what there will be to tell them at home."""
    others = [p for p in village.living() if not p.guest]
    others.sort(key=lambda p: guest.relations.get(p.id, 0) + p.relations.get(guest.id, 0))
    friend, foe = others[-1], others[0]
    story = next((s for s in village.stories[::-1] if s["who"] == guest.id and not s.get("invented")
                  and not s["versions"][0]["key"].startswith("mine: ")), None)
    trip["status"] = "gone"
    trip["friend"] = friend.name
    trip["code"] = pack(dict(v=1, sort="home", key=trip["key"], village=village.names["village"], friend=_plain(friend.name, 6),
                             foe=_plain(foe.name, 6) if guest.relations.get(foe.id, 0) < -6 and foe is not friend else "",
                             mishap=_tale(village, story) if story else None,
                             souvenir=village.rng.randrange(len(words.SOUVENIRS)), news=_local_news(village, guest.id)))
    village.recall(friend, guest, 8, f"{guest.first} came to stay from {guest.visiting}")
    village._departs(guest, f"home to {guest.visiting}")
    guest.relations = {}
    for p in village.living():
        p.relations.pop(guest.id, None)
    village.tell(f"{guest.name} has caught the bus home to {guest.visiting}. {friend.name} went to wave, and "
                 f"{village.rng.choice(words.WAVED_OFF)}", "visitor", 7, [guest, friend])


# -- and home again --------------------------------------------------------------------------
def _read_letter(village, key, c):
    trip = next((t for t in village.trips["sent"] if t["key"] == key), None)
    if not trip:
        raise ValueError("that letter is meant for a different village")
    if trip["letter"]:
        raise ValueError("you have read that one")
    place, friend = _village_name(c["village"]), _name(c["friend"], 6)
    foe = _name(c["foe"], 6) if c["foe"] else ""
    souvenir = words.SOUVENIRS[_number(c["souvenir"], 0, len(words.SOUVENIRS) - 1)]
    mishap, news = _read_tale(c["mishap"]), _read_news(c["news"])
    rng, person = village.rng, village.people[trip["who"]]
    letter = [rng.choice(words.LETTER_OPENINGS).format(village=place), rng.choice(words.LETTER_FRIEND).format(friend=friend, first=friend.split()[0])]
    if foe:
        letter.append(rng.choice(words.LETTER_FOE).format(foe=foe, first=foe.split()[0]))
    if mishap:
        incident, did, thing, _ = mishap
        letter.append(f"You may hear that there was an incident. All that happened is that I {_words_for(incident, 0, 0)}."
                      + (f" When I left, they were saying that {person.name} {_words_for(incident, did, thing)}." if did or thing else
                         " Everybody was very good about it, which was worse."))
    if news:
        incident, did, thing, name = news[0]
        letter.append(f"Meanwhile {name}, who lives there, {_words_for(incident, did, thing)}. I promised not to tell anybody, so I am writing it down.")
    letter.append(f"I have brought back {souvenir}. {rng.choice(words.LETTER_CLOSINGS)}")
    trip.update(letter=letter, to=place)
    _twin(village, place)
    was_away = trip["status"] == "away"
    if was_away:
        _back(village, trip)
    if person.alive:
        person.mood += 12
        text = (f"{person.name} is home from {place}, with {souvenir}." if was_away else
                f"A parcel has come for {person.name} from {place}. It contains {souvenir}.")
        village.tell(f"{text} {rng.choice(words.HOME_AGAIN)}", "visitor", 8, [person])
        if mishap:
            _story_follows_them(village, person, *mishap[:3])
    return f"There is a letter from {person.first}, about {place}."


def _story_follows_them(village, person, incident, did, thing):
    """What happened there is now going round here."""
    listeners = [p for p in village.living() if p is not person and p.age(village.today()) >= 5]
    if not listeners:
        return
    listener = max(listeners, key=lambda p: p.relations.get(person.id, 0))
    story = gossip.new_story(village, incident, person, [])
    if did or thing:
        story["versions"].append(dict(story["versions"][0], did=did, thing=thing, tails=[], by=person.id, to=listener.id, t=village.minute, parent=0))
    story["heard"][listener.id] = len(story["versions"]) - 1


def board(village):
    """For the browser: who is where."""
    def day(minute):
        when = village.date_of(minute)
        return f"{when.day} {when:%B}"

    ready = sorted((p for p in village.living() if not why_not(village, p)), key=lambda p: (not p.you, p.name))
    return dict(
        twins=village.trips["twins"], full=len(away(village)) >= ROOMS,
        travellers=[dict(id=p.id, name=p.name + (" (you)" if p.you else ""), title=p.title(village.today())) for p in ready],
        sent=[dict(key=t["key"], name=t["name"], away=t["status"] == "away", code=t["code"] if t["status"] == "away" else "", to=t["to"],
                   letter=t["letter"], since=day(t["t"])) for t in village.trips["sent"][::-1]],
        hosted=[dict(id=t["who"], name=t["name"], village=t["village"], here=t["status"] == "here", code=t["code"], since=day(t["t"]),
                     left=max(0, STAY - (village.minute - t["t"]) // DAY)) for t in village.trips["hosted"][::-1]])
