"""
Gossip: how a small true thing becomes a large untrue one.

Every story keeps a family tree of its versions. Version 0 is the truth. When
somebody passes a story on they usually repeat the version they heard, but now
and then it slips, and the slip is stored as a new version that remembers who
said it, who was listening, and which version it grew from.
"""
from . import words

SHELF_LIFE = 9 * 1440        # after nine days even the best story is stale


def wording(people, version):
    """Turn a version into a sentence, without the full stop."""
    incident = next(i for i in words.INCIDENTS if i["key"] == version["key"])
    sentence = f"{people[version['who']].name} {incident['did'][version['did']]} {incident['thing'][version['thing']]}"
    for tail in version["tails"]:
        sentence += f", {tail}"
    return sentence


def new_story(village, incident, person, witnesses):
    truth = dict(key=incident["key"], who=person.id, did=0, thing=0, tails=[], by="", to="",
                 t=village.minute, parent=-1)
    story = dict(id=village.new_id("story"), t=village.minute, who=person.id, place=person.place,
                 versions=[truth], heard={person.id: 0}, confronted=False)
    for w in witnesses:
        story["heard"][w.id] = 0
    village.stories.append(story)
    del village.stories[:-60]
    return story


def slip(village, version, teller):
    """Maybe get a story slightly wrong. Returns a new version, or None if it was told straight."""
    rng = village.rng
    chance = 0.25
    chance += 0.12 * ("chatty" in teller.traits) + 0.08 * ("dreamy" in teller.traits)
    chance += 0.07 * ("nosy" in teller.traits) - 0.12 * ("honest" in teller.traits)
    if rng.random() > chance:
        return None
    changed = dict(version, tails=list(version["tails"]))
    top = 3
    choices = []
    if version["did"] < top:
        choices += ["did"] * 4
    if version["thing"] < top:
        choices += ["thing"] * 4
    if len(version["tails"]) < 2:
        choices += ["tail"] * 2
    choices += ["who"]
    kind = rng.choice(choices)
    if kind in ("did", "thing"):
        changed[kind] += 1
    elif kind == "tail":
        changed["tails"].append(rng.choice([f for f in words.FLOURISHES if f not in version["tails"]]))
    else:
        # The story attaches itself to the wrong person, often one the teller dislikes.
        others = [p for p in village.living() if p.id not in (version["who"], teller.id) and village.is_adult(p)]
        if not others:
            return None
        others.sort(key=lambda p: teller.relations.get(p.id, 0) + rng.uniform(-30, 30))
        changed["who"] = others[0].id
    return changed


def how_wrong(version):
    return version["did"] + version["thing"] + len(version["tails"])


def _say(village, teller, listener, version, heard=None, denied=False):
    """Leave word of what was just said, in case anybody is listening in (see chatter.py)."""
    village.saying.append(dict(t=village.minute, by=teller.id, to=listener.id, version=version, heard=heard, denied=denied))


def pass_on(village, teller, listener):
    """The teller shares one story the listener has not heard. Returns the story, or None."""
    fresh = [s for s in village.stories
             if village.minute - s["t"] < SHELF_LIFE and teller.id in s["heard"]
             and (listener.id not in s["heard"] or (listener.id == s["who"] and not s["confronted"]))]
    if not fresh:
        return None
    # A story nobody can vouch for is always the most tempting one to repeat.
    story = village.rng.choices(fresh, [3 if s.get("invented") else 1 for s in fresh])[0]
    index = story["heard"][teller.id]
    if listener.id == story["who"]:
        # Awkward: this is the very person the story is about.
        version = story["versions"][index]
        invented = story.get("invented")
        if invented:
            story["heard"].setdefault(listener.id, index)
        if (not story["confronted"] and version["who"] == listener.id
                and (invented or how_wrong(version) >= 3)):
            story["confronted"] = True
            listener.mood -= 12
            _say(village, teller, listener, version, denied=True)
            told = wording(village.people, version)
            said = told.replace(listener.name, listener.first, 1)
            village.recall(listener, teller, -14, f"{teller.first} went about saying that {said}")
            if invented:
                village.tell(f"{listener.name} has told {teller.name} that it is simply not true that \u201c{told}\u201d, "
                             f"and would like to know who started it.", "gossip", 6, [listener, teller])
                return None
            line = words.CONFRONTED[story["id"] % len(words.CONFRONTED)]
            village.tell(line.format(who=listener.name, teller=teller.name, told=told), "gossip", 5, [listener, teller])
        return None
    changed = slip(village, story["versions"][index], teller)
    if changed:
        changed.update(by=teller.id, to=listener.id, t=village.minute, parent=index)
        story["versions"].append(changed)
        index = len(story["versions"]) - 1
    story["heard"][listener.id] = index
    _say(village, teller, listener, story["versions"][index], heard=story["versions"][changed["parent"]] if changed else None)
    return story


def most_told(story):
    """The version most people currently believe (ties go to the sillier one)."""
    counts = {}
    for index in story["heard"].values():
        counts[index] = counts.get(index, 0) + 1
    return max(counts, key=lambda i: (counts[i], how_wrong(story["versions"][i])))


def wildest(story):
    return max(range(len(story["versions"])), key=lambda i: how_wrong(story["versions"][i]))
