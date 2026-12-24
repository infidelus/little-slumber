"""
What the village sees when it looks up, and everything that is said about it.

The stars are real, and so are the facts. The pictures are the village's own. Nobody in
the village has ever seen a chariot, but they know a fifty pence when they see one.

Each figure is a few lines from star to star, by name. The names are in web/stars.txt.
"""

# "small" ones want binoculars. "gather" means that it is a huddle, not a picture.
FIGURES = [
    dict(key="saucepan", name="The Saucepan", lines=["Alkaid, Mizar, Alioth, Megrez, Dubhe, Merak, Phecda, Megrez"],
         mat="It is the one that everybody knows. Start at the end of the handle.",
         story="\u201cThat is the Saucepan,\u201d says {first}. \u201cNobody has ever found a lid to fit it.\u201d",
         proper="The Plough, which is part of the Great Bear",
         fact="Look hard at the second star from the end of the handle. It is two. People have been testing their eyes on it for thousands of years, and it is free."),
    dict(key="nail", name="The Nail", lines=["Polaris"],
         mat="One star, all by itself. The two at the front of the Saucepan, away from the handle, point straight at it.",
         story="\u201cThat is the Nail,\u201d says {first}. \u201cEverything else hangs on it. I should like to know who put it in, because it has never shifted.\u201d",
         proper="Polaris, the Pole Star",
         fact="The whole sky goes round it once a day, and it stays where it is. It is always due north, so if you can see it you cannot be lost, only late."),
    dict(key="hanger", name="The Bent Coat Hanger", lines=["Caph, Schedar, Navi, Ruchbah, Segin"],
         mat="Five stars. It is a W, or an M, depending on when you look.",
         story="\u201cThe Bent Coat Hanger,\u201d says {first}. \u201cFrom when somebody shut the keys in the car.\u201d",
         proper="Cassiopeia, a queen who was put up there for boasting",
         fact="The star in the middle never had a name, so an astronaut called Virgil Ivan Grissom had it put on the charts as Navi. It is his middle name, backwards. It is still there."),
    dict(key="caretaker", name="The Caretaker", lines=["Betelgeuse, Bellatrix, Mintaka, Rigel, Saiph, Alnitak, Betelgeuse", "Alnitak, Alnilam, Mintaka"],
         mat="Three stars in a row are the belt. You can't miss it. Then the shoulders, and the boots.",
         story="\u201cThe Caretaker,\u201d says {first}. \u201cComes round every winter to see who has left a window open. That is the bunch of keys, hanging off the belt.\u201d",
         proper="Orion, the Hunter",
         fact="One of the keys is not a star. It is a cloud, in which stars are being made. And the orange shoulder, Betelgeuse, is going to blow up. It might be tonight, or in a hundred thousand years."),
    dict(key="stool", name="The Milking Stool", lines=["Vega, Deneb, Altair, Vega"],
         mat="Three stars, all bright, and a long way apart. It takes up a good deal of the sky.",
         story="\u201cThe Milking Stool,\u201d says {first}. \u201cThree legs, so it will stand up anywhere.\u201d",
         proper="The Summer Triangle, which is three corners of three other things",
         fact="On a dark night you can see the Milky Way running straight through the middle of it. {first} does not think that this is a coincidence."),
    dict(key="aunts", name="The Seven Aunts", lines=["Atlas, Alcyone, Merope, Electra, Taygeta, Maia, Alcyone"], gather=True,
         mat="A little huddle of them, all standing too close together. Any one of them will do.",
         story="\u201cThe Seven Aunts,\u201d says {first}. \u201cMost people can only count six. The other one is in the kitchen.\u201d",
         proper="The Pleiades, or the Seven Sisters",
         fact="There are really about a thousand of them, which is what happens when you start inviting people."),
    dict(key="question", name="The Question Mark", lines=["Regulus, Eta Leonis, Algieba, Adhafera, Rasalas, Algenubi"],
         mat="It is back to front. The dot at the bottom is the bright one.",
         story="\u201cThe Question Mark,\u201d says {first}. \u201cNobody can remember what the question was.\u201d",
         proper="The head of Leo, the Lion",
         fact="The dot is Regulus. It spins right round every sixteen hours, so fast that it is a good deal wider than it is tall. It is not the only one."),
    dict(key="kite", name="The Kite", lines=["Arcturus, Izar, Delta Bo\u00f6tis, Nekkar, Seginus, Rho Bo\u00f6tis, Arcturus"],
         mat="Follow the curve of the Saucepan's handle until you come to something bright. That is the bottom of it.",
         story="\u201cThe Kite,\u201d says {first}. \u201cI let go of it when I was nine.\u201d",
         proper="Bo\u00f6tes, who is looking after some oxen. There are no oxen",
         fact="The bright one is Arcturus. In 1933 somebody caught its light in a telescope, and used it to switch on the World's Fair in Chicago."),
    dict(key="door", name="The Barn Door", lines=["Alpheratz, Scheat, Markab, Algenib, Alpheratz"],
         mat="Four stars, in a big square, with hardly anything inside it.",
         story="\u201cThe Barn Door,\u201d says {first}. \u201cLeft open, as usual. That is how the horse got out.\u201d",
         proper="The Square of Pegasus, who is a horse, with wings, upside down",
         fact="Count the stars inside the door. Most people can't see any. If you can see a dozen, it is a very dark night, and you have very good eyes."),
    dict(key="twins", name="The Twins Who Aren't Speaking", lines=["Castor, Mebsuta, Tejat", "Pollux, Wasat, Mekbuda, Alhena"],
         mat="Two bright stars for the heads, side by side, with a thin person attached to each.",
         story="\u201cThe Twins Who Aren't Speaking,\u201d says {first}. \u201cIt was about a wardrobe.\u201d",
         proper="Gemini",
         fact="Castor, the whiter one, is really six stars, all going round one another. Pollux is only one, and is brighter. It may not have been about the wardrobe."),
    dict(key="dog", name="Next Door's Dog", lines=["Mirzam, Sirius, Wezen, Adhara", "Wezen, Aludra"],
         mat="Find the brightest star in the whole sky, and see what is attached to it.",
         story="\u201cNext Door's Dog,\u201d says {first}. \u201cIt follows the Caretaker about. It is not the Caretaker's.\u201d",
         proper="Canis Major, the Great Dog",
         fact="The bright one is Sirius. It is only fifty million million miles away, which up there really is next door."),
    dict(key="wishbone", name="The Wishbone", lines=["Elnath, Ain, Prima Hyadum, Aldebaran, Tianguan"],
         mat="A long thin V, with something orange near the point of it.",
         story="\u201cThe Wishbone,\u201d says {first}. \u201cNobody can get near enough to pull it.\u201d",
         proper="Taurus, the Bull, or at any rate the horns",
         fact="The orange one is Aldebaran, which is Arabic for the one who follows. It has been going round after the Seven Aunts for ever, and has not thought of anything to say."),
    dict(key="fifty", name="The Fifty Pence", lines=["Capella, Menkalinan, Mahasim, Elnath, Hassaleh, Capella"],
         mat="Five corners. It ought to have seven.",
         story="\u201cThe Fifty Pence,\u201d says {first}. \u201cIt has the wrong number of sides. Somebody was given it in their change.\u201d",
         proper="Auriga, the Charioteer",
         fact="The very bright one is Capella, which means the little goat. The charioteer is carrying it, and two smaller ones, and nobody has ever properly explained this."),
    dict(key="scarecrow", name="The Scarecrow", lines=["Deneb, Sadr, Eta Cygni, Albireo", "Aljanah, Sadr, Fawaris"],
         mat="A big cross, with long arms, standing in the Milky Way.",
         story="\u201cThe Scarecrow,\u201d says {first}. \u201cThere is a Crow up there as well, and when this is overhead you never see it. So it works.\u201d",
         proper="Cygnus, the Swan",
         fact="The head is Deneb. It is so far away that nobody is sure how far. If it were as near as Sirius, it would give you a shadow at night."),
    dict(key="smile", name="The Smile", lines=["Theta Coronae Borealis, Nusakan, Alphecca, Gamma Coronae Borealis, Delta Coronae Borealis, Epsilon Coronae Borealis, Iota Coronae Borealis"], small=True,
         mat="Small, and curved, a little way along from the Kite.",
         story="\u201cThe Smile,\u201d says {first}. \u201cIt is the only one up there that looks pleased to see you.\u201d",
         proper="Corona Borealis, the Northern Crown",
         fact="There is a star next to it that is much too faint to see. In 1866 it blazed up for a few nights, and in 1946 it did it again. Then it went back to being nobody."),
    dict(key="line", name="The Washing Line", lines=["Alpheratz, Delta Andromedae, Mirach, Almach"],
         mat="It starts at one corner of the Barn Door, and there are three more pegs.",
         story="\u201cThe Washing Line,\u201d says {first}. \u201cSomebody has left a hankie on it.\u201d",
         proper="Andromeda",
         fact="The hankie is a smudge, a little way above the third peg. It is another galaxy, two and a half million light years away. It is coming towards us, but not this week."),
    dict(key="flowerpot", name="The Flowerpot", lines=["Pi Herculis, Eta Herculis, Zeta Herculis, Epsilon Herculis, Pi Herculis"], small=True,
         mat="Four stars, further apart at one end than at the other. It has usually been knocked over.",
         story="\u201cThe Flowerpot,\u201d says {first}. \u201cNothing has ever come up in it.\u201d",
         proper="The middle of Hercules",
         fact="On one side of it is a ball of three hundred thousand stars. In 1974 somebody sent them a message by radio. It takes about 25,000 years to get there, so there is no use waiting up."),
    dict(key="stick", name="The Hockey Stick", lines=["41 Arietis, Hamal, Sheratan, Mesarthim"],
         mat="A long handle, and a little crook at the end.",
         story="\u201cThe Hockey Stick,\u201d says {first}. \u201cIt went up during the match against {over}, and it has not come down. Nobody has owned up.\u201d",
         proper="Aries, the Ram",
         fact="If you were born in the first week of April, your horoscope says that the Sun was in here. It was next door, in Pisces. The sky has moved on since horoscopes were invented, and nobody has told them."),
    dict(key="tablecloth", name="The Tablecloth", lines=["Gienah, Algorab, Kraz, Minkar, Gienah"], small=True,
         mat="Four stars, low down in the south, and not quite square.",
         story="\u201cThe Tablecloth,\u201d says {first}. \u201cIt has been put on crooked, and nobody can reach.\u201d",
         proper="Corvus, the Crow",
         fact="The story is that the crow was sent to fetch a cup of water, stopped to wait for some figs to get ripe, and said that it had been held up by a snake. That is what it is doing up there."),
    dict(key="spoon", name="The Egg Spoon", lines=["Polaris, Yildun, Epsilon Ursae Minoris, Zeta Ursae Minoris, Kochab, Pherkad, Eta Ursae Minoris, Zeta Ursae Minoris"],
         mat="The end of the handle is the Nail. The bowl is easy, and the bits in between are very faint.",
         story="\u201cThe Egg Spoon,\u201d says {first}. \u201cIt goes with the Saucepan.\u201d",
         proper="The Little Bear",
         fact="The brightest star in the bowl is Kochab. Three thousand years ago it was nearer the middle of things than the Nail was, and people steered by that instead. They take it in turns."),
    dict(key="shed", name="The Shed", lines=["Alderamin, Zeta Cephei, Iota Cephei, Alfirk, Alderamin", "Alfirk, Errai, Iota Cephei"],
         mat="Draw a house, as you did when you were five. When it is high up, it is upside down.",
         story="\u201cThe Shed,\u201d says {first}. \u201cIt blew over in the gale, and nobody has put it back.\u201d",
         proper="Cepheus, a king. The queen is the Bent Coat Hanger",
         fact="There is a star near one corner that gets brighter and dimmer every five days and nine hours. Henrietta Leavitt worked out how to use the ones that do that to measure the universe."),
    dict(key="scuttle", name="The Coal Scuttle", lines=["Vega, Zeta Lyrae, Sheliak, Sulafat, Delta Lyrae, Zeta Lyrae"], small=True,
         mat="Very small, and hanging from one of the brightest stars of all.",
         story="\u201cThe Coal Scuttle,\u201d says {first}. \u201cThat is Vega, on the end of the handle, where it has been polished.\u201d",
         proper="Lyra, the Lyre, which is a small harp",
         fact="Fourteen thousand years ago, Vega was the Nail. It is due for another turn in about twelve thousand."),
    dict(key="teapot", name="The Top of the Teapot", lines=["Alnasl, Kaus Media, Kaus Borealis, Phi Sagittarii, Nunki, Tau Sagittarii, Ascella, Phi Sagittarii, Kaus Media"], small=True,
         mat="Low down in the south, in summer, and only just above the hedge.",
         story="\u201cThe Top of the Teapot,\u201d says {first}. \u201cThe rest is behind the hedge. You would have to go to France to see it poured.\u201d",
         proper="Sagittarius, the Archer",
         fact="The middle of our whole galaxy is just past the end of the spout, 26,000 light years away. You can't see it for dust."),
]

# What somebody lying on a blanket in the dark is like, by the first thing you would say about them.
LYING = {
    "chatty": "{first} has been talking since it got dark, and moves over to make room for you.",
    "nosy": "{first} says that from here you can see exactly who is still up.",
    "kind": "{first} has brought a second blanket, in case anybody came.",
    "grumpy": "\u201cShh,\u201d says {first}, although nobody had said anything.",
    "shy": "{first} likes it out here. Nobody expects you to look at them.",
    "proud": "{first} worked all of these out without looking anything up, and would like you to know that.",
    "dreamy": "{first} has not said anything for some time, but moves over.",
    "tidy": "{first} thinks that there are too many of them, and that they could have been better spaced out.",
    "daring": "{first} says that if anybody ever comes down and asks for volunteers, the answer is yes.",
    "honest": "\u201cI made these up,\u201d says {first}. \u201cBut so did whoever did the other ones.\u201d",
    "early": "{first} is going to be very tired in the morning, and has decided not to think about it.",
    "nightowl": "{first} is wide awake. It is the rest of the village that has got it wrong.",
}
GONE_IN = "{first} has gone in, and has left a pile of beer mats where you would find them."
NOT_YET = "{first} comes out on clear nights, at about {at}, and has left a pile of beer mats where you would find them."
ALL_FOUND = "That is all of them, until somebody thinks of some more."
NONE_UP = "You have found all of the ones that are up at the moment. The sky turns, though. Look again later tonight, or at another time of year."

LIGHT = "It is light. There are just as many stars up there as there were last night, and you can't see one of them. It will be dark enough at about {at}."
SOLID = {
    "drizzle": "It is drizzling. There is nothing up there to see but the underside of a cloud.",
    "rain": "It is raining. The stars are all still there, on the dry side.",
    "storm": "There is a great deal going on in the sky, but none of it is stars.",
    "fog": "It is foggy. You can't see your own boots, let alone Jupiter.",
    "snow": "It is snowing. The stars are all still there, on the other side of it.",
}
CLOUDY = "It is cloudy, but there are gaps, if you wait."

# How far away they are, in light years (or nothing, where nobody is sure), and something to say about them.
STARS = {
    "Sirius": (8.6, "It is the brightest star in the sky, apart from the one that you have to wear a hat for."),
    "Arcturus": (36.7, "It is orange because it is getting on a bit."),
    "Vega": (25, "In 1850 it was the first star ever to have its photograph taken, not counting the Sun."),
    "Capella": (43, "It looks like one star. It is four, which is the sort of thing that goes on."),
    "Rigel": (None, "It is about a hundred thousand times as bright as the Sun, and it is just as well that it is where it is."),
    "Procyon": (11.5, "It means \u201cbefore the dog\u201d, because it gets up before Sirius does."),
    "Betelgeuse": (None, "If it were where the Sun is, we should be inside it."),
    "Altair": (16.7, "It spins right round in about nine hours, and it shows."),
    "Aldebaran": (65, "It is Arabic for \u201cthe one who follows\u201d."),
    "Antares": (None, "It means \u201cthe rival of Mars\u201d, because they are the same colour. Mars has never mentioned it."),
    "Spica": (250, "It is two stars, so close together that they have pulled each other out of shape."),
    "Pollux": (34, "It has a planet of its own, bigger than Jupiter."),
    "Fomalhaut": (25, "There is nothing else bright for some way in any direction, and it is thought to prefer it."),
    "Deneb": (None, "It is about two thousand light years away, give or take six hundred. Nobody has a tape measure."),
    "Regulus": (79, "It means \u201cthe little king\u201d."),
    "Castor": (51, "It is really six stars, all going round one another."),
    "Alphard": (180, "It means \u201cthe one on its own\u201d, and you can see why."),
    "Alioth": (83, "It is the brightest one in the Saucepan, though there is not much in it."),
    "Dubhe": (123, "Five of the stars in the Saucepan are all going the same way together. This is one of the other two."),
    "Alkaid": (104, "Five of the stars in the Saucepan are all going the same way together. This is one of the other two. One day it will not be a saucepan."),
    "Mizar": (83, "There is another one right beside it, called Alcor. If you can see both, there is nothing wrong with your eyes."),
    "Alcor": (82, "If you can see that this is not the same star as Mizar, there is nothing wrong with your eyes."),
    "Merak": (80, "This and the one next to it, Dubhe, point straight at the Pole Star."),
    "Phecda": (83, ""), "Megrez": (81, "It is the faintest one in the Saucepan, and is where the handle is screwed on."),
    "Polaris": (430, "Everything else goes round this one."),
    "Kochab": (131, "It has had its turn at being the Pole Star, more or less."),
    "Thuban": (300, "When the Pyramids were being built, this was the Pole Star."),
    "Algol": (90, "Every two days and twenty-one hours it goes dim, because there is another star in the way. People used to think that it was winking at them, and did not like it."),
    "Mira": (None, "Most of the time you can't see it at all. It comes back about every eleven months, as if nothing had happened."),
    "Denebola": (36, "It means \u201cthe lion's tail\u201d."),
    "Alphecca": (75, "It is the jewel in the Northern Crown, or the gold tooth in the Smile."),
    "Rasalhague": (49, "It means \u201cthe head of the snake charmer\u201d."),
    "Schedar": (230, ""), "Caph": (55, ""), "Alderamin": (49, "It is on the list to be the Pole Star, in about five and a half thousand years."),
    "Navi": (None, "It is an astronaut's middle name, backwards."),
    "Almach": (None, "Through a telescope it is two stars: a gold one and a blue one."),
    "Albireo": (None, "Through a telescope it is two stars: a gold one and a blue one. It is everybody's favourite."),
    "Rotanev": (None, "Read it backwards, and then do the same with Sualocin, next to it. Nicolaus Venator worked at the observatory, put them in the catalogue, and waited for somebody to notice."),
    "Sualocin": (None, "Read it backwards, and then do the same with Rotanev, next to it. Nicolaus Venator worked at the observatory, put them in the catalogue, and waited for somebody to notice."),
    "Cor Caroli": (None, "It means \u201cCharles's heart\u201d. Nobody can agree which Charles."),
    "Porrima": (38, "It is two stars, exactly alike. They go round each other once every 169 years, and are in no hurry."),
    "Zubeneschamali": (None, "It has the best name in the sky. It means \u201cthe northern claw\u201d, from when it belonged to the Scorpion."),
    "Zubenelgenubi": (None, "It means \u201cthe southern claw\u201d, from when it belonged to the Scorpion."),
    "Vindemiatrix": (110, "It means \u201cthe grape picker\u201d. When it came up just before the Sun, it was time to start."),
    "Enif": (None, "It means \u201cthe nose\u201d. It is the horse's."),
    "Menkar": (None, "It means \u201cthe nostril\u201d. It is the whale's."),
    "Hamal": (66, "It means \u201cthe lamb\u201d."),
    "Alpheratz": (97, "It belongs to the lady next door, and the Barn Door has borrowed it for a corner."),
    "Garnet Star": (None, "It is one of the biggest stars that anybody knows of. If it were where the Sun is, we should be inside it, and so would Mars."),
    "Ran": (10.5, "It is rather like the Sun. In 1960 somebody pointed a radio telescope at it for a few weeks, in case anybody was in."),
    "Tau Ceti": (11.9, "It is rather like the Sun. In 1960 somebody pointed a radio telescope at it for a few weeks, in case anybody was in."),
    "61 Cygni": (11.4, "It does not look like much, but in 1838 it was the first star that anybody managed to measure the distance to."),
    "Helvetios": (50, "You can hardly see it. In 1995 it was the first star like ours that was found to have a planet."),
    "Bellatrix": (250, ""), "Elnath": (134, "It belongs to the Bull. The Fifty Pence has borrowed it."), "Menkalinan": (81, ""), "Alhena": (109, ""), "Muphrid": (37, ""), "Tabit": (26.3, ""),
    "Achird": (19.4, "It is one of the nearest that you can see, and looks a good deal like the Sun would from there."), "Errai": (46, "In about a thousand years it will be the Pole Star. It knows."),
    "Chara": (27.5, ""), "Beta Comae Berenices": (30, ""), "Zeta Leporis": (70.5, ""), "Heze": (74, ""), "Sabik": (88, ""), "Cursa": (89, "It means \u201cthe footstool\u201d. It is under the Caretaker's boot."), "Diphda": (96, ""),
    "Sheratan": (59.6, ""), "Wasat": (60.5, ""), "Mothallah": (63, ""),
}

# Things that are not stars. Where they are, and how wide.
SMUDGES = [
    ("The Andromeda Galaxy", 10.68, 41.27, 1.6, "That is not a star. It is another galaxy, with about a million million stars in it, and it is as far as anybody can see without a telescope. The light left it two and a half million years ago, before there were any people."),
    ("The Orion Nebula", 83.82, -5.39, .8, "That is not a star. It is an enormous cloud, about 1,300 light years away, and there are new stars being made in it now."),
    ("The Beehive", 130.1, 19.67, 1.1, "That is a swarm of about a thousand stars. The Romans said that if you couldn't see it on a clear night, it was going to rain."),
    ("The Double Cluster", 34.95, 57.13, .9, "That is two swarms of stars, side by side. They are both very pleased with themselves."),
    ("The Great Cluster in Hercules", 250.42, 36.46, .4, "That is a ball of about three hundred thousand stars. Somebody has sent them a message, and they will get it in about 25,000 years."),
]

PLANETS = {
    "Mercury": "You are lucky. Most people never see it at all.",
    "Venus": "It is brighter than any star, and is reported to the constable about twice a year.",
    "Mars": "It is red because it is rusty. So would you be.",
    "Jupiter": "It is bigger than all the other planets put together, and does not go on about it.",
    "Saturn": "It has rings. You can't see them from a field, and will have to take it on trust.",
}
MOON = "Twelve people have walked about on it, and one of them played golf."

# Shooting stars. When there are most of them, for how many days either side, how many in an hour if it were perfect, and where they seem to come from.
SHOWERS = [
    dict(name="the Quadrantids", month=1, day=3, wide=.5, many=110, at=(230, 49), about="They are named after a constellation that was abolished in 1922."),
    dict(name="the Lyrids", month=4, day=22, wide=1.2, many=18, at=(271, 34), about="Somebody in China wrote about these in 687 BC."),
    dict(name="the Perseids", month=8, day=12, wide=2.5, many=100, at=(48, 58), about="They are crumbs from a comet called Swift-Tuttle, which was last here in 1992, and is due back in 2126."),
    dict(name="the Orionids", month=10, day=21, wide=3, many=20, at=(95, 16), about="They are crumbs from Halley's Comet."),
    dict(name="the Leonids", month=11, day=17, wide=1.2, many=15, at=(152, 22), about="In 1833 there were so many that people went out into the street to be ready for the end of the world."),
    dict(name="the Geminids", month=12, day=14, wide=1.3, many=140, at=(112, 33), about="They are crumbs from a lump of rock called Phaethon, and not from a comet at all, which annoys people."),
    dict(name="the Ursids", month=12, day=22, wide=1, many=10, at=(217, 76), about="There are not many of these, and it is usually cloudy, but nobody likes to leave them out."),
]
SHOWER_TONIGHT = "Tonight is one of the best nights of the year for shooting stars. {first} is taking a blanket to the green, as soon as it is dark."
SHOWER_AFTER = "{first} counted {n} shooting stars last night, and has run out of things to wish for."

# What you can wish for. Nobody can prove that any of it works.
WISHES = {"fine": "a fine day tomorrow", "snow": "snow", "friends": "{a} and {b} to get on better", "luck": "something nice to happen to {a}", "secret": "something that you would rather not say"}
WISHED = "You have made a wish. You are not supposed to say what it was, and nobody asks."
WISH_CAME = {
    "fine": "It is a beautiful morning. Nobody had been expecting one.",
    "snow": "It has snowed. Nobody can account for it, and everybody has gone to look for a tray.",
    "friends": "{a} and {b} were seen having a perfectly pleasant conversation. Neither of them knows how it started.",
    "luck": "{a} has found a ten pound note in an old coat, and has been cheerful about it all morning.",
}

# Names for the ones that you make up yourself. {dog}, {one} and {two} are real.
OWN_NAMES = ["{one}'s Umbrella", "{two}'s Other Sock", "{dog}, Sitting", "{dog}, Not Sitting", "The Wheelbarrow", "The Bus That Did Not Stop", "The Queue", "The Deckchair", "The Left Wellington", "The Small Argument", "The Large Argument", "The Goose",
             "{one} Asleep", "The Ironing Board", "The Leaning Fence", "The Handbag", "The Parish Council", "{two} Reversing", "The Watering Can", "The Trifle", "The Lost Trowel", "The Ladder", "The Moustache", "The Tortoise", "{one}'s Hat", "The Trombone"]
OWN_VERDICTS = ["\u201cYes,\u201d says {first}, after some time. \u201cI suppose that it could be.\u201d", "{first} looks at it with one eye, and then with the other, and says that it is as good as Pisces.", "\u201cI have never seen that before,\u201d says {first}, \u201cand now I shall never see anything else.\u201d",
                "{first} asks which way up it is meant to be, and then says that it does not matter.", "\u201cIt has been up there all this time,\u201d says {first}, \u201cand nobody said.\u201d"]
OWN_NEWS = "There is a new constellation over {village}. It is called {name}, and {other} can't see it."

# On the wireless, at five past ten.
UP_THERE_START = "This is the Local Service. It is {at}, and here is What Is Up There, for anybody who has gone out to look at it."
UP_THERE_CLOUD = "If you go out now, what is up there is a cloud. Behind it, however, are the following."
UP_THERE_CLEAR = "Go out, and stand with your back to the pub. Give your eyes ten minutes. They have been indoors."
UP_THERE_LIGHT = "It is not properly dark yet, so bring a chair."
UP_THERE_NONE = "There are no planets about tonight. We have looked."
UP_THERE_FIGURE = "Of the others, {name} is {where}. {proper}, if you are writing it down."
UP_THERE_SHOWER = "It is also a good night for {shower}, which are shooting stars. {about}"
UP_THERE_END = ["That is what is up there. It will all be back tomorrow, four minutes earlier.", "That is all. Please do not wave torches about.", "Mind the pond on your way home."]
