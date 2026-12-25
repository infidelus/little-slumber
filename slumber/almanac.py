"""
The almanac: seasons, sunrise, weather, and what is on at the village hall.
"""
import functools
import math
from datetime import date, timedelta

AVERAGE_TEMPERATURE = [3, 4, 7, 10, 13, 16, 18, 18, 15, 11, 7, 4]   # January to December

SKIES = {   # how likely each sort of weather is, by season
    "winter": dict(clear=20, cloud=28, drizzle=12, rain=20, storm=5, fog=8, wind=7),
    "spring": dict(clear=30, cloud=28, drizzle=14, rain=14, storm=3, fog=3, wind=8),
    "summer": dict(clear=45, cloud=25, drizzle=10, rain=10, storm=6, fog=1, wind=3),
    "autumn": dict(clear=22, cloud=26, drizzle=14, rain=18, storm=5, fog=8, wind=7),
}
WET = ("drizzle", "rain", "storm", "snow")


def season_of(day):
    return ["winter", "winter", "spring", "spring", "spring", "summer",
            "summer", "summer", "autumn", "autumn", "autumn", "winter"][day.month - 1]


def easter(year):
    """The date of Easter Sunday, by the 'Anonymous Gregorian' recipe."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


@functools.lru_cache(maxsize=64)
def is_summer_time(day):
    """British Summer Time: last Sunday in March to last Sunday in October."""
    def last_sunday(month):
        end = date(day.year, month, 31)
        return end - timedelta(days=(end.weekday() + 1) % 7)
    return last_sunday(3) <= day < last_sunday(10)


@functools.lru_cache(maxsize=64)
def sun_times(day):
    """Sunrise and sunset, in minutes after midnight, for the middle of England."""
    length = 12.2 + 4.5 * math.sin(2 * math.pi * (day.timetuple().tm_yday - 80) / 365)
    noon = 12.1 + (1 if is_summer_time(day) else 0)
    return round((noon - length / 2) * 60), round((noon + length / 2) * 60)


def next_weather(rng, day, previous):
    """Tomorrow is usually a bit like today, which is most of what forecasting is."""
    swing = previous.get("swing", 0) * 0.75 + rng.gauss(-0.1, 1.7)
    temperature = round(AVERAGE_TEMPERATURE[day.month - 1] + swing)
    odds = SKIES[season_of(day)]
    halves = []
    for _ in range(2):
        if halves and rng.random() < 0.5:
            halves.append(halves[0])
            continue
        kind = rng.choices(list(odds), list(odds.values()))[0]
        if kind in ("drizzle", "rain", "storm") and temperature <= 2:
            kind = "snow"
        halves.append(kind)
    snow = previous.get("snow", 0) + 4 * halves.count("snow")
    snow = max(0, min(14, snow - max(0, temperature - 1) * 1.2))
    return dict(swing=swing, temp=temperature, am=halves[0], pm=halves[1], snow=round(snow, 1),
                frozen=temperature <= 0)


def vegetable_shows(year):
    """The two Saturdays on which vegetables are weighed: the last in February, and the second in September."""
    february = date(year, 3, 1) - timedelta(days=1)
    september = date(year, 9, 8)
    return february - timedelta(days=(february.weekday() + 2) % 7), september + timedelta(days=(5 - september.weekday()) % 7)


def show_name(day):
    return "the Winter Vegetable Show" if day.month < 6 else "the Giant Vegetable Show"


def is_drawing_day(day):
    """Mondays, unless somebody else wants the hall. The teacher goes to Cornwall for August, and has Christmas off."""
    return day.weekday() == 0 and day.day > 7 and day.month != 8 and not (day.month == 12 and day.day > 20) and (day.month, day.day) not in ((10, 31), (6, 21))


def is_raft_day(day):
    """The last Saturday in July."""
    return day.month == 7 and day.weekday() == 5 and day.day >= 25


def is_baking_day(day):
    """The second Saturday in October."""
    return day.month == 10 and day.weekday() == 5 and 8 <= day.day <= 14


# ---------------------------------------------------------------------------
# What's on. Each event: key, name, place, start and end (in hours), how keen
# people are (0 to 1), and whether it is grand enough for the newspaper.
# ---------------------------------------------------------------------------
def events_on(day):
    found = []

    def add(key, name, place, start, end, keen, grand=False):
        found.append(dict(key=key, name=name, place=place, start=int(start * 60), end=int(end * 60),
                          keen=keen, grand=grand))

    md, weekday, east = (day.month, day.day), day.weekday(), easter(day.year)
    if md == (1, 1):
        add("newyear", "the New Year's Day walk", "wood", 11, 12.5, 0.6, True)
    if md == (1, 5):
        add("wassail", "the Twelfth Night wassail", "allotments", 18, 19.5, 0.6, True)
    if day == east - timedelta(days=47):
        add("pancake", "the Pancake Race", "green", 11, 12.5, 0.7, True)
    if day == east:
        add("eggs", "the Easter egg hunt", "green", 14, 15.5, 0.7, True)
    if md == (5, 1):
        add("mayday", "the May Day dancing", "green", 11, 13, 0.7, True)
    if md == (6, 21):
        add("midsummer", "the Midsummer picnic", "pond", 18, 21, 0.8, True)
    if day.month == 7 and weekday == 5 and 8 <= day.day <= 14:
        add("fete", "the Village Fete", "green", 12, 16.5, 0.95, True)
    if day.month == 9 and weekday == 5 and day.day > 23:
        add("harvest", "the Harvest Supper", "hall", 18.5, 21.5, 0.85, True)
    if day in vegetable_shows(day.year):
        add("veg", show_name(day), "hall", 14, 16, 0.75, True)
    if day.month == 6 and weekday == 3 and 8 <= day.day <= 14:
        add("sportsday", "school sports day", "green", 13.5, 15.25, 0.45)
    if day == east + timedelta(days=39):
        add("bounds", "beating the bounds", "field", 10, 12.5, 0.4, True)
    if day.month == 4 and weekday == 5 and day.day >= 24:
        add("jumble", "the jumble sale", "hall", 14, 16, 0.55, True)
    if is_raft_day(day):
        add("rafts", "the raft race", "bridge", 14, 15.5, 0.75, True)
    if day.month == 8 and weekday == 0 and day.day >= 25:
        add("seaside", "the outing to the seaside", "green", 9, 18, 0.7, True)
    if is_baking_day(day):
        add("bakeoff", "the bake-off", "hall", 14, 16, 0.75, True)
    if md == (10, 31):
        add("halloween", "the Hallowe'en party", "hall", 18, 20, 0.7, True)
    if md == (11, 5):
        add("bonfire", "Bonfire Night", "field", 18.5, 20.5, 0.9, True)
    if md == (12, 23):
        add("carols", "carols on the green", "green", 18, 19.5, 0.85, True)
    if md == (12, 24):
        add("midnight", "the Christmas Eve service", "church", 22.5, 23.8, 0.6, True)
    if md == (12, 25):
        add("christmas", "the Christmas morning service", "church", 10, 11, 0.8, True)
    if md == (12, 26):
        add("boxing", "the Boxing Day football match", "green", 11, 13, 0.75, True)
    if md == (12, 29):
        add("panto", "the pantomime", "hall", 18.5, 21, 0.95, True)
    if md == (12, 31):
        add("nye", "the New Year's Eve party", "pub", 20.5, 23.9, 0.8, True)
    if weekday == 6 and md != (12, 25):
        add("service", "the Sunday service", "church", 10, 11, 0.45)
        if day.month in (6, 7, 8):
            add("concert", "the band on the green", "green", 15, 16.5, 0.35)
    if weekday == 0 and day.day <= 7 and not found:
        add("council", "the parish council", "hall", 19, 20.5, 0.3)
    if is_drawing_day(day):
        add("drawing", "the drawing class", "hall", 19, 20.5, 0)
    if weekday == 1 and md != (12, 29):
        add("quiz", "the pub quiz", "pub", 19.5, 21.5, 0.35)
    if weekday == 2:
        add("circle", "the knitting circle", "hall", 14, 15.5, 0.35)
    if weekday == 3 and md != (12, 29):
        add("choir", "choir practice", "church", 19, 20.5, 0.3)
    if weekday == 4 and md != (12, 29):
        if md != (12, 25):
            add("dartsnight", "darts night", "pub", 20, 22, 0.35)
        if day.month not in (9, 12) and md != (10, 31) and (day + timedelta(days=7)).month != day.month:
            add("supper", "the monthly supper", "hall", 18.5, 20.5, 0)
    if weekday == 5 and not any(e["grand"] for e in found):
        sport = "cricket" if 5 <= day.month <= 9 else "football"
        add("sport", f"the Saturday {sport}", "green", 14, 16, 0.4)
    return found
