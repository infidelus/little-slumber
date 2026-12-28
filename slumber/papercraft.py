"""The paper village: any building here, to print, cut out and fold.

The page (web/papercraft.js) does the drawing, and works out how it all folds. This only says who goes with each building,
so that they can stand outside it, and remembers which ones you've made.
"""

from . import people

STAR = 3                             # how many made of paper is a street
MOST = 5                             # how many people will fit along the bottom of the sheet


def buildings(village):
    """Everything here with a roof on."""
    return [place for place in village.map.places.values() if not place["outdoors"]]


def folk(village, place):
    """Whoever lives there, or whoever works there if nobody does."""
    here = [p for p in village.living() if not (p.guest or p.visiting)]
    lives = [p for p in here if p.home == place["id"]]
    works = [p for p in here if p.job in people.JOBS and people.JOBS[p.job][1] == place["id"]]
    return sorted(lives or works, key=lambda p: (p.born, p.id))[:MOST]


def _dressed(village, person):
    return dict(id=person.id, name=person.name, first=person.first, coat=person.coat, hat=person.hat, height=person.height, age=person.age(village.today()))


def mark(village, place, made):
    """You say that you've made one, and it's believed."""
    if type(place) is not str or not any(one["id"] == place for one in buildings(village)):
        raise ValueError("there isn’t a building like that here")
    if type(made) is not bool:
        raise ValueError("either you’ve made it, or you haven’t")
    had = village.papered or []
    village.papered = [one for one in had if one != place] + [place] * made or None


def tally(village):
    made = len(village.papered or [])
    return made, made >= STAR


def page(village):
    me = village.people.get(village.you["id"]) if village.you else None
    return dict(buildings=[dict(id=place["id"], folk=[_dressed(village, p) for p in folk(village, place)]) for place in buildings(village)], made=village.papered or [], mine=me.home if me else "", star=STAR)
