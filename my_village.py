"""
Your own additions to the village.

Everything in here is yours to change, and it is only ordinary Python lists.
Add something between the square brackets, save the file, and then try:

    python3 village.py --mine

which checks this file and shows you what you have added. If there is a mistake
in it, the village will tell you where, and carry on without it.

New mishaps, presents, dogs and letters turn up in the village you already have.
New names are given to babies and newcomers, and to everybody in a new village.
"""

# First names. Put each one in "speech marks", with a comma after it.
WOMENS_NAMES = [
    # "Mabel",
]
MENS_NAMES = [
    # "Horace",
]
SURNAMES = [
    # "Picklethwaite",
]
DOGS = [
    # "Professor Woof",
]

# Presents for the Secret Santa: what it is, and what it feels like when wrapped.
PRESENTS = [
    # ("a left-handed teapot", "teapot-shaped, the other way round"),
]

# Letters to the Gazette. {fact} is some piece of gossip, and {name} is who wrote it.
LETTERS = [
    # "Sir - I do not believe that {fact}, and I was there. Yours, {name}.",
]

# Things that can happen to people. Each needs:
#   where   "green", "pond", "pub", "shop", "bakery", "church", "hall", "field",
#           "wood", "bridge", "allotments", "school", "farm" or "home"
#   did     four versions of what they did, from the plain truth to the wildest rumour
#   thing   four versions of what they did it to, going the same way
#   mood    how they feel about it afterwards, from -15 (dreadful) to 15 (delighted)
# The village mixes the versions up by itself as the story gets passed on.
MISHAPS = [
    dict(where="green",
         did=["chased", "was chased by", "raced", "has gone into business with"],
         thing=["a runaway cheese", "a very large cheese", "four cheeses, abreast", "a cheese that was winning"],
         mood=6),
]

# Habits: things people do when they have nothing else on. Each needs:
#   who     "everybody", "children", "adults", a hobby, a trait, a job, or a full name
#   where   any of the places above, or "churchyard"
#   doing   what they are seen doing there
#   start   when it begins, on the 24 hour clock, so 15.5 is half past three
#   end     when it stops
# and these two are up to you:
#   days    such as ["Tuesday", "Friday"]. Leave it out for every day.
#   chance  how likely they are to do it, from 0 (never) to 1 (always). It is 0.5 if you leave it out.
HABITS = [
    # dict(who="knitting", where="green", doing="knitting a cosy for the bench", start=14, end=16, days=["Monday"]),
]


# If you would like to write some real Python, this is the place for it.
#
# Whenever somebody has nothing else to do, the village asks this function what
# they should do next. Give back a place and what they are doing, with a comma
# between them, or None to let them please themselves.
#
#   person.first, person.last, person.name      such as "Olive", "Crumb" and "Olive Crumb"
#   person.age, person.job, person.hobby        job is "" if they have not got one
#   person.traits                               a list, such as ["shy", "kind"]
#   person.mood                                 below 0 is gloomy, above 10 is cheerful
#   person.dog, person.place                    either of these can be ""
#   now.hour                                    14.5 is half past two in the afternoon
#   now.weekday, now.day, now.month, now.year   weekday is a word, such as "Tuesday"
#   now.weather, now.temperature                "clear", "cloud", "drizzle", "rain", "storm", "fog", "snow" or "wind"
#   now.dark, now.christmas                     True or False
#
# Take the # signs off the example and see what happens to the duck pond.
def what_next(person, now):
    # if now.weather == "rain" and "dreamy" in person.traits:
    #     return "pond", "watching the rain land on the ducks"
    return None
