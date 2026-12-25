"""
What is on the wireless (see wireless.py). Nobody has ever paid for any of it.

A line in brackets is a noise. Anything in curly brackets is filled in from the village.
"""

# ---------------------------------------------------------------------------
# The Pond Forecast. The weather in it is the real weather, and so is tomorrow's.
# ---------------------------------------------------------------------------
POND_START = ["And now the Pond Forecast, issued by the Parish Council at {at}.", "This is the Pond Forecast, as agreed by the Parish Council at {at}, by five votes to two."]
POND_WARNINGS = {
    "storm": "There are warnings of gales in all areas, except for the cupboard under the stairs.",
    "wind": "There are warnings of gales in Church, Hall and Upper Lane, and of a trampoline in Lower Lane.",
    "fog": "There are warnings of fog. We would tell you where, but nobody can see it.",
    "snow": "There are warnings of snow, and of people who say that it is not like the snow we used to have.",
    "rain": "There are warnings of rain, and of people saying that the gardens need it.",
    "ice": "There are warnings of ice on Duck Pond, and of somebody who says that it will hold.",
    "heat": "There are warnings of heat. Knees may be seen.",
}
POND_NO_WARNINGS = ["There are no warnings, except about the chair in the hall.", "There are no warnings. It has been very quiet, and the Parish Council would like to know why.", "There are no warnings. There were some, but they were ignored."]
POND_SYNOPSIS = ["The general synopsis. Low, the cellar of {pub}, expected to stay there until closing time.", "The general synopsis. High, the church tower, seventy feet, stationary.",
                 "The general synopsis. Low, the marsh, sinking slowly. Expected somewhere else by Thursday.", "The general synopsis. A ridge of washing, from the farm to the shop, breaking up later."]
POND_WINDS = {
    "clear": ["Variable, two or less.", "Light airs.", "Southerly two, and very pleasant.", "Nothing to speak of."],
    "cloud": ["Westerly three.", "Westerly three or four, stopping occasionally to think.", "Southwesterly three, backing into a hedge."],
    "drizzle": ["Southwesterly three, and damp.", "Westerly two or three, with a cold nose."],
    "rain": ["Southwesterly four or five, veering down your neck.", "Southerly five, and no umbrella.", "Westerly four, sideways."],
    "storm": ["Severe gale nine, increasing dustbins.", "Storm ten, in all directions.", "Southwesterly gale eight, and it is not sorry."],
    "fog": ["Calm, as far as anybody can tell.", "None, or it would have gone by now.", "Variable one, feeling its way."],
    "snow": ["Northerly four, with an edge to it.", "Northeasterly three, and very quiet.", "Northerly five, and down the chimney."],
    "wind": ["Westerly gale eight, backing into the washing.", "Northwesterly seven, leaving with a hat.", "Westerly seven or eight, and somebody else's bins."],
}
POND_WEATHER = dict(clear="Fair.", cloud="Cloudy.", drizzle="Drizzle.", rain="Rain.", storm="Thunder.", fog="Fog.", snow="Snow.", wind="Blustery.")
POND_SAID = {          # the same thing, for a different part of the village
    "clear": ["Fair.", "Fair.", "Sunny, if you stand in the right place."], "cloud": ["Cloudy.", "Cloud, the grey sort.", "Overcast, and thinking about it."],
    "drizzle": ["Drizzle.", "Damp.", "The sort of drizzle that you don't notice until you are wet."], "rain": ["Rain.", "Wet.", "Rain on and off, but mostly on."],
    "storm": ["Thunder.", "Thundery showers.", "Thunder. Count to five."], "fog": ["Fog.", "Fog, in patches. This is one of them.", "Fog, we think."],
    "snow": ["Snow.", "Snow showers.", "Snow, settling on the bins."], "wind": ["Blustery.", "Gusty.", "Squally, and somebody's washing."],
}
POND_SEEN = {
    "clear": ["Good.", "Very good. You can see who is in."], "cloud": ["Good.", "Good, and occasionally other people's business."], "drizzle": ["Moderate.", "Moderate. In glasses, poor."],
    "rain": ["Moderate or poor.", "Poor, and wet."], "storm": ["Poor. Stay there.", "Poor, becoming indoors."], "fog": ["Very poor.", "Very poor. Mind the step.", "Very poor. That is a postbox."],
    "snow": ["Poor, and pretty.", "Moderate, becoming white."], "wind": ["Good, with things going past.", "Moderate, if you can keep your eyes open."],
}
POND_AREAS = {
    "Duck Pond": ["Ducks, rising slowly.", "Ducks, moderate, occasionally loud.", "Moorhen, losing its identity."], "Bridge": ["Something very large, moving slowly north.", "Trolls, none reported."],
    "Marsh": ["One wellington, sinking slowly.", "Bogs, nine or ten, changing places."], "Allotments": ["Slugs, increasing severe later.", "{Vegs}, becoming enormous."], "Green": ["Children, imminent.", "Dogs, four or five, occasionally six."],
    "Church": ["Vicar, variable.", "Roof, leaking steadily."], "Bus Shelter": ["No bus.", "Bus, later. Perhaps."], "Shop": ["Queue, three or four, slow-moving.", "Buns, falling."],
    "Hall": ["Chairs, stacking, severe at times.", "Badminton, backing into choir practice."], "Wood": ["Owls, later.", "Twigs, moderate or fresh."], "Upper Lane": ["Hedge, four feet, growing.", "Caravan, stationary."], "Lower Lane": ["Puddle, deepening.", "Trampoline, westerly."],
}
POND_ICE = "Ducks, standing."
POND_REPORTS = "Reports from stations at {at}. Church clock, {n} minutes slow. Bench, {bench}, {temp}. Gate, {gate}."
POND_GATE = ["open", "shut. No, open", "open again"]
POND_SKIES = dict(clear="fair", cloud="cloudy", drizzle="drizzle", rain="rain", storm="thunder", fog="fog", snow="snow", wind="gales")
POND_OUTLOOK = "The outlook for tomorrow. {weather} {temp}, at the most."
POND_END = ["And that completes the Pond Forecast. It has never been wrong yet, and the Parish Council does not see why it should start.", "And that is the Pond Forecast. Good luck to everybody who is out on it.", "And that is the end of the Pond Forecast. Do take a cardigan."]

# ---------------------------------------------------------------------------
# The news. Every word of this happened.
# ---------------------------------------------------------------------------
NEWS_START = ["Here is the news, and this is Alwyn Thrupp reading it.", "This is the news. Alwyn Thrupp has a cold, and is going to read it anyway.", "Here is the news. It is much the same as yesterday's, with different people in it."]
NEWS_THEN = ["", "", "In other news, there is this. ", "Meanwhile. ", "Elsewhere, but not very far. "]
NEWS_COMMENT = ["The police have been told, and have written it down.", "Experts were asked, and were out.", "There has been no statement from the ducks.", "An eyewitness said that it was all over very quickly.", "Nobody was hurt, except in the usual way.",
                "Questions have been asked in the shop.", "The Prime Minister has not been told.", "There will be more about that if there is any more to it.", "It is thought that this sort of thing goes on all the time."]
NEWS_NONE = ["Good {time}. There is no news.", "There was very nearly some at about four o'clock, but it turned out to be a dog.", "Here is some music instead."]
NEWS_WEATHER = "The weather. {sky} just now, and {temp}. You will find that it is much the same if you look out of the window."
NEWS_END = ["That is the end of the news.", "That is the end of the news. There will be some more when it has happened.", "That is the end of the news. Do not have nightmares, unless you were going to."]

# ---------------------------------------------------------------------------
# A Thought for the Morning, with the real vicar
# ---------------------------------------------------------------------------
THOUGHT_START = "And now A Thought for the Morning, with {vicar}."
THOUGHTS = [
    ["I was walking past the pond this morning, and I saw a duck.", "And I thought, in many ways, aren't we all a duck?", "On top, perfectly calm. And underneath, going like anything.", "The duck then bit me. So there is that side to it as well."],
    ["We have a chair in the vestry that nobody ever sits in.", "It looks perfectly all right. And yet everybody who comes in says, \u2018I won't sit there.\u2019", "I have thought about that chair a great deal.", "This morning I sat in it, to find out. It was the leg."],
    ["The other day I lost my glasses, and I looked everywhere for them.", "And somebody said to me, they are on your head.", "How often, I wonder, is the very thing that we are looking for on our own heads?", "I have since lost my hat, and it was not that."],
    ["I have been asked to keep this to two minutes, because last week it was eleven.", "I think that there is a lesson there, about time.", "(Nothing happens for a while.)", "And I couldn't have put it better myself."],
    ["A small boy asked me whether there are biscuits in heaven.", "I said that I was sure of it.", "He asked what sort.", "I have been doing this for a good many years, and nobody had ever asked me that. I have written to somebody."],
    ["Yesterday I met a man who was painting a gate. When I came back, he was still painting the gate.", "I said, \u2018You're doing a good job there.\u2019 And he said, \u2018It's wet.\u2019", "And I thought, yes. Yes, it is.", "I still have some of it on my sleeve. And in a way, haven't we all?"],
    ["It is easy to be kind to people whom we like. It is much harder to be kind to people who park across the gate.", "I would like to say that this is not about anybody.", "I would like to say that we must look into our own hearts.", "It is a blue car."],
    ["Somebody asked me where I get my ideas from, and I said that I just look out of the window.", "And they said, \u2018What did you see this morning?\u2019", "And I had to say that it was a bin.", "But I have been thinking about it ever since. And so, I hope, will you."],
]
THOUGHT_END = "Good morning."

# ---------------------------------------------------------------------------
# Castaway. A different villager every week, and they are answering for themselves.
# ---------------------------------------------------------------------------
CASTAWAY_START = "Our castaway this week lives at {home}, and is best known for {known}. It is {name}."
CASTAWAY_KNOWN = "\u201cI wouldn't say known,\u201d says {first}."
CASTAWAY_ASK = "\u201cHow would you get on, on a desert island, all by yourself?\u201d"
CASTAWAY_ALONE = {
    "chatty": ["\u201cI should be all right. I'd talk to the crabs.\u201d"], "nosy": ["\u201cI'd want to know who had it before me.\u201d", "\u201cIt's a desert island.\u201d", "\u201cSomebody will have had it.\u201d"], "kind": ["\u201cI'd only worry about who was feeding next door's cat.\u201d"],
    "grumpy": ["\u201cIs there a bus?\u201d", "\u201cNo.\u201d", "\u201cThen I shouldn't notice the difference.\u201d"], "shy": ["\u201cAnd there would really be nobody there?\u201d", "\u201cNobody at all.\u201d", "\u201cWhen can I go?\u201d"], "proud": ["\u201cI should be in charge of it by the Tuesday.\u201d"],
    "dreamy": ["\u201cI think that I've been.\u201d", "\u201cTo a desert island?\u201d", "\u201cIt may have been a garden centre.\u201d"], "tidy": ["\u201cI'd rake it.\u201d"], "daring": ["\u201cI'd swim for it.\u201d", "\u201cIt is four hundred miles.\u201d", "\u201cI'd have a sandwich first.\u201d"],
    "honest": ["\u201cBadly. I'd be dead by the Thursday.\u201d"], "early": ["\u201cIt would be nice to get up without anybody complaining about the noise.\u201d"], "nightowl": ["\u201cWhat time does it get light?\u201d", "\u201cAbout five.\u201d", "\u201cThen I won't, thank you.\u201d"],
}
CASTAWAY_RECORDS = {
    "Greensleeves": "\u201cThey played it at my cousin's wedding. And then the ice cream van played it, and nobody came back in.\u201d", "The Drunken Sailor": "\u201cIt's the only one that I know all the questions to.\u201d", "Daisy Bell": "\u201cMy grandmother used to sing it on a bicycle. She wasn't very good at the bicycle.\u201d",
    "London's Burning": "\u201cWe sang it at school, as a round. I'm still waiting for the others to finish.\u201d", "Ode to Joy": "\u201cIt always makes me want to stand up. I don't know why. I never do.\u201d", "In the Hall of the Mountain King": "\u201cI put it on for the washing-up. By the end I've usually broken something.\u201d",
    "Pop Goes the Weasel": "\u201cI like not knowing when it's coming.\u201d", "Auld Lang Syne": "\u201cI only know the first two lines. But then, so does everybody.\u201d",
}
CASTAWAY_RECORD = "\u201cAnd what would you like to hear first?\u201d"
CASTAWAY_FOE = ["\u201cIs there anybody whom you'd be glad to get away from?\u201d", "\u201c{foe}.\u201d", "\u201cYou didn't have to think about that for very long.\u201d", "\u201cI'd thought about it on the way here.\u201d"]
CASTAWAY_FRIEND = ["\u201cAnd whom would you miss?\u201d", "\u201c{friend}. But don't say that I said so.\u201d", "\u201cThis is going out on the wireless.\u201d", "\u201cIs it?\u201d"]
CASTAWAY_ASK_LUXURY = "\u201cAnd you may take one luxury.\u201d"
CASTAWAY_LUXURY = {
    "chatty": "\u201cA telephone.\u201d \u201cThere would be nobody to ring.\u201d \u201cI'd ring the speaking clock. We get on.\u201d", "nosy": "\u201cA net curtain.\u201d", "kind": "\u201cTwo chairs. In case somebody else gets shipwrecked.\u201d", "grumpy": "\u201cA door. So that I could shut it.\u201d",
    "shy": "\u201cA very big book. To hold up, if a ship comes.\u201d", "proud": "\u201cA cup. I should win it every year.\u201d", "dreamy": "\u201cA spoon.\u201d \u201cWhy a spoon?\u201d \u201cSorry, was I talking?\u201d", "tidy": "\u201cA doormat. Sand gets everywhere.\u201d", "daring": "\u201cA shark.\u201d",
    "honest": "\u201cA boat.\u201d \u201cThat is cheating.\u201d \u201cThen I'd better not have one.\u201d", "early": "\u201cAn alarm clock. I shouldn't need it. I should just like to beat it.\u201d", "nightowl": "\u201cA pair of curtains.\u201d",
}
CASTAWAY_END = ["\u201c{first}, thank you very much for letting us cast you away.\u201d", "\u201cIs that it? I've left something in the oven.\u201d"]

# ---------------------------------------------------------------------------
# Gardeners' Answers, with a real gardener and a real vegetable
# ---------------------------------------------------------------------------
GARDEN_START = "This is Gardeners' Answers, and we are in the hall at {over}. On the panel are Dr Loam, Mr Pike, and Old Amos, who was here when we arrived."
GARDEN = [
    ["\u201cSomething is eating my {vegs} in the night. What is it?\u201d", "Dr Loam says slugs. Mr Pike says pigeons.", "\u201cIt's me,\u201d says Old Amos."],
    ["\u201cHow do I get a really big {veg}?\u201d", "\u201cMuck,\u201d says Dr Loam. \u201cTime,\u201d says Mr Pike.", "\u201cOther people's muck,\u201d says Old Amos."],
    ["\u201cHow do I keep the cat off my seed bed?\u201d", "Dr Loam says holly. Mr Pike says a bigger cat.", "Old Amos says that he put up a sign inviting it, and it has not been back."],
    ["\u201cWhen should I plant out my beans?\u201d", "\u201cAfter the last frost,\u201d says Dr Loam. \u201cAnd when is that?\u201d", "\u201cYou can tell afterwards,\u201d says Old Amos."],
    ["\u201cMy neighbour's hedge is nine feet tall, and I get no light.\u201d", "\u201cHave you spoken to your neighbour?\u201d says Mr Pike.", "\u201cI can't find them.\u201d"],
    ["\u201cCan the panel tell me what this is?\u201d (A leaf is held up.)", "Dr Loam says that it is a dock. Mr Pike says that it is a sorrel.", "\u201cIt's my buttonhole,\u201d says Old Amos. \u201cI've been looking for that.\u201d"],
    ["\u201cIs it too late to prune my roses?\u201d", "Dr Loam says yes. Mr Pike says no.", "\u201cThey've stopped minding,\u201d says Old Amos."],
    ["\u201cI have been talking to my {vegs}, and they have not grown at all.\u201d", "\u201cWhat have you been saying to them?\u201d says Dr Loam.", "\u201cThat they haven't grown at all.\u201d"],
    ["\u201cIs there anything that will grow in shade, on clay, next to a wall, in the wind?\u201d", "There is a long silence.", "\u201cA shed,\u201d says Old Amos."],
    ["\u201cWhat does the panel do in the winter?\u201d", "Dr Loam sharpens things. Mr Pike reads catalogues.", "Old Amos says that he did not know that it stopped."],
]
GARDEN_ASKS = ["The first question is from {name}, of {village}.", "Our next question is also from {village}. It is {name}."]
GARDEN_END = "That is all that we have time for. Old Amos is going to stay here."

# ---------------------------------------------------------------------------
# The Lane: an everyday story of people who can see each other's bins. A new story every week.
# ---------------------------------------------------------------------------
LANE_START = "And now The Lane, an everyday story of people who can see each other's bins."
LANE_STORIES = [
    [["(A gate.)", "\u201cLen? Is that you?\u201d", "\u201cIt's only me, Dilys. Have you seen my trowel?\u201d", "\u201cWhich trowel?\u201d", "\u201cThe trowel, Dilys.\u201d"],
     ["(Tea is poured.)", "\u201cI was saying to Mrs Crabbe, a trowel doesn't get up and walk.\u201d", "\u201cAnd what did Mrs Crabbe say?\u201d", "\u201cShe said that hers did.\u201d", "(A spoon is put down.)"],
     ["(A gate. A different gate.)", "\u201cThat's a nice trowel, Major.\u201d", "\u201cIt has been in the family for years, Len.\u201d", "\u201cWhose family?\u201d", "(A cow, some way off.)"],
     ["\u201cIt's got his initials on it, he says. L. P.\u201d", "\u201cThose are your initials, Len.\u201d", "\u201cThat's what I said. And he said that it stands for Light Pointing.\u201d", "\u201cAnd does it?\u201d", "\u201cHow should I know, Dilys? I've only ever called it the trowel.\u201d"],
     ["(Digging.)", "\u201cWhat have you found?\u201d", "\u201cIt's my trowel. It was in the leeks.\u201d", "\u201cOh, Len. And you called the Major a thief, in front of the whole harvest supper.\u201d", "\u201cI'd better take him a marrow.\u201d", "(A gate, opening very slowly.)"]],
    [["(A shop bell.)", "\u201cHe's paid until Easter, my new lodger, and he hasn't asked for a thing. Only string.\u201d", "\u201cHow much string, Mrs Crabbe?\u201d", "\u201cThat's just it, Dilys. He asked how much I'd got.\u201d"],
     ["(Footsteps, overhead.)", "\u201cThere he goes again. Up and down. Up and down.\u201d", "\u201cPerhaps he's thinking.\u201d", "\u201cNobody thinks that much, Dilys. Not on lino.\u201d"],
     ["(A knock at a door.)", "\u201cI said, \u2018Are you all right in there, Mr Smith?\u2019\u201d", "\u201cAnd what did he say?\u201d", "\u201cHe said, \u2018Nearly.\u2019\u201d"],
     ["(A ladder.)", "\u201cWhat can you see, Len?\u201d", "\u201cHe's drawn the curtains.\u201d", "\u201cOh.\u201d", "\u201cNo, he's drawn them, Dilys. On a piece of paper. They're very good.\u201d"],
     ["(A door, opening slowly.)", "\u201cWell, I never. It's a bridge.\u201d", "\u201cIt's the whole of the Clifton Suspension Bridge, Mrs Crabbe. It has taken me since January.\u201d", "\u201cAnd what will you do now, Mr Smith?\u201d", "\u201cI thought that I might make a start on the river. Have you any more string?\u201d"]],
    [["(A cow.)", "\u201cThat's not one of mine.\u201d", "\u201cIt's in your field, Len.\u201d", "\u201cI know all of mine, Dilys. That one looked at me.\u201d"],
     ["(A pub. Somebody drops a glass.)", "\u201cIt followed Len all the way here.\u201d", "\u201cWhat did it have?\u201d", "\u201cNothing. It just stood there. He had to buy it some crisps in the end.\u201d"],
     ["(A shop bell.)", "\u201cHas anybody rung about the cow, Mrs Crabbe? I put a card in your window.\u201d", "\u201cBetween the pram and the piano lessons. Yes, Len. Somebody rang.\u201d", "\u201cAnd?\u201d", "\u201cThey wanted the pram.\u201d"],
     ["(Tea is poured.)", "\u201cThe Major says that it's his cow.\u201d", "\u201cThe Major hasn't got a cow.\u201d", "\u201cHe says that's how he knows.\u201d"],
     ["(A cow, some way off, and getting further.)", "\u201cShe's gone, then.\u201d", "\u201cWith a man from Devon. She knew him, Dilys. You could tell.\u201d", "\u201cYou're not crying, are you, Len?\u201d", "\u201cIt's the onions.\u201d", "\u201cWe haven't got any onions.\u201d", "(A gate.)"]],
    [["(A piano. It needs tuning.)", "\u201cWe can't do Handel's Messiah with six people, Major.\u201d", "\u201cThen we shall do half of it.\u201d", "\u201cWhich half?\u201d", "\u201cThe half with the chorus.\u201d"],
     ["(Tea is poured.)", "\u201cNan wants to be the trumpet.\u201d", "\u201cThere isn't a part for Nan, Len.\u201d", "\u201cShe isn't asking for a part, Dilys. She's asking for the trumpet.\u201d"],
     ["(A cow. It sounds upset.)", "\u201cLen's been practising in the milking shed.\u201d", "\u201cHow did it go?\u201d", "\u201cThey've stopped giving milk.\u201d"],
     ["(Coughing.)", "\u201cIt's tomorrow, Dilys, and the Major has lost his voice.\u201d", "\u201cOh, thank goodness. I mean, oh no.\u201d", "(A trumpet, upstairs.)"],
     ["(Applause. It is one person.)", "\u201cWell, your mother enjoyed it.\u201d", "\u201cThat wasn't clapping, Dilys. She was trying to kill a moth.\u201d", "\u201cStill. We did it, Len. All six of us.\u201d", "\u201cFive. The Major never came. We've still got his trowel.\u201d"]],
]
LANE_END = "You can hear The Lane again tomorrow, whether you want to or not."
LANE_OMNIBUS = "And now, for anybody who has been out all week, here is all of The Lane at once."

# ---------------------------------------------------------------------------
# A story for the under-fives, and for anybody who is ironing
# ---------------------------------------------------------------------------
STORY_START = "Are you all sitting down? Not on that. Then I shall start."
STORIES = [
    ["Once upon a time, there was a small grey duck who did not like water.", "\u201cBut you're a duck,\u201d said all the other ducks. \u201cI know,\u201d said the duck. \u201cIt's very awkward.\u201d", "So she went to live in a library.", "Everybody was very quiet there, and there was a radiator.", "And on Thursdays it was closed, and she had it all to herself."],
    ["Once upon a time, there was a train that was always on time.", "Everybody set their watches by it, and nobody ever said thank you.", "So one day it was four minutes late.", "And everybody on the platform was so worried that when it came round the corner, they cheered.", "After that it was four minutes late every day, and nobody cheered at all."],
    ["Once upon a time, there was a snail who was going to see the sea.", "He set off on a Monday, and on the Tuesday he met a frog. \u201cWhere are you off to?\u201d said the frog.", "\u201cI'm going to see the sea,\u201d said the snail. \u201cWhat, today?\u201d said the frog.", "That was four years ago. He can see it now, from where he is.", "He says that there is no hurry."],
    ["Once upon a time, there was a king who could not get to sleep.", "They tried warm milk, and they tried counting sheep, and they tried a man with a lute.", "And then a little girl said, \u201cHas anybody told him that he can?\u201d", "And nobody had. So she told him, and he did.", "And that is why there is no king in the rest of this story. Ssh."],
    ["Once upon a time, there was a lamp post that was afraid of the dark.", "Every night it put its light on, so that it could see that there was nothing there.", "And everybody who was coming home said, \u201cWhat a kind lamp post.\u201d", "It never told them. Would you have?"],
]
STORY_END = "The end. It is time for your nap now, and for mine."

# ---------------------------------------------------------------------------
# The council, a book at bedtime, and good night
# ---------------------------------------------------------------------------
COUNCIL_START = "This is The Week at the Parish Council, for anybody who was wise enough not to go."
COUNCIL_NONE = ["The council has not met.", "Members on both sides have said how well it went."]
COUNCIL_MOVED = "It was put to the council {text}."
COUNCIL_SAID = "{name} said: \u201c{said}\u201d"
COUNCIL_VERDICT = "It was {verdict}. {other}"
COUNCIL_NEXT = "The next meeting is on {day}. The question will be whether {question}."
COUNCIL_NOTHING_NEXT = "The next meeting is on {day}. There is nothing to discuss, and it is expected to go on until ten."
BEDTIME_START = "A Book at Bedtime. We are reading from a diary that was found on the bus."
BEDTIME_END = "Nobody has come forward. If it is yours, it is at the bus depot, with the umbrellas."
BEDTIME_BLANK = "Tonight's page is blank, apart from a ring where somebody has put a cup down."
CLOSE = ["And that is the end of our programmes for today.", "If you have a fire, please put the guard round it. If you have a cat, it is behind you.", "It will be tomorrow in a minute, and we shall all have to start again.", "Good night. Please remember to switch off your set."]
CLOSE_OLD_YEAR = ["And that is the end of our programmes for this year.", "We hope that you enjoyed some of it.", {"tune": "Auld Lang Syne"}, "Good night. Mind how you go."]
NOBODY = ["(There is nobody there. A clock is ticking.)", "(Somebody has left a pair of glasses on the microphone. You can tell.)"]
WAKING = ["Good morning. It is {at}. There is nobody here but me, and I have found the biscuits.", {"tune": ""}, "That was {tune}. You may go back to sleep if you like. I would."]

# ---------------------------------------------------------------------------
# Light music, and the messages that go with it
# ---------------------------------------------------------------------------
LIGHT_START = ["This is an hour of light music, with {band}.", "And now some light music. With you until {until} is {band}."]
LIGHT_BANDS = ["Cyril Pym at the organ", "the {over} Silver Band, who have walked here", "the Palm Court Trio, both of them", "Miss Hatherley at the piano, with her sister turning over", "the band of the {over} Fire Brigade, unless there is a fire"]
LIGHT_AFTER = {
    "Daisy Bell": "That was Daisy Bell. In 1961 it became the first song ever to be sung by a computer. The computer has not been asked back.", "Greensleeves": "That was Greensleeves. Henry the Eighth did not write it, and nor did the ice cream van.",
    "The Drunken Sailor": "That was The Drunken Sailor. We still do not know what to do with him.", "London's Burning": "That was London's Burning. We have been asked to say that it is not.",
    "In the Hall of the Mountain King": "That was In the Hall of the Mountain King. It gets faster because he has seen you.", "Ode to Joy": "That was the Ode to Joy. There ought to be a choir of two hundred. One of them came.",
    "Pop Goes the Weasel": "That was Pop Goes the Weasel. Nobody has ever been able to explain it.", "Auld Lang Syne": "That was Auld Lang Syne. You may let go of each other now.", "Fr\u00e8re Jacques": "That was Fr\u00e8re Jacques. He is up.",
}
LIGHT_CAROLS = ["Good King Wenceslas", "Deck the Halls", "We Wish You a Merry Christmas", "Jingle Bells", "Silent Night"]
LIGHT_FOR = ["The next one is for Mrs Ibbotson, who is in bed with her leg.", "This is for the night shift at the biscuit factory. They have asked for something without any crunching in it.", "This is for whoever left a glove on the number nine bus. It is from the glove.",
             "This is for Gordon, who has passed his driving test, from everybody who has moved their cars.", "This is for Auntie Bee, who is ninety, from her mother."]
LIGHT_BIRTHDAY = "Many happy returns to {name}, who is {age} today and did not want any fuss. This is the fuss."
LIGHT_FEUD = "This one is for {a}, from {b}. The message is, \u2018You know what you did.\u2019"
LIGHT_COURTING = "This one is for {a}, from {b}, who has written \u2018You know why.\u2019 I expect that everybody does."
LIGHT_SECRET = "This one is for {name}, from somebody who would rather not say, but who has always liked the {coat} coat."
# The village tune, once there is one.
LANE_TUNE = "(The signature tune, which is “{tune}”.)"
BAND_FIRST = "And we begin with your own village band. They sent it in on a spoon. We think that they meant a spool."
BAND_AFTER = "That was “{tune}”. We have had a letter about it already."

LIGHT_NIGHT = ["(Somebody has left the lid of the piano up. A cat is walking along it.)", {"tune": "A Cat"}, "(It has found the low notes.)", {"tune": "A Cat"}]

# ---------------------------------------------------------------------------
# The Heavy Programme, which is a talk
# ---------------------------------------------------------------------------
HEAVY_THINGS = [("gate", "gates"), ("spoon", "spoons"), ("hedge", "hedges"), ("bucket", "buckets"), ("doorstep", "doorsteps"), ("plank", "planks"), ("hinge", "hinges"), ("pebble", "pebbles")]
HEAVY_START = "This is the Heavy Programme. Professor Aubrey Stodge continues his talk, {Things}: A Reappraisal. This is part {part}."
HEAVY = [
    "I come now to the ordinary {thing}, which I passed over last week, for reasons that I shall give next week.", "There are, broadly, four kinds of {thing}. I shall take them in order. I shall then take them in a different order.", "A man once told me that there was nothing more to be said about {things}. I wrote to him.",
    "(He turns over a page. It is the same page.)", "One is reminded of Huxtable. One is not reminded for long.", "In 1740 there were eleven {things} in the whole of Rutland. By 1760 there were twelve.", "The Germans, of course, have a word for this. It is a long one, and I shall now say it. (Some time passes.)",
    "I shall now describe a {thing}, for those of you who have not got one in front of you.", "I have a slide here. I realise that you can't see it. It is very good.", "If I may digress. (He does.)", "My wife says that I ought to get out more. I have been out. There were {things}.", "This brings us to the eighteenth century, where we shall be until Easter.",
    "(A glass of water is poured, and drunk.)", "What did the Romans do? They managed without, and look what happened.", "I am often asked, \u2018Why {things}?\u2019 It is usually as somebody is leaving.", "Some of you will have written this down. I shall now correct it.",
]
HEAVY_END = "But more of that in part {next}. I see that somebody has turned the lights off."

# ---------------------------------------------------------------------------
# The next village along, which has a wireless station and will not stop mentioning it
# ---------------------------------------------------------------------------
OVER_START = ["You are listening to Radio {word}, the voice of {over}, where it is a good deal nicer than it is where you are.", "This is Radio {word}. We can see your village from here, and we have drawn the curtains."]
OVER_NEWS = ["Here in {over}, a man has found a button. There will be a special programme about it at six.", "{over} has been named Best Kept Village for the ninth year running, by {over}.", "The new one-way system in {over} is a success. Nobody has come back.", "The church clock in {over} is right. We mention it because some people's is not.",
             "Traffic news. There is a tractor.", "In {over}, a hedge has been cut to look like a peacock. The peacock has been told.", "The {over} lost property office has been found.", "A rumour that the {over} duck race was fixed has been denied by the duck."]
OVER_ADVERTS = ["This programme comes to you with the help of Pobjoy's Patent Hinges. Pobjoy's. You'll know when it's shut.", "Why not call in at Ogden's, for all your string? Ogden's. We keep the ends.", "Are you troubled by damp? So are we. Do not bring any more.", "Try Wilkin's Embrocation. For horses, and for people in a hurry."]
OVER_LEAGUE = {True: "In the {sport} league, {over} are {theirs}, and {village} are {ours}. We only mention it because it is true.", False: "Some of you have written in about the {sport} league. We have decided not to talk about the {sport} league."}
OVER_PLACES = ["first", "second", "third", "fourth", "fifth", "last"]
OVER_GOSSIP = "And finally. We hear that over in {village}, {w}. You do not get that in {over}."
OVER_NIGHT = ["Radio {word} has gone to bed. We sleep a good deal better in {over} than you do.", "(Somebody has left the tap running.)"]
OVER_END = "This has been Radio {word}. If you live in {over}, well done."

# ---------------------------------------------------------------------------
# Things that you are not supposed to be able to hear
# ---------------------------------------------------------------------------
ALARM = [
    ["(Somebody very small is breathing.)", "\u201cHas {c} gone off?\u201d \u201cI think so.\u201d", "\u201cDon't move.\u201d \u201cI'm not moving.\u201d \u201cYou're breathing.\u201d", "(A floorboard.)", "\u201cThat was you.\u201d \u201cIt was the house.\u201d", "(Nothing, for a very long time. Somebody begins to tiptoe.)", "\u201cI want a drink of water,\u201d says {c}."],
    ["(Somebody very small is breathing. Somebody larger is snoring.)", "\u201cHave you finished the story?\u201d", "\u201cHe's asleep,\u201d says {c}.", "\u201cWho is?\u201d", "\u201cThe one who was reading it. I've put a blanket on him.\u201d"],
    ["\u201cAre you asleep, {c}?\u201d", "\u201cYes.\u201d", "(A pause.)", "\u201cGood night, then.\u201d", "\u201cGood night. There's a duck in here.\u201d", "\u201cThere isn't a duck in here, {c}.\u201d", "(A quack.)"],
]
TAXI = [
    ["\u201cCar four. Car four, are you there?\u201d", "\u201cI'm outside a church.\u201d", "\u201cWhich church, car four?\u201d", "\u201cIt's got a door.\u201d", "\u201cNobody has asked for a taxi from a church, car four.\u201d", "\u201cI know. I got out to have a look. It's lovely in here.\u201d"],
    ["\u201cCar four, where are you now?\u201d", "\u201cI'm behind a sheep.\u201d", "\u201cCan't you go round it?\u201d", "\u201cIt's going the same way as me.\u201d", "(A bleat.)", "\u201cIt's just indicated.\u201d"],
    ["\u201cCar four, have you picked up Mr Threlfall?\u201d", "\u201cI've picked up somebody.\u201d", "\u201cIs it Mr Threlfall?\u201d", "\u201cHe says that he is now.\u201d"],
]
CROSSED_START = "\u201c{village} two four seven?\u201d \u201cIt's only me, {b}. It's {a}.\u201d"
CROSSED = [
    ["\u201cAre you busy?\u201d", "\u201cI'm always busy.\u201d", "\u201cWhat are you doing?\u201d", "\u201cI'm on the telephone.\u201d"], ["\u201cI won't keep you.\u201d", "\u201cYou said that at two o'clock.\u201d", "\u201cIsn't it two o'clock?\u201d"], ["\u201cWhat's that noise?\u201d", "\u201cIt's me. I'm eating a carrot.\u201d", "\u201cI thought that it was a carrot.\u201d"],
    ["\u201cIs there somebody else on this line?\u201d", "\u201cI don't think so.\u201d", "\u201cI can hear somebody listening.\u201d", "(A pause.)", "\u201cHello?\u201d"], ["\u201cGuess whom I've just seen.\u201d", "\u201cWho?\u201d", "\u201cI can't say, on the telephone.\u201d", "\u201cThen why did you ring?\u201d", "\u201cI couldn't say in the shop, either.\u201d"],
    ["\u201cI've lost my telephone.\u201d", "\u201cYou're on it.\u201d", "\u201cSo that's where it is.\u201d"],
]
CROSSED_END = ["\u201cI'll have to go. There's somebody at the door.\u201d \u201cI know. It's me.\u201d", "\u201cYou hang up.\u201d \u201cNo, you hang up.\u201d \u201cI can't. I'm holding the baby.\u201d \u201cWhose baby?\u201d", "\u201cI'll let you go, then.\u201d \u201cAll right.\u201d \u201cSo the other thing is this.\u201d"]
CLOCK = ["At the third stroke, it will be {at}, precisely.", "(Three pips.)", "At the third stroke, it will be {at}, and ten seconds.", "(Three pips.)", "\u201cHello?\u201d says somebody else. \u201cIs that the doctor?\u201d", "At the third stroke, it will be late.", "\u201cOh,\u201d says somebody else. \u201cThank you.\u201d"]
SEA = ["(The sea.)", "(It is sixty miles away.)", "(A gull.)", "(That is all that there is on this one. It is very good, though.)"]
OLD = ["(The sea. Underneath it, very faintly, somebody is talking.)", "\u201cThis is {village} calling. It is a wet night, and the piano is out of tune, and everybody is here.\u201d"]
OLD_FOR = "\u201cThis one is for {name}, {years}. \u2018{epitaph}.\u2019 We do hope that it came right in the end.\u201d"
OLD_END = ["\u201cWould you all please push your chairs back? There will be one more waltz.\u201d", {"tune": "Greensleeves"}, "\u201cIf anybody can hear us, good night.\u201d", "(The sea.)"]

# ---------------------------------------------------------------------------
# The numbers
# ---------------------------------------------------------------------------
STILL = ["(The quiet hum again. Whoever it was sounded pleased.)"]
HUM = ["(A quiet hum, as if somebody had left something switched on.)", "(There is nobody there. There might be, after dark.)"]
PLACES = ["UNDER THE BENCH", "UNDER THE BRIDGE", "BEHIND THE CHURCH", "BEHIND THE SHOP", "BEHIND THE PUB", "BEHIND THE HALL", "BY THE POND", "IN THE HEDGE", "BEHIND THE BINS", "UNDER THE SIGNPOST", "ON THE WALL", "IN THE WOOD"]
LOOKS = ["LOOK", "TRY", "IT IS", "GO AND LOOK"]
SIGNALS = ["GOOD EVENING", "HAVE YOU HAD YOUR TEA", "THE DUCKS KNOW", "MIND THE STEP", "I CAN SEE YOUR LIGHT ON", "BRING BACK MY LADDER", "NOBODY SUSPECTS A THING", "PUT THE KETTLE ON", "THIS IS NOT A SECRET", "WHO IS FEEDING THAT CAT", "WE ARE OUT OF BISCUITS", "THE OWL IS BACK",
           "IT WAS NOT ME", "SEE YOU IN THE PUB", "YOU ARE GETTING GOOD AT THIS", "SOMEBODY HAS MOVED THE GNOME", "ALL IS WELL", "IS IT THURSDAY"]
NUMBERS_START = ["(Three Blind Mice, on a musical box.)", {"tune": "Three Blind Mice"}]
NUMBERS_THANKS = "\u201cThank you for finding that,\u201d says somebody, very quickly."
NUMBERS_FRIEND = "\u201cGood evening, {you},\u201d says {sender}."
NUMBERS_HEIR = "\u201cIt's {friend} here, {you}. {sender} showed me how it works, and I thought that somebody ought to.\u201d"
NUMBERS_NEW = "\u201cHello? I found this in a cupboard. Is it on?\u201d says somebody new."
NUMBERS_END = "\u201c{ducks} Good night.\u201d"
HINTS = ["Nobody says \u2018duck\u2019 {n} before every message for no reason.", "If there were no ducks at all, 01 would be A, and 02 would be B, and so on. Every duck moves the whole alphabet along by one.", "The first word is {word}."]
TIN_FOUND = "You put your coat on, and go and look {place}. There is a biscuit tin there, with a picture of a coach and horses on the lid."
TINS = [
    ["Inside it are a ginger biscuit and a note.", "\u201cIf you have found this, hello. I didn't think that anybody was listening. I have been doing this every night for {years} years.\u201d"],
    ["Inside it are two ginger biscuits and a note.", "\u201cThat is twice. I went back to look, and it had gone, and I had to sit down. I have put in another biscuit, in case you have a friend.\u201d"],
    ["Inside it are three ginger biscuits and a note.", "\u201cI would like to say thank you, but I don't know who you are. I shall be on the bench by the pond tomorrow. I'll be the one who looks as if they aren't waiting for anybody.\u201d"],
]
TIN_NEXT = "You put the tin back where it was, with something in it, so that they will know. There will be another message tomorrow night, I expect."
BENCH = ["You go and sit on the bench by the pond. {name} is at the other end of it, looking at the ducks.", "\u201cDuck,\u201d says {first}, after a while.", "\u201cDuck, duck,\u201d you say.",
         "{first} does not say anything for some time. \u201cI got the transmitter out of a magazine,\u201d says {first}. \u201cIt was only meant to be for a week.\u201d", "You eat the biscuits. {friend} comes past, and asks what the joke is, and sits down as well. It takes until teatime to explain."]
BENCH_TIN = ("tin", "A biscuit tin", "It was {places}. There was a biscuit in it every time.")
BENCH_NEWS = "It turns out that {name} has been reading out numbers on the wireless every night for {years} years, and that somebody was listening. {friend} is going round on Thursday to be shown how it works."
BENCH_NOBODY = "there is nobody there at this time of day. Try between ten and five"
ENVELOPE_BLANK = "You have not written anything on it yet. If you want some help, there may be a reason for all the ducks."
BENCH_WAIT = "it said tomorrow. It would only look keen"
SOLVED = ["That is what it says.", "Yes. That's it.", "That's right. You could do this for a living, if anybody did."]

# ---------------------------------------------------------------------------
# Asking for a record. Nobody is told who it was from, so they work it out for themselves.
# ---------------------------------------------------------------------------
REQUESTS = {"know": "You know what you did.", "coat": "I have always liked your coat.", "ladder": "Please may I have it back?", "happy": "Many happy returns."}
REQUEST_READ = "This one is for {name}, from somebody who would rather not say. The message is, \u2018{message}\u2019"
REQUEST_KNOW = "{name} heard \u2018You know what you did\u2019 on the wireless, and has been round to {other}'s to say sorry for {what}. {other} had not sent it, but was very nice about it."
REQUEST_INNOCENT = ["{name} heard \u2018{message}\u2019 on the wireless. {first} has not done anything, as far as anybody knows, and has not slept since.",
                    "{name} heard \u2018{message}\u2019 on the wireless, and has owned up to eleven things. Nobody had noticed any of them."]
REQUEST_PARTNER = "{name} heard \u2018I have always liked your coat\u2019 on the wireless, and has given {other} a kiss. {other} would like to know who sent it."
REQUEST_FOND = "{name} heard \u2018I have always liked your coat\u2019 on the wireless, has decided that it was from {other}, and has walked past {other}'s gate eleven times in it."
REQUEST_FRIEND = "{name} heard \u2018I have always liked your coat\u2019 on the wireless, and thanked {other} for it. {other} said that it was nothing, which was true."
REQUEST_NOBODY = "{name} heard \u2018I have always liked your coat\u2019 on the wireless, and has not taken it off."
REQUEST_THINGS = ["a ladder", "a casserole dish", "a trombone", "half a tent", "the good scissors", "one roller skate", "a very long extension lead", "a hat", "a book about bees", "somebody's uncle's drill"]
REQUEST_LADDER = ["{name} heard \u2018Please may I have it back?\u2019 on the wireless, and has taken {x} to {a}, {y} to {b} and {z} to {c}. All three were surprised, and {c} had already bought another one.",
                  "{name} heard \u2018Please may I have it back?\u2019 on the wireless, and has returned {x} to {a}, {y} to {b} and {z} to {c}. {b} says that it isn't {b}'s, but has kept it."]
REQUEST_BIRTHDAY = "{name} had \u2018Many happy returns\u2019 on the wireless today, on the right day, and had to go and look out of the window for a bit."
REQUEST_HAPPY = ["{name} heard \u2018Many happy returns\u2019 on the wireless. It is not {first}'s birthday, but {n} people have been round with a cake, and it seemed a shame to say so.",
                 "{name} heard \u2018Many happy returns\u2019 on the wireless, on quite the wrong day, and has decided to have two birthdays from now on. {N} people have already said that it isn't fair."]
