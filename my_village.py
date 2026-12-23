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
