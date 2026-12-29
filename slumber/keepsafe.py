"""
A copy of the village, to keep somewhere safe, or to give to somebody.

It's the same as the file that the village saves itself in. Opening one is the part that needs care,
because it could have come from anybody, and it could have been spoilt on the way. So it's looked
over first, and tried out where it can't do any harm. Whichever village was there before is put away,
like any other, and can be gone back to.
"""
import json
import re
import time

from . import VERSION, camera
from .sim import DAY, Village

BIGGEST = 12_000_000                             # letters. A village that's nine hundred years old doesn't come to a quarter of that
OLDEST = 365 * DAY * 5000


def _nonsense(_):
    raise ValueError("that isn’t a number")


def wrap(village):
    day = village.today()
    return dict(name=village.names["village"], on=f"{day.day} {day:%B %Y}", text=json.dumps(dict(saved_at=time.time(), made=VERSION, village=village.to_dict())))


def _parts(number):
    return [int(n) for n in number.split(".")]


def unwrap(text):
    """The village that's in it. If it isn't any good, this says why."""
    if type(text) is not str or len(text) > BIGGEST:
        raise ValueError("that’s far too big to be a village")
    spoilt = ValueError("that isn’t a village, or something has happened to it on the way")
    try:
        data = json.loads(text, parse_constant=_nonsense)          # a browser can't read NaN, so there had better not be any
        made = data.get("made", "")
        inside = data["village"]
        minute, seed = inside["minute"], inside["seed"]
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        raise spoilt from None
    if type(made) is str and re.fullmatch(r"\d{1,4}(\.\d{1,4}){1,3}", made) and _parts(made) > _parts(VERSION):
        raise ValueError(f"it was made by Little Slumber {made}, and this is only {VERSION}. Bring this one up to date first")
    if type(minute) is not int or not 0 <= minute <= OLDEST or type(seed) is not int:
        raise spoilt
    try:
        village = Village.from_dict(inside)
        if not village.people or not all(type(v) is str for p in village.people.values() for v in (p.id, p.first, p.last, p.coat, p.hat, p.height, p.hobby, p.activity)) or not all(type(n) in (int, float) for p in village.people.values() for n in (p.x, p.y)):
            raise spoilt
        # Pictures are the only thing in it that a browser would do more with than read, so they have to be pictures.
        village.snaps = {key: snap for key, snap in (village.snaps or {}).items() if key in camera.SUBJECTS and type(snap["picture"]) is str and camera.PICTURE.fullmatch(snap["picture"])} or village.__class__.NEWER["snaps"]()
        json.dumps(village.to_dict(), allow_nan=False)
    except Exception:                            # whatever it is that's wrong with it, the answer is the same
        raise spoilt from None
    return village


def about(village):
    day = village.today()
    return dict(name=village.names["village"], on=f"{day.day} {day:%B %Y}", people=len(village.living()), you=village.you is not None and bool(village.you))
