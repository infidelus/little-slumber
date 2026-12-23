"""
The scripts for the village pantomime, and what can go wrong with them.

Every pantomime has the same six parts, so that anybody can be cast in anything:
a hero, a villain, a dame, a fairy, and an animal with somebody at each end.

Each line of a play is (who, words). As well as the six parts, "who" can be:
  scene    the scenery changes
  boo      the audience is expected to boo
  behind   the audience is expected to shout "He's behind you!"
  oh       "Oh no it isn't!"
  fight    the hero and the villain, with wooden swords
In the words, {hero}, {villain}, {dame}, {front}, {back} and {fairy} are the names of the parts.
"""

PLAYS = {
    "Jack and the Beanstalk": dict(
        scenery="beanstalk", beast="cow",
        parts=dict(hero="Jack", villain="Giant Blunderbore", dame="Dame Trott", front="Daisy the Cow (front)", back="Daisy the Cow (back)", fairy="the Bean Fairy"),
        lines=[
            ("scene", "A cottage kitchen, painted by the infants. The door opens the wrong way."),
            ("fairy", "I am the Bean Fairy, kind and true. I've come to tell the plot to you."),
            ("villain", "Fee, fi, fo, fum! I smell a crowd. I'll eat you all. Is that allowed?"),
            ("boo", "Boo!"),
            ("dame", "Hello, boys and girls! We're so poor that the mice bring their own sandwiches."),
            ("hero", "Mother, we have nothing left to sell but the cow."),
            ("front", "Moo?"),
            ("back", "(There is a short, thoughtful silence from the rear.)"),
            ("dame", "Not Daisy! She's one of the family. She's got your father's legs."),
            ("hero", "I met a man who gave me five magic beans for her."),
            ("dame", "Beans? BEANS? You know what beans do to your grandmother!"),
            ("back", "(The back legs cross themselves.)"),
            ("scene", "Night falls, and so does part of the cottage. A beanstalk goes up on a string."),
            ("fairy", "Grow, magic beanstalk, tall and green! The finest plant you've ever seen."),
            ("hero", "I shall climb it, and find our fortune! Has anybody seen the Giant?"),
            ("behind", "He's behind you!"),
            ("villain", "There is nobody here. It is only a very large cloud with boots on."),
            ("oh", "Oh no it isn't!"),
            ("hero", "Then have at you, sir, cloud or no cloud!"),
            ("fight", "They fight, up and down the beanstalk, which was not built for it."),
            ("front", "Moo!"),
            ("back", "(The rear of the cow charges. The front had not been told.)"),
            ("villain", "Curses! Beaten by a cow! I shall go away and be a vegetarian."),
            ("dame", "We're rich! We can have the heating on, and a biscuit each!"),
            ("fairy", "So plant your beans, and love your cow, and that's the end. You may clap now."),
        ]),
    "Cinderella": dict(
        scenery="palace", beast="horse",
        parts=dict(hero="Cinderella", villain="Baroness Hardup", dame="Ugly Sister Griselda", front="Dobbin the Horse (front)", back="Dobbin the Horse (back)",
                   fairy="the Fairy Godmother"),
        lines=[
            ("scene", "Hardup Hall. The fireplace is real, in the sense that it is a real box."),
            ("hero", "Another day of scrubbing, and not a kind word from anybody but the horse."),
            ("front", "Neigh."),
            ("back", "(A tail is swished, using a hand.)"),
            ("villain", "Cinderella! You have missed a bit. It is the ceiling."),
            ("boo", "Boo!"),
            ("dame", "I'm the pretty one. Stop laughing, madam, I can see your hat."),
            ("dame", "The Prince is having a ball! I've been on a diet for it. I've had three lunches and I'm starving."),
            ("hero", "May I go to the ball?"),
            ("villain", "You? You have nothing to wear, and it is on back to front."),
            ("scene", "The kitchen, later. The moon is lowered, and then raised, and then left where it is."),
            ("fairy", "Dry your eyes, my dear, don't bawl. By hook or crook, you'll see that ball!"),
            ("fairy", "This marrow is a coach, you'll find. Please use your eyes, and please be kind."),
            ("front", "Neigh!"),
            ("back", "(The hind legs set off for the ball on their own.)"),
            ("hero", "I must be home by midnight. Has anybody seen the Baroness?"),
            ("behind", "She's behind you!"),
            ("villain", "That slipper is mine! It is exactly my size, if I leave my foot out of it."),
            ("oh", "Oh no it isn't!"),
            ("dame", "Let me try! Push! Not you, vicar. Push!"),
            ("fight", "They fight over the slipper, which is a wellington that has been sprayed."),
            ("back", "(The back of the horse sits on the Baroness. This gets the biggest cheer of the night.)"),
            ("hero", "It fits! I shall marry the Prince, when we find somebody to be him."),
            ("villain", "Foiled by footwear! I shall retire to Bournemouth."),
            ("fairy", "So wash your feet, and dream your dream. The hall is needed for the badminton team."),
        ]),
    "Dick Whittington": dict(
        scenery="london", beast="cat",
        parts=dict(hero="Dick Whittington", villain="King Rat", dame="Sarah the Cook", front="Tommy the Cat (front)", back="Tommy the Cat (back)", fairy="Fairy Bowbells"),
        lines=[
            ("scene", "London, as seen by somebody who has been told about it."),
            ("fairy", "In London town, where streets are gold, or so the tourist board has told..."),
            ("hero", "I have walked for six days with only my cat for company."),
            ("front", "Miaow."),
            ("back", "(The cat is unusually large. Nobody mentions it.)"),
            ("villain", "I am King Rat! I have been in your larder, and I did not think much of it."),
            ("boo", "Boo!"),
            ("dame", "Who wants to see my dumplings? Don't all put your hands up. Oh. Well, one of you might have."),
            ("hero", "Madam, I am looking for work, and a bit of cheese."),
            ("dame", "You can start in the kitchen. Mind the custard. It's load-bearing."),
            ("villain", "I shall steal the cheese, and the boy shall have the blame!"),
            ("front", "Hiss!"),
            ("back", "(The back half has not heard, and is still purring.)"),
            ("scene", "Highgate Hill. It is the same scenery, with a cloth over it."),
            ("hero", "They have sent me away. But hark! I hear the bells."),
            ("fairy", "Turn again, Dick, don't be glum! The bells say so. So does my mum."),
            ("hero", "I shall go back! But where is King Rat?"),
            ("behind", "He's behind you!"),
            ("villain", "This is not a tail. It is a dressing-gown cord."),
            ("oh", "Oh no it isn't!"),
            ("fight", "They fight, with a sword each and a cheese between them."),
            ("back", "(The cat pounces, in instalments.)"),
            ("villain", "Beaten! I am going to the country, where they appreciate vermin."),
            ("dame", "Three cheers for Dick, Lord Mayor of London! And who's going to wash up?"),
            ("fairy", "So mind the gap, and feed the cat. Now home to bed, and that is that."),
        ]),
}

# What suits each part, and what does not: (traits that help, traits that hinder).
SUITS = dict(hero=(("daring", "kind", "early"), ("grumpy", "shy")), villain=(("grumpy", "proud", "nightowl"), ("kind", "shy")),
             dame=(("chatty", "nosy", "daring"), ("shy", "tidy")), front=(("tidy", "honest", "early"), ("dreamy", "chatty")),
             back=(("shy", "kind", "dreamy"), ("proud", "nosy")), fairy=(("dreamy", "kind", "tidy"), ("grumpy", "honest")))
HINTS = dict(hero="Wants somebody brave and good-hearted, who will be up in time.", villain="Wants a sneer. Some people have one already.",
             dame="Wants somebody who never stops talking and will ask anybody anything.", front="Wants somebody neat and reliable, who can say \u2018moo\u2019 and mean it.",
             back="Wants somebody who does not mind that nobody will ever know.", fairy="Wants somebody gentle, slightly elsewhere, and careful with a wand.")

OPENINGS = ["The lights go down. {n} people stop rustling, and then start again. The piano begins, a little ahead of everybody.",
            "{n} people are on chairs meant for the infants. The curtain opens, sticks, and is helped.",
            "The {village} Players' banner has been hung upside down. {n} people agree not to say anything."]
LEAK = "It is wet outside, and the hall roof has joined in. A bucket is placed centre stage, and will be there all evening."
SNOW = "There is snow on the roof and snow on the stage. The second sort was meant to be for the end."
UNDERSTUDY = "The part of {part} is read from the book by the hall caretaker's broom, held up by the pianist."
DOG = "{dog} has recognised {name}, and joins {them} on stage. It is the best entrance of the evening."

# What people do on stage, being who they are. There is a good deal of it about.
MOMENTS = {
    "chatty": ["{name} adds a bit. Then {name} adds a bit to the bit.", "{name} waves to somebody in the third row and asks after a knee.",
               "{name} tells a story about a bus. It is not in the script, and it is not short."],
    "nosy": ["{name} breaks off to ask the front row what is in the bag.", "{name} has noticed who is sitting with whom, and says so.",
             "{name} looks behind the scenery, on stage, to see how it is done."],
    "kind": ["{name} stops to ask whether everybody can see.", "{name} apologises to the person {name} has just been rude to.",
             "{name} lends the prompter a cardigan, in the middle of a speech."],
    "grumpy": ["{name} says it exactly as it is written, including the punctuation.", "{name} sighs. It can be heard in the car park.",
               "{name} remarks that this never happened in the old hall."],
    "shy": ["{name} says it to the curtain, and the curtain seems to enjoy it.", "{name} is asked to speak up by eleven people, and goes the colour of the fire bucket.",
            "{name} delivers the line perfectly, from the wings."],
    "proud": ["{name} bows. Nothing has happened yet, but {name} bows.", "{name} moves two steps into the light, and one step in front of everybody else.",
              "{name} does it again, for those who missed it."],
    "dreamy": ["{name} stops, and looks at the painted moon for some time. The prompter gives the line. The front row gives the line.",
               "{name} gives a line from a different pantomime. It is rather a good one.", "{name} has wandered off. {name} is wandered back on."],
    "tidy": ["{name} straightens the scenery.", "{name} picks up the magic dust with a dustpan, and will not go on until it is done.",
             "{name} folds the enemy's cloak."],
    "daring": ["{name} jumps off the piano. It was not discussed.", "{name} swings in on the curtain. The curtain comes too.",
               "{name} attempts a cartwheel, and completes a good three quarters of it."],
    "honest": ["{name} tells the children that it is only the caretaker's broom handle.", "{name} admits to having forgotten the next bit.",
               "{name} says it, and adds that {name} would not have put it like that."],
    "early": ["{name} comes in a page too soon, and waits there, looking ready.", "It is past {name}'s bedtime. The yawn goes round the whole hall.",
              "{name} has given everybody else's line, so as to get on."],
    "nightowl": ["{name} is just waking up, and improves from here.", "{name} asks if it could be done again with the lights lower.",
                 "{name} gives it the full midnight, and a baby starts to cry."],
}
# The same people, in the right part.
TRIUMPHS = {
    ("hero", "daring"): "{name} leaps on to the table and says it from there. Somebody whistles.",
    ("hero", "kind"): "{name} means it. There is a sniff from the back row, and then several.",
    ("hero", "early"): "{name} has known these lines since August, and it shows.",
    ("villain", "grumpy"): "{name} glares at the audience until they apologise. No acting has been detected, and none is needed.",
    ("villain", "proud"): "{name} laughs a laugh that starts in the boots. Two children have to be taken out, and ask to come back.",
    ("villain", "nightowl"): "{name} seems to bring the dark in along with {them}. The front row moves back a row.",
    ("dame", "chatty"): "{name} leaves the script altogether for four minutes. It is the funniest thing that has ever happened in the hall.",
    ("dame", "nosy"): "{name} reads out what the front row had for lunch, from the evidence. The front row is helpless.",
    ("dame", "daring"): "{name} sits on the doctor's knee, and then through the doctor's chair. The hall roars.",
    ("front", "tidy"): "{name} trots a perfect circle, and wipes its feet. There is applause for the feet.",
    ("front", "honest"): "{name} looks out through the mouth and nods to the audience, and somehow it is the animal that nods.",
    ("front", "early"): "{name} hits every cue on the dot. The pianist begins following the animal.",
    ("back", "shy"): "Nobody can see {name}. Free at last, {name} does a tap dance. There is uproar, and nobody knows whom to congratulate.",
    ("back", "kind"): "{name} carries the whole weight of it, and pats the front half when it gets a line wrong.",
    ("back", "dreamy"): "{name} sways to some music of {their} own. The animal has never looked so happy.",
    ("fairy", "dreamy"): "{name} seems to be listening to something nobody else can hear. The hall goes quiet, to listen as well.",
    ("fairy", "kind"): "{name} gives every child in the front row a pinch of glitter, and a wish each.",
    ("fairy", "tidy"): "{name}'s wand lights up exactly when it should. People gasp. It has never done that before.",
}
FIGHTS = [
    ["This is not the fight that was rehearsed. {a} and {b} have been waiting for this since something was said about a hedge.",
     "{a} says \u2018take that\u2019. {b} takes it, and gives it back. The vicar has to stand up."],
    ["It goes one, two, three, duck. {a} forgets to duck. {b} says sorry, in character.",
     "The swords are bendy, and get bendier. It is declared a draw and won by {a}, for the sake of the plot."],
    ["{a} and {b} stop twice to make sure that nobody is hurt, and once for a sip of water.",
     "{a} and {b} have practised this in the lane every evening for a week. It is startlingly good. Somebody throws a hat."],
]
HALVES = [
    ["{front} and {back} are not speaking. The {beast} enters by both doors at once.", "{front} turns left and {back} turns right. The {beast} is briefly eleven feet long, and then it is two animals."],
    ["{back} gets there slightly before {front} does. The {beast} is seen to concertina.", "The {beast} sits down in two stages, and gets up in three."],
    ["{front} and {back} move as one. The {beast} does a waltz, and has to do it again.", "The {beast} crosses its legs. All four of them. {front} and {back} have clearly been at this for weeks."],
]
BOWS = ["The cast bows. The curtain comes down on most of them. People clap to keep warm.",
        "The cast bows, not quite together. Parents clap. Others look for their gloves.",
        "The cast bows, and the audience claps as it would for a good attempt at parking.",
        "The cast bows four times. The piano is still going. People stamp their feet, and some plaster comes down.",
        "Everybody is standing. The cast bows until the caretaker turns the lights off, and then bows in the dark."]
REVIEWS = [
    ["Our critic writes: \u2018I have seen {play} before, so I knew that this was not it.\u2019 {star} is asked to accept our sympathy.",
     "Our critic writes: \u2018The interval was excellent. I should have liked more of it.\u2019 {star} did what could be done."],
    ["Our critic writes: \u2018It started, it went on, and it stopped.\u2019 {star} was the pick of them, and the picking did not take long.",
     "Our critic writes: \u2018The bucket gave a restrained performance.\u2019 So, in the circumstances, did {star}."],
    ["Our critic writes: \u2018I laughed twice, and both times I was meant to.\u2019 {star} is to be encouraged.",
     "Our critic writes: \u2018A perfectly good evening, and warm by the end.\u2019 {star} remembered nearly all of it."],
    ["Our critic writes: \u2018I forgot to take notes.\u2019 {star} is being stopped in the shop.",
     "Our critic writes: \u2018My sides hurt, and so does my hat, which I threw.\u2019 {star} was a revelation, chiefly to {first}."],
    ["Our critic writes: \u2018I have nothing to say against it, and I have been up all night trying.\u2019 {star} may never be allowed to stop.",
     "Our critic writes only: \u2018Oh, it was GOOD.\u2019 {star} has been carried round the green, and put down gently."],
]
REHEARSAL_NOTES = [
    "{a} knew every word, though not in order.", "{a} wanted to know what the motivation of {a_part} was. {b} suggested the bus home.",
    "{b} laughed at the serious bit, and then {a} did, and that was the end of rehearsing for the evening.",
    "the costume for {a_part} arrived. It would fit {b}. It would fit {a} and {b}.", "{a} asked if there could be a song. {b} asked if there could not.",
    "nobody had brought the script, so they did it from memory, and it was over in four minutes.", "{a} fell off the stage, which is nine inches high, and was very brave about it.",
    "{a} and {b} disagreed about which side was stage left. It turns out there are two.", "it was so cold that {b} asked to be in the animal as well.",
]
