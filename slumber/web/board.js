/* The noticeboard outside the shop: everything that there is to do, what it is, and whether you have tried it. */

/* The word in front is what each page calls itself, which is how the board knows where you have been. */
const NOTICES = [
  ["At home", [
    ["goodbye", "Saying goodbye", "You’ve been round to see somebody, and now you’d like to go home. It’s five steps to the gate.", () => drawGoodbye()],
    ["you", "Move in yourself", "Take a cottage, get a dog, and be talked about.", () => drawYou()],
    ["neighbour", "Somebody you know", "Put your friends and family in the village, and see how they get on.", () => drawNeighbour()],
    ["alike", "Which of us are you?", "Ten questions, and then you’ll know who you’re most like. It isn’t always good news.", () => drawAlike()],
    ["snakes", "Snakes and ladders", "The ladders are good things that have really happened here. The snakes aren’t. Up to four can play.", () => drawSnakes()],
    ["charades", "Charades", "Somebody’s on the rug, being one of the neighbours. Work out who it is, and then it’s your turn.", () => drawCharades()],
    ["napkins", "The napkins", "There are twenty-four ways to fold one, and somebody won’t tell you any of them.", () => drawNapkins()],
    ["cottage", "Your cottage", "Wallpaper, curtains, and something for that corner.", () => drawCottage()],
    ["garden", "Your front garden", "Six spaces, and twelve months to fill. It comes up by itself.", () => drawGarden()],
    ["haircut", "Haircuts, in your kitchen", "They’ve brought a towel, and a picture out of a magazine. You can always take a bit more off.", () => drawHaircut()],
    ["nextdoor", "A parcel for next door", "They’re out, so you’ve taken it in. You can’t open it. You could give it a little shake.", () => drawNextdoor()],
    ["company", "Somebody to tea", "They won’t say what they want. Watch the eyes.", () => drawCompany()],
    ["training", "Teach a dog", "It learns from biscuits. Mind what you give them for.", () => drawTraining()],
    ["favours", "Small favours", "Once you live here, people will come to the door and want things.", () => drawFavours()],
    ["letters", "The post", "Write to people, and they’ll write back. Some of them will write to you first.", () => drawLetters()],
    ["nap", "Have a nap", "Be woken in the morning, or in time for the fete.", () => drawNap()],
  ]],
  ["With the children", [
    ["sleepover", "The sleepover", "Every time you open the door, they’re all asleep. Some of them are better at it than others.", () => drawSleepover()],
    ["sweets", "Penny sweets", "They’ve got their pocket money, and they want to spend all of it. Each of them has rules.", () => drawSweets()],
    ["tooth", "The tooth fairy", "It’s under the pillow. It’s dark, and some of the floorboards creak, but you can feel which.", () => drawTooth()],
    ["babysitting", "Minding the baby", "Six noises, and every one of them means something. The parents will be back at ten.", () => drawBabysitting()],
    ["bedtime", "A bedtime story", "Somebody small won’t go to sleep. Make up a story as you go along, about somebody that they really know.", () => drawBedtime()],
    ["lunchbox", "Packed lunches", "It’s all got to go in, and there’s somebody who won’t have the banana touching the egg.", () => drawLunchbox()],
    ["parcel", "Pass the parcel", "You work the music. Everybody gets one go, and the last layer has to come off in the right lap.", () => drawParcel()],
    ["chairs", "Musical chairs", "It’s somebody’s birthday, and they ought to win. Nobody can help them but you, and you’ve only got the gramophone.", () => drawChairs()],
    ["hideseek", "Hide and seek", "Count to ten, and then find them all from up here. They will keep peeping.", () => drawHideseek()],
    ["hopscotch", "Hopscotch", "The children have each made up a rule. One of them won’t tell you what it is.", () => drawHopscotch()],
    ["conkers", "Conkers", "Find a good one, put it on a string, and hit somebody else’s.", () => drawConkers()],
    ["imaginary", "Somebody’s sitting there", "It’s a tea party, and most of the guests are imaginary. One of the chairs is really empty. Work out which.", () => drawImaginary()],
    ["dollshouse", "The doll’s house", "It’s a model of one of the cottages, right down to what’s on the shelves. Work out whose.", () => drawDollshouse()],
    ["flickbook", "The flick book", "Draw in the corner of an exercise book, and flick it. Somebody will do the pages in between.", () => drawFlickbook()],
    ["marking", "The news books", "What three children did at the weekend. Bring a red pen, and tell nobody.", () => drawMarking()],
    ["schoolphoto", "The old school photograph", "Nobody wrote the names on the back. Most of them still live here, and they all remember something.", () => drawSchoolphoto()],
    ["doorframe", "The pencil marks", "How tall all the children were, up the side of the kitchen door. Somebody needs measuring, and they’ll cheat.", () => drawDoorframe()],
  ]],
  ["Out and about", [
    ["onfoot", "Go down there", "Put your boots on, and walk round the village yourself. Nine gnomes are missing.", () => drawOnFoot()],
    ["camera", "The camera club", "Two dozen things to photograph when you’re down there, and an album to stick them in.", () => drawCamera()],
    ["aeroplane", "Paper aeroplanes", "Off the top of the church tower, seen from above. Write a note on one, and see who finds it.", () => drawAeroplane()],
    ["balloon", "The Flying Marrow", "A balloon that you can’t steer, seen from above. Find a wind that’s going your way.", () => drawBalloon()],
    ["kite", "The kite", "Pull, or don’t pull. Seven clouds, and one piece of string.", () => drawKitePage()],
    ["sticks", "Pooh sticks", "Watch the leaves first. The river is up to something.", () => drawSticks()],
    ["fishing", "Fish from the bridge", "Wait for the float to go under. Not everything is a fish.", () => drawFishing()],
    ["allotments", "The allotments", "Grow something enormous, and have it weighed.", () => drawAllotments()],
    ["maze", "The hedge maze", "You walk about in it. Two people will tell you the way, and one of them is right.", () => drawMaze()],
    ["onetorch", "One torch", "Six people, a plank over a stream, and a battery that won’t last. Get them all home from looking at the bats.", () => drawOnetorch()],
    ["marsh", "Across the marsh", "Find the way over without losing a boot.", () => drawMarsh()],
    ["passage", "Behind the barrels", "There’s a draught in the pub cellar. Take a light, and go and see.", () => drawPassage()],
    ["tin", "The tin on the green", "Four things, a spade, and nobody may look for years. A nap might help.", () => drawTin()],
    ["stars", "The night sky", "Join up the stars, and earn the telescope.", () => drawStars()],
    ["forecast", "Will it rain tomorrow?", "Ask a knee, a cow and some seaweed. One of them is always wrong.", () => drawForecast()],
    ["bees", "Telling the bees", "Three pieces of news, and one of them is true. The bees will know.", () => drawBees()],
    ["mole", "The mole", "Eight sticks, one ear, and somebody underneath who can hear you, too.", () => drawMole()],
    ["chorus", "The dawn chorus", "Five birds on a tape. Say who they are, by ear or by eye.", () => drawChorus()],
  ]],
  ["Looking for something", [
    ["busqueue", "Who was in front?", "It rained on the bus queue, and now nobody’s where they were. One of them is pushing in.", () => drawBusQueue()],
    ["tealeaves", "The tea leaves", "Turn the cup until it looks like something. They’ll go home, and see to it that it comes true.", () => drawTeaLeaves()],
    ["rainbow", "The end of the rainbow", "When the rain stops, and the sun is low. It moves.", () => drawRainbow()],
    ["wrongcoats", "The wrong coats", "Everybody has gone home from the hall in somebody else’s coat. Two people can swap, if they’re on speaking terms.", () => drawWrongcoats()],
    ["passiton", "Pass it on", "It went along the row, and something else came out. Work out who was sitting where.", () => drawPassiton()],
    ["winking", "Somebody’s winking", "Eight people are round a table, and they keep falling off their chairs. Catch whoever’s doing it.", () => drawWinking()],
    ["footprints", "Footprints in the mud", "Three of them have been through it. Say who they were, and who trod on whom.", () => drawFootprints()],
    ["waitingroom", "The doctor’s waiting room", "The list has gone into the fish tank. Work out who’s next, and who’s pushing in.", () => drawWaitingroom()],
    ["modelvillage", "The model village", "It’s got a model village in it, and so has that one. Each of them has one more mistake than the last.", () => drawModelVillage()],
    ["lostproperty", "Lost property", "Three things in a box, and the places that they’ve been. Wind yesterday back, and see whose they are.", () => drawLostproperty()],
    ["crossed", "A crossed line", "There’s somebody on your telephone already. You can only hear one end, so work out who’s on the other.", () => drawCrossed()],
    ["treasure", "The treasure map", "It was behind a picture in the museum. You will need a spade.", () => drawTreasure()],
    ["birdtable", "The bird table", "Put something out, sit still, and see who comes. The ones you don’t know, you look up.", () => drawBirdtable()],
    ["detector", "The metal detector", "It beeps, and then you dig. Most of what’s down there is ring-pulls, but not all of it.", () => drawDetector()],
    ["spy", "The I-Spy book", "Six things to find on the map this week. Click when you see one.", () => drawSpy()],
    ["fog", "Lost in the fog", "Three strangers, and two feet of village. You will have to go by ear.", () => drawFog()],
    ["adventure", "The old computer", "It was in the jumble, with a cassette in it. The game is called The Last Bus.", () => drawAdventure()],
  ]],
  ["Sports and races", [
    ["welly", "Welly wanging", "Throw a wellington boot as far as you can. You get three to practise with, and three that count.", () => drawWelly()],
    ["threelegged", "The three-legged relay", "Eight people, four scarves, and Upper Muttering. You do the tying.", () => drawThreelegged()],
    ["marbles", "The marble run", "Drainpipe, flaps and a colander, on the back of the hall door. Get every marble into the right jar.", () => drawMarbles()],
    ["tug", "The tug of war", "The pub against the church, with a puddle in the middle. You do the shouting.", () => drawTug()],
    ["teamsheet", "The team sheet", "There’s a match on Saturday. You decide who plays, and who ought to be kept away from the ball.", () => drawTeamsheet()],
    ["pinball", "Pinball", "Five people are trying to get some sleep, and there’s a ball bearing. It’s in the hall.", () => drawPinball()],
    ["bowls", "Bowls", "Three woods, one small white ball, and none of it goes in a straight line.", () => drawBowls()],
    ["golf", "Crazy golf", "Nine holes, a windmill, and a sheep that won’t keep still.", () => drawGolf()],
    ["batting", "Cricket", "Three overs, and so many to win. In the winter it’s in the hall, with a bucket.", () => drawBatting()],
    ["bicycle", "The bicycle race", "Twice round the village, against a small child, the vicar, and somebody who’s older than the bicycle.", () => drawBikeRace()],
    ["sheep", "The sheepdog", "Seven sheep, one pen and two minutes. One of the sheep has ideas.", () => drawSheepdog()],
    ["snails", "The snail race", "Six snails, a damp cloth, and one leaf. Once a day, when they are awake.", () => drawSnails()],
    ["snowballs", "The snowball fight", "You’ll need some snow. Everybody’s fair game, and the vicar is a very good shot.", () => drawSnowFight()],
    ["sweeping", "The leaves", "A broom, a minute, and the wind. Look for hedgehogs before you jump.", () => drawSweeping()],
  ]],
  ["In the pub, or against somebody", [
    ["jokes", "Have you heard this one?", "Tell somebody a joke. If they laugh, they’ll tell it to everybody they meet, and you can watch it go.", () => drawJokes()],
    ["darts", "Darts", "Down from 301. Mind the clock.", () => drawDarts()],
    ["skittles", "Skittles", "Nine pins, three balls, and a floor that leans.", () => drawSkittles()],
    ["hapenny", "Shove ha’penny", "Five coins, seven beds, and the flat of your hand.", () => drawHapenny()],
    ["dominoes", "Dominoes", "Fives and threes, against whoever is in. Watch the pegs.", () => drawDominoes()],
    ["crib", "Cribbage", "Once round the board, and somebody will always tell you what to throw.", () => drawCrib()],
    ["auction", "The auction", "Eight lots, and twenty pounds. The auctioneer never tells a lie, but it does want listening to.", () => drawAuction()],
    ["beetle", "The beetle drive", "Shake the dice, and draw a beetle a leg at a time. Up to four of you can play.", () => drawBeetle()],
    ["bingo", "Bingo", "In the village hall. Cross them off, and shout before somebody else does.", () => drawBingo()],
    ["foldedpaper", "Consequences", "Write a line, fold it over, and pass it on. Up to four of you can play, and people here will do the rest.", () => drawFoldedpaper()],
    ["fences", "Fences", "Put up the last side of a plot, and it’s yours. Two of you can play, or somebody here will.", () => drawFences()],
    ["draughts", "Draughts", "Twelve each, and if you can take one, you must. One of them’s a button.", () => drawDraughts()],
    ["foxgeese", "Fox and geese", "One fox, and thirteen geese. Two of you can play, or somebody here will.", () => drawFoxGeese()],
    ["morris", "Nine Men’s Morris", "Three pebbles in a row, on a bench in the church porch. After ten at night, bring a candle.", () => drawMorris()],
    ["quiz", "The quiz", "Every question is about the people who live here, and there are three other tables to beat.", () => drawQuiz()],
    ["conjuror", "The conjuror", "Five tricks that really work. Learn how, and then do them to somebody at home.", () => drawConjuror()],
    ["owls", "Notes in code", "Somebody’s leaving them about the village. There are twelve, and you can write your own.", () => drawOwls()],
    ["guessing", "The guessing game", "Twenty people on twenty cards. Has yours got a hat?", () => drawGuessing()],
  ]],
  ["Puzzles, for a wet afternoon", [
    ["oddone", "Odd one out", "Four people who live here. Three of them have something in common, and it might not be their coats.", () => drawOddOne()],
    ["crossword", "The crossword", "A new one every week, and some of it is about the village.", () => drawCrossword()],
    ["ferry", "The ferry", "A fox, a goose, a bag of corn, and a boat that isn’t big enough. Later on there’s a piano.", () => drawFerry()],
    ["tangram", "The broken tile", "It’s in seven pieces, and they make a crab. They make twenty-three other things as well.", () => drawTangram()],
    ["wordsearch", "The word search", "It’s in the back of the parish magazine. The letters that are left over say something about somebody.", () => drawWordsearch()],
    ["clocks", "The clockmender’s bench", "Ten stopped clocks, and a box of cogs. Get the hands going round at the right speed.", () => drawClocks()],
    ["ancestors", "The long-lost cousin", "An empty family tree, a box of old papers, and somebody in Winnipeg who’d like to know.", () => drawAncestors()],
    ["sampler", "The sampler", "Sixteen pictures in cross-stitch, and a pattern that’s only numbers. You have to work out what they are.", () => drawSampler()],
    ["quilt", "The patchwork quilt", "Nine sorts of cloth, and never two the same in a row. Somebody will help, and will tell you why.", () => drawQuilt()],
    ["patience", "Patience", "A pack of cards that can always come out, and somebody looking over your shoulder.", () => drawPatience()],
    ["jigsaw", "The jigsaw", "It is the village, in bits. Other people have been at it.", () => drawJigsaw()],
    ["carpark", "The car park", "Everybody has parked in the field, and now somebody has to leave.", () => drawCarPark()],
    ["dresser", "The dresser", "Two photographs, from before a visitor and after. Five things are different.", () => drawDresser()],
    ["pulpit", "The missing word", "The vicar has left a word out of the notice, so that people will stop and look.", () => drawPulpit()],
    ["flags", "Flags on the church tower", "Two people, four flags, and a card with some of the letters gone.", () => drawFlags()],
    ["swaps", "Swaps", "You have a button. By teatime it could be a rowing boat.", () => drawSwaps()],
    ["knitting", "The knitting", "There is tea on the pattern, so you will have to count.", () => drawKnitting()],
    ["railway", "The model railway", "Three sidings, one engine, and it has to leave on time.", () => drawRailway()],
  ]],
  ["Lending a hand", [
    ["sillydays", "The suggestion box", "Somebody wants a Moustache Day. Everybody would join in, if somebody else did first.", () => drawSillyDays()],
    ["givingback", "Borrowed, and never given back", "Six sheds, a wheelbarrow, and whatever’s in them that isn’t theirs. Be back before your tea goes cold.", () => drawGivingBack()],
    ["roast", "Sunday dinner", "One oven, two rings, and nine things that all have to be ready at one o’clock.", () => drawRoast()],
    ["locks", "The locks", "Boats going up, boats going down, and only so much water at the top. Bring a windlass.", () => drawLocks()],
    ["ghostwalk", "The ghost walk", "Six visitors, a lantern, and three things that you could tell them. They won’t all like the same one.", () => drawGhostwalk()],
    ["counter", "Mind the shop", "Work out what people have come in for. They won't remember.", () => drawCounter()],
    ["paperround", "The paper round", "Eight front doors, one bicycle, and three people who have asked for something.", () => drawPaperRound()],
    ["exchange", "The telephone exchange", "Six callers, twelve holes, and nobody can remember a name.", () => drawExchange()],
    ["asking", "Asking the way", "Three lost drivers a day. They will do exactly what you say.", () => drawAsking()],
    ["desk", "The editor’s desk", "From Thursday until Saturday, somebody has to choose the front page.", () => drawDesk()],
    ["window", "The church window", "Four colours of glass, and no two that touch can be the same.", () => drawWindow()],
    ["walling", "The gap in the wall", "A heap of stones, and no cement. They did all fit once.", () => drawWalling()],
    ["washing", "The washing", "It blew down in the night. Five lines of it, and five front doors.", () => drawWashing()],
    ["leaks", "The hall roof", "It leaks in tune, if you put the right thing under each drip.", () => drawLeaks()],
    ["council", "The parish council", "Lean on people before the vote. It gets built if you win.", () => drawCouncil()],
    ["supper", "The seating plan", "Ten people, one long table, and a lot of history.", () => drawSupper()],
    ["breakfast", "The wedding breakfast", "Seats, a cake and a speech. If nobody is getting married, just the cake.", () => drawBreakfast()],
    ["ride", "The number 12", "All the way round on the bus. Remember who got on, and what with.", () => drawRide()],
  ]],
  ["Making things", [
    ["snowglobe", "The snow globe", "It’s got the village in it. Not a model of it. If you shake it, they do notice.", () => drawSnowglobe()],
    ["lardycake", "The secret of the lardy cake", "Nobody will say what’s in it. Bake one, give them a piece, and see what they say.", () => drawLardycake()],
    ["kaleidoscope", "The kaleidoscope", "A cardboard tube, some mirror, and whatever you’ve got in your pocket. It’s very restful.", () => drawKaleidoscope()],
    ["pottery", "The potter’s wheel", "A lump of clay, going round. Keep what you make, or give it to somebody.", () => drawPottery()],
    ["drawing", "The drawing class", "Draw somebody from the village. Then work out who drew the others.", () => drawDrawing()],
    ["band", "The village band", "Write a tune. Five people will play it.", () => drawBand()],
    ["barndance", "The barn dance", "Eight people in a square, and the second page has gone. Get them all home again.", () => drawBarndance()],
    ["handbells", "The handbells", "Eight bells, and four people who’d like to know a tune. You learn it a few notes at a time.", () => drawHandbells()],
    ["bells", "The bell tower", "There is a spare rope, and it has your name on it.", () => drawBells()],
    ["topiary", "The hedge", "Shears, and a big square hedge. See if anybody can tell what it is.", () => drawTopiary()],
    ["benches", "A bench of your own", "Say where it goes, and what’s on the plaque. Then see who sits on it.", () => drawBenches()],
    ["poster", "The travel poster", "Eight views, six sorts of light, and a marrow. Then you can send it to somebody.", () => drawPoster()],
    ["villagesign", "The village sign", "Paint a better one, and everybody will have to look at it.", () => drawSignShed()],
    ["papercraft", "The paper village", "Print a building, cut it out, and fold it up. The people can stand outside.", () => drawPapercraft()],
    ["robot", "The drawing robot", "Tell it what to draw, in real Python. Then take the program home with you.", () => drawRobot()],
    ["milk", "The milk float", "It drives itself, if you write the instructions. They are real Python, but only a little of it.", () => drawMilk()],
    ["basic", "Side two of the tape", "The old computer will do as it’s told, in BASIC. Five programs to mend, and three blank tapes.", () => drawBasic()],
  ]],
  ["Things to read, or overhear", [
    ["thoughts", "A penny for them", "Six people on a wall, and six thoughts. Work out whose is whose.", () => drawThoughts()],
    ["limericks", "Limericks", "Stand up in the pub, and do one about somebody who’s sitting there.", () => drawLimericks()],
    ["surprise", "The surprise party", "Everybody has to hear about it, apart from one. Nobody here can keep a secret.", () => drawSurprise()],
    ["introduce", "Introductions", "Somebody could do with a friend, and you know everybody. Sit between them until they get going.", () => drawIntroduce()],
    ["gobetween", "The go-between", "Two people aren’t speaking, so they’re doing it through you. You’re allowed to leave words out.", () => drawGobetween()],
    ["nicknames", "Nicknames", "Somebody here’s called Wobbles, and nobody will say who. You could work it out.", () => drawNicknames()],
    ["library", "The library van", "Twelve short books, and you can really read them. People have written in the margins.", () => drawLibrary()],
    ["problems", "The problem page", "People write in, and don’t sign it. They’ll do whatever you tell them.", () => drawProblems()],
    ["wireless", "The wireless", "Turn the dial. There are things on it that aren't marked.", () => drawWireless()],
    ["horoscope", "Your stars", "They come true, unless you interfere.", () => drawHoroscope()],
    ["hopes", "The jar in the porch", "Wishes that nobody has signed. You could see to one.", () => drawHopes()],
    ["listening", "Listen in", "Stand near two people, and look at a tree.", () => drawListening()],
    ["stroll", "A walk with somebody", "Everybody’s got somewhere that they’d rather be. Go for a walk, choose the way, and see if you can end up there.", () => drawStroll()],
    ["shoes", "In their shoes", "Wake up as somebody else, and get to bedtime without anybody noticing.", () => drawShoes()],
    ["diaries", "Other people's diaries", "You know that you shouldn't.", () => drawDiaries()],
    ["museum", "The museum", "One cabinet. All of it was found in the village.", () => drawMuseum()],
    ["churchyard", "The churchyard", "Everybody who was here before. You can bring some flowers.", () => drawChurchyard()],
    ["visits", "Other people's villages", "Twin with a friend's village, and swap visitors.", () => drawVisits()],
  ]],
  ["Things to look up", [
    ["captions", "The caption competition", "There’s a cartoon in the Gazette’s window. Send something in, and find out what makes the judge laugh.", () => drawCaptions()],
    ["birthdays", "The birthday book", "Whose is when. Make them a card, and choose the picture carefully.", () => drawBirthdays()],
    ["traffic", "The timetable", "The bus, the milk float, and everything else that goes past.", () => drawTraffic()],
    ["scrapbook", "Your scrapbook", "Everything that you have to show for it, and a few gold stars.", () => drawScrapbook()],
    ["pig", "The prize pig", "She has a sty of her own, and doesn't always stay in it.", () => drawPigPage(), "pig"],
    ["album", "The photograph album", "Weddings, babies, and somebody's thumb.", () => drawAlbum()],
    ["map", "A map to keep", "To print, and put on the wall.", () => openWallMap()],
    ["league", "The league", "How the football or the cricket is going, and who to blame.", () => drawLeague()],
    ["notebook", "Nature notebook", "Everything with fur, feathers or fins that has been seen.", () => drawNotebook()],
    ["above", "Yesterday, from above", "Watch the whole village go about its day. You can run it backwards.", () => drawAbove()],
    ["comic", "Yesterday, the comic", "Anybody’s day, in six pictures. They really did go there, and they really were with them.", () => drawComic()],
    ["lives", "The story of their life", "Everybody has one. Some of it happened to two people, and they don’t agree about it.", () => drawLives()],
    ["register", "Parish register", "Who has arrived, who has married, who has gone, and who lives where.", () => drawRegister()],
    ["cats", "The cats", "Where they really have their dinner. Tie a label to one, and see what comes back.", () => drawCats()],
    ["blanket", "The weather blanket", "A row of knitting for every day, in the colour of the weather.", () => drawBlanket()],
    ["dreams", "The dream book", "What you dreamt about, and what everybody else did, if you can tell whose is whose.", () => drawDreams()],
    ["annual", "The year", "What happened, month by month, with prizes.", () => drawAnnual()],
  ]],
];
/* Easy to pick up, and finished in a few minutes. */
const FIRST = ["counter", "kite", "sheep", "asking", "darts", "jigsaw", "museum", "marsh", "quiz", "bells", "stars"];
/* What only happens once a year. The dates come from yearahead.py, and so does the order. */
const ANNUALS = [
  ["wassail", "The Twelfth Night wassail", "Sing to three apple trees. One of them prefers to be threatened.", () => drawWassail()],
  ["firstfoot", "First footing", "New Year’s Eve. Six people, six doorsteps, and the luck of the whole year.", () => drawFirstFoot()],
  ["resolutions", "New Year’s resolutions", "Six people have promised to be different. Say who will crack first, or promise something yourself.", () => drawResolutions()],
  ["valentines", "Valentine’s Day", "Six cards, six verses, and not one name. You can send one yourself, too.", () => drawValentines()],
  ["pancakes", "The Pancake Race", "There is a spare frying pan.", () => drawPancakes()],
  ["eggs", "The Easter egg hunt", "Twelve eggs, twelve clues, and some very quick children.", () => drawEggs()],
  ["maypole", "The maypole", "Decide who holds which ribbon, and see what comes of it.", () => drawMaypole()],
  ["bestkept", "The Best Kept Village", "Nine days to get ready, and then somebody comes with a clipboard.", () => drawBestKept()],
  ["fete", "The Village Fete", "Coconuts, a cake to guess the weight of, and a dog show.", () => drawFete()],
  ["callers", "Hallowe'en, at your front door", "Eight people, dressed as something else, who can't keep quiet.", () => drawCallers()],
  ["bonfire", "The guy, and the fireworks", "Make him look like somebody. You light the fireworks yourself.", () => drawBonfire()],
  ["powercut", "The night the lights go out", "Candles, a story, and a man on the telephone who needs some help.", () => drawPowercut()],
  ["football", "The Boxing Day football", "Everybody is too full to take the penalties, so you do.", () => drawFootball()],
  ["panto", "The pantomime", "The village has cast it badly. You may put that right.", () => drawPanto()],
  ["lambs", "Whose lamb is that?", "Six lambs, seven sheep, and a hole in the fence. You can name them afterwards.", () => drawLambs()],
  ["scarecrows", "Scarecrow week", "Seven scarecrows. None of them is meant to be anybody, and they all are.", () => drawScarecrows()],
  ["seaside", "The outing to the seaside", "The coach is ready to go home, and six of them are still on the beach.", () => drawSeaside()],
  ["tune", "The tune", "Everybody is humming it. Somebody must have started it.", () => drawTune()],
  ["raft", "The raft race", "A barn door, two people, and whatever floats. It is worked out properly.", () => drawRaftPage(), "raft"],
  ["beast", "The Beast", "Something has been seen in the dark. It gets bigger every time.", () => drawBeastPage(), "beast"],
  ["bounds", "Beating the bounds", "Everybody walks round the edge of the parish and hits it with sticks.", () => drawBounds()],
  ["jumble", "The jumble sale", "Nearly everything on the stall was once a present from somebody in the room.", () => drawJumble()],
  ["sportsday", "School sports day", "Somebody has to hold the tape, and say who won.", () => drawSportsDay()],
  ["flood", "When the river comes up", "Three lanes, and only just enough sandbags.", () => drawFlood()],
  ["bakeoff", "The bake-off", "Four practice cakes, and a recipe that somebody has spilt something on.", () => drawBakeoff()],
];
/* What has gone up most recently, with the newest first. Put anything new at the front. */
const NEWEST = ["welly", "goodbye", "oddone", "busqueue", "sleepover", "sweets", "sillydays", "jokes", "tealeaves", "parcel", "givingback", "lunchbox", "threelegged", "tooth", "chairs", "onetorch", "doorframe", "wrongcoats", "imaginary", "dollshouse", "passiton", "captions", "winking", "charades", "hopscotch", "footprints", "tug", "babysitting", "waitingroom", "haircut", "nextdoor", "bedtime", "stroll", "crossed", "shoes", "napkins", "pinball", "birthdays", "teamsheet", "above", "comic", "snakes", "introduce", "alike", "beetle", "neighbour", "lives", "thoughts", "topiary", "blanket", "limericks", "draughts", "surprise", "snowglobe", "gobetween", "lostproperty", "lardycake", "nicknames", "ferry", "tangram", "auction", "kaleidoscope", "ghostwalk", "bingo", "aeroplane", "foldedpaper", "wordsearch", "flickbook", "modelvillage", "clocks", "hideseek", "schoolphoto", "owls", "birdtable", "benches", "marbles", "library", "ancestors", "roast", "poster", "barndance", "locks", "sampler", "problems", "handbells", "quilt", "balloon", "bowls", "carpark", "detector", "snowballs", "fences", "bicycle", "camera", "onfoot", "papercraft", "basic", "adventure", "foxgeese", "conjuror", "paperround", "robot", "maze", "swaps", "pottery", "golf", "villagesign", "training", "patience", "dresser", "pulpit", "batting", "passage", "skittles", "flags", "window", "morris", "milk", "conkers", "garden", "guessing", "spy", "snails", "forecast", "bees"];
const newThings = () => NEWEST.filter(key => !noticed.tried.has(key)).map(anyNotice);
/* What you might be in the mood for. Everything is under one of these at least, and some things are under two. */
const MOODS = [
  ["Something quick", "None of these will take you five minutes.", ["welly", "goodbye", "oddone", "busqueue", "sleepover", "sweets", "sillydays", "jokes", "tealeaves", "chairs", "doorframe", "winking", "pinball", "alike", "aeroplane", "foldedpaper", "wordsearch", "modelvillage", "marbles", "problems", "handbells", "balloon", "bowls", "carpark", "detector", "snowballs", "fences", "bicycle", "swaps", "golf", "dresser", "pulpit", "batting", "skittles", "conkers", "guessing", "spy", "snails", "forecast", "bees", "company", "exchange", "mole", "sticks", "asking", "washing", "sheep", "horoscope", "darts", "leaks", "sweeping", "rainbow", "fishing", "hopes"]],
  ["A good puzzle", "You may want a pencil.", ["busqueue", "sweets", "parcel", "givingback", "lunchbox", "threelegged", "tooth", "onetorch", "wrongcoats", "imaginary", "dollshouse", "passiton", "charades", "hopscotch", "footprints", "waitingroom", "napkins", "teamsheet", "thoughts", "surprise", "gobetween", "lostproperty", "lardycake", "ferry", "tangram", "auction", "ghostwalk", "wordsearch", "clocks", "schoolphoto", "owls", "marbles", "ancestors", "roast", "barndance", "locks", "sampler", "quilt", "basic", "adventure", "conjuror", "paperround", "robot", "maze", "swaps", "patience", "pulpit", "passage", "flags", "window", "morris", "milk", "forecast", "crossword", "treasure", "walling", "marsh", "railway", "jigsaw", "supper", "knitting", "bees", "marking", "counter", "quiz", "washing", "ride"]],
  ["Somebody to play", "Most of them are in the pub, and one or two of them can’t count.", ["tug", "snakes", "beetle", "draughts", "bingo", "foldedpaper", "hideseek", "bowls", "snowballs", "fences", "bicycle", "onfoot", "foxgeese", "golf", "skittles", "morris", "guessing", "dominoes", "crib", "hapenny", "darts"]],
  ["Making something", "It stays made.", ["captions", "haircut", "bedtime", "birthdays", "topiary", "snowglobe", "kaleidoscope", "flickbook", "benches", "poster", "sampler", "quilt", "camera", "papercraft", "robot", "pottery", "villagesign", "window", "milk", "cottage", "garden", "band", "drawing", "breakfast", "allotments", "desk", "tin", "knitting", "stars"]],
  ["Other people’s business", "It is only taking an interest.", ["goodbye", "oddone", "sleepover", "sillydays", "jokes", "tealeaves", "doorframe", "babysitting", "stroll", "crossed", "shoes", "above", "comic", "introduce", "lives", "thoughts", "limericks", "nicknames", "problems", "dresser", "flags", "diaries", "listening", "company", "neighbour", "you", "favours", "letters", "hopes", "council", "marking", "exchange", "register", "pig", "visits", "cats"]],
  ["Something to listen to", "You will want the sound on.", ["barndance", "handbells", "wireless", "chorus", "bells", "band", "fog", "leaks", "listening"]],
  ["Hardly anything at all", "Sit down. It will all go on without you.", ["nextdoor", "bedtime", "stroll", "blanket", "snowglobe", "kaleidoscope", "birdtable", "library", "detector", "onfoot", "pottery", "training", "patience", "spy", "nap", "dreams", "museum", "churchyard", "album", "annual", "notebook", "traffic", "scrapbook", "stars", "map", "kite", "fishing", "league", "horoscope"]],
];
/* And one more, which is only for whatever there is still a star for. */
const FOR_A_STAR = "A gold star";
/* Other words that somebody might look for, when the card doesn't use them. */
const ALSO_KNOWN_AS = {
  footprints: "footprint footprints tracks prints paw paws animal animals fox badger mud snow trail",
  welly: "wellington boot throwing wellies throw hurling sport distance wind green",
  goodbye: "leaving going home visiting tea politeness manners conversation talking right then",
  oddone: "different same in common people knowledge guess who quiz",
  busqueue: "bus stop queue pushing in logic puzzle fibbing lying order number 12",
  sleepover: "sleeping bags children pretending asleep awake night watch observation hall",
  sweets: "sweet shop jars pocket money sums adding arithmetic maths candy children bag",
  sillydays: "suggestion box slips moustache balloon crown wizard hat nose clown sunflower glasses umbrella dressing up fancy dress silly day",
  jokes: "joke funny laugh comedy knock knock doctor doctor pun humour spread",
  tealeaves: "tea leaves cup fortune telling future read reading predict",
  parcel: "party birthday music children present wrapping paper game layers records",
  givingback: "borrow borrowed return things lent wheelbarrow ladder lawnmower shed neighbours route",
  lunchbox: "packed lunch sandwiches school trip food box banana puzzle fit",
  threelegged: "race tied together scarf legs pairs upper muttering sports run",
  tooth: "teeth pillow bedroom night dark creak floorboards child minesweeper",
  chairs: "party birthday gramophone record music game needle chair",
  onetorch: "bridge river crossing bats dark night battery plank stream lamp light home",
  doorframe: "height tall measure measuring children growing grow pencil ruler door kitchen chart",
  wrongcoats: "coat swap hall muddle sleeves pockets puzzle sort fewest feud",
  imaginary: "imaginary friend tea party chair seat children logic invisible",
  dollshouse: "dolls house dollhouse model cottage rooms furniture inside guess whose",
  passiton: "whispers whisper message chinese telephone game order logic gossip",
  captions: "cartoon joke funny picture gazette newspaper competition write",
  winking: "wink murder winker party game eyes blink spot detective",
  charades: "charades mime miming acting impressions guess who party game",
  hopscotch: "hopscotch hop chalk children playground pavement rules squares school",
  tug: "tug of war rope pull heave team pub church strong",
  babysitting: "babysit babysitter babysitting baby babies cot cry crying bottle nappy teddy lullaby child parents",
  waitingroom: "surgery queue list receptionist nurse patient ill poorly order lie liar logic turn next",
  haircut: "hair cut barber hairdresser scissors trim fringe snip salon style",
  nextdoor: "parcel post package delivery van neighbour shake guess present box wrapped mystery",
  bedtime: "story book read child children sleep night fairy tale once upon a time dragon write make",
  stroll: "walk walking wander talk chat favourite place secret friend quiet gentle restful relax hints",
  crossed: "telephone phone call eavesdrop overhear listen secret guess who deduce logic detective party line",
  shoes: "swap bodies pretend role play somebody else disguise act story adventure choices",
  napkins: "origami folding paper fold napkin serviette cloth shapes puzzle table supper",
  pinball: "pinball arcade machine flippers bumpers ball score table bagatelle",
  birthdays: "birthday card calendar age when mantelpiece present post envelope",
  teamsheet: "football cricket pick team manager captain side squad selection match saturday",
  above: "replay rewind map dots follow where people went walk tracks time machine history",
  comic: "cartoon strip picture day story yesterday beano drawing funny",
  snakes: "board game dice family children two players counters",
  introduce: "matchmaker friends friendship lonely meet people blind date bench couple conversation small talk",
  alike: "personality test quiz questions like me who am i similar character share",
  beetle: "dice family party insect bug drive hall multiplayer luck children",
  neighbour: "change clothes looks wearing dress friend family relative mum dad mother father sister brother niece nephew aunt uncle child son daughter husband wife partner add create make person people character villager custom own name invite neighbour skin hair",
  lives: "life story stories biography past history childhood growing up how they met memories old days",
  thoughts: "thinking thought bubble mind reading guess deduction puzzle dreams",
  topiary: "topiary shears cut clip shape sculpture bush garden peacock",
  blanket: "knitting wool temperature calendar rain snow colours print craft pattern",
  limericks: "poem poetry verse rhyme rhymes recite funny joke write pub",
  draughts: "checkers board game king crown jump two players pub chess",
  surprise: "party birthday secret gossip tell promise cake balloon hats logic puzzle network",
  snowglobe: "snow globe shake glass winter christmas ornament glitter leaves ducks restful calm relax toy",
  gobetween: "feud quarrel argument peace messages words cross out delete falling out friends hedge apologise sorry",
  lostproperty: "lost found box umbrella detective who where yesterday rewind replay time map alibi deduce logic whereabouts day",
  lardycake: "recipe secret cake bake baking mastermind code guess layers logic deduce kitchen cooking",
  nicknames: "nickname name called known as who is guess people deduce",
  ferry: "river crossing boat row fox goose corn grain logic wolf goat cabbage",
  tangram: "tangram tangrams shapes pieces triangles geometry puzzle silhouette picture square",
  auction: "auctioneer bid bidding lot lots sale antiques bargain money buy hammer gavel dealer",
  kaleidoscope: "mirror mirrors pattern patterns symmetry colours glass turn relax restful calm toy picture",
  ghostwalk: "ghosts haunted spooky scary halloween night dark lantern tour guide story stories tourists",
  bingo: "house housey line lotto tombola numbers balls ticket raffle hall caller luck prize",
  aeroplane: "paper plane planes airplane dart glider throw church tower wind fold folding flying note message",
  foldedpaper: "party family friends two three four players multiplayer writing story funny silly parlour game folded paper pass round",
  wordsearch: "wordsearch letters hidden find grid square secret print puzzle magazine",
  flickbook: "animation animate cartoon film moving draw drawing gif flip book flipbook tween frames stickman",
  modelvillage: "miniature tiny recursion inside zoom spot the difference mistake hall copy",
  clocks: "cogs gears clockwork mend repair watch time teeth wheels machine logic puzzle",
  hideseek: "children hiding find peep warmer colder map",
  schoolphoto: "class children faces names who old picture logic puzzle then now",
  owls: "cipher cypher secret codes cryptogram decode encode spy mystery morse pigpen caesar message puzzle",
  birdtable: "birds birdwatching feeder seed nuts robin tit finch sparrow wildlife twitcher rspb garden squirrel nature",
  benches: "seat sit plaque brass memorial dedicate engrave build map",
  marbles: "marble machine contraption ramps flap colander balls gravity build logic puzzle bells",
  library: "books reading read stories story novel bedtime borrow lend",
  ancestors: "family tree genealogy relations relatives history grandmother puzzle logic clues letters",
  roast: "cook cooking kitchen oven beef chicken potatoes yorkshire pudding gravy lunch food puzzle timing",
  poster: "art design picture railway print send share save download drawing paint advert tourist",
  barndance: "ceilidh square dancing caller folk country music fiddle jig puzzle",
  locks: "canal lock narrowboat boat water windlass barge gates puzzle flight",
  sampler: "nonogram picross griddler hanjie cross stitch embroidery sewing picture puzzle logic numbers grid",
  problems: "agony aunt advice letters gazette newspaper dear help feud love",
  handbells: "music tune song nursery rhyme simon memory notes ring carol piano play",
  quilt: "sudoku number puzzle logic sewing patchwork blanket cushion cloth grid",
  balloon: "hot air fly flying wind sky basket cross land",
  bowls: "bowling green lawn crown carpet boules petanque woods jack ball sport game",
  carpark: "cars parking sliding blocks puzzle rush traffic jam van tractor gate field",
  detector: "metal detecting detectorist dig digging buried treasure coins roman viking find beep 3d",
  snowballs: "throw winter 3d",
  fences: "dots and boxes squares pencil paper game two player allotments vegetables",
  camera: "photograph photographs photography photo picture album snap collect 3d", bicycle: "bike cycling cycle ride racing lap bell 3d", onfoot: "kites rafts litter eggs stars night sky moon dog stick fetch bench sit hot air balloon fly flying hide and seek game children walk 3d three dimensions first person boots street ground explore gnomes wander stroll virtual", papercraft: "paper model cut out scissors glue print printable origami craft fold house 3d", basic: "programming program code coding computer language magazine listing python eighties 1980s", adventure: "text adventure cassette tape typing eighties 1980s retro micro game puzzle", foxgeese: "two players multiplayer together family friend board game chess draughts", conjuror: "magic magician card trick mind reading number secret", paperround: "newspaper bicycle bike deliver route map shortest puzzle", robot: "python code program coding turtle learn computer school draw", maze: "hedge labyrinth lost walk explore 3d first person", swaps: "swap trade barter button exchange paperclip puzzle", pottery: "clay pot vase bowl mug make craft kiln glaze ceramics", golf: "crazy golf mini ball putt windmill course sport hole", villagesign: "design paint draw make shield motto coat of arms map crossroads", training: "teach a dog puppy pet tricks animal biscuit learn", patience: "cards solitaire klondike game alone", dresser: "spot the difference photographs pictures puzzle look", pulpit: "wordle word guess letters five church sign spelling game", batting: "bat ball sport game bowling wicket green summer", passage: "tunnel secret smugglers explore adventure crypt cellar underground cave lantern pub", skittles: "bowling ninepins game pub alley ball throw", flags: "semaphore code cipher secret message signal alphabet scouts", window: "stained glass colour color puzzle logic lead four", firstfoot: "new year eve midnight coal luck puzzle logic", morris: "board game draughts chess strategy mill pebbles merels ghost", milk: "python code coding computer program programming robot learn", conkers: "horse chestnut autumn string game fight", garden: "flowers plants gardening roses daffodils home decorate", guessing: "guess who people cards faces names", spy: "eye spy find map look search", snails: "racing bet animals gambling", forecast: "weather forecast umbrella sun", resolutions: "january new year promise bet", bees: "honey hive beehive swarm jar", company: "invite guest visitor cake friend friends", cottage: "house home decorate furniture room paint rug colour", you: "list doormat talk settle live join resident house home character player dog pet", favours: "errands jobs help door", nap: "sleep skip time wait faster", dreams: "sleep", knitting: "wool jumper", crossword: "puzzle words", exchange: "telephone phone switchboard calls", marking: "school spelling teacher children", counter: "shop shopkeeper", desk: "newspaper gazette editor",
  leaks: "rain drips music", council: "vote build politics", supper: "dinner seating table", breakfast: "marriage cake speech", band: "music tune compose", bells: "church ringing", drawing: "art picture portrait paint", quiz: "questions trivia", railway: "trains puzzle", fog: "sound hearing", stars: "telescope constellations astronomy sky moon planets", treasure: "dig spade",
  asking: "directions drivers car lost", kite: "wind fly", sheep: "dog farm", walling: "stones puzzle", marsh: "bog minesweeper", chorus: "birds song", ride: "bus memory", tin: "time capsule bury", mole: "dig green", sweeping: "autumn hedgehog broom", rainbow: "gold weather", washing: "clothes laundry", sticks: "bridge river race", fishing: "river fish", allotments: "garden vegetables grow",
  darts: "game", hapenny: "game coins halfpenny shove", dominoes: "game", crib: "cards game cribbage", jigsaw: "puzzle", wireless: "radio", horoscope: "fortune zodiac", hopes: "wishes church", letters: "mail write", listening: "gossip eavesdrop", diaries: "secrets", museum: "history", churchyard: "graves ghosts headstones", visits: "friend share twin", traffic: "bus times",
  cats: "stroke purr label collar kitten pets animals", scrapbook: "achievements awards progress", pig: "animal", album: "photos pictures", map: "print poster", league: "football cricket sport", notebook: "animals wildlife birds", register: "births marriages deaths family tree", cats: "animals pets", annual: "history review calendar", panto: "christmas theatre play", bonfire: "fireworks november guy fawkes", callers: "halloween trick treat", football: "christmas penalties", wassail: "january cider singing", eggs: "chocolate", lambs: "spring sheep", valentines: "love february cards", bakeoff: "cakes baking recipe", flood: "rain sandbags", seaside: "beach", powercut: "electricity wires dark",
};
/* Every card that has all of these words on it, or something like them, with the ones that say so in the name first. */
function lookFor(text) {
  const words = plain(text).split(" ").filter(Boolean); if (!words.length) return [];
  return [...everyNotice(), ...ANNUALS].map(n => [n, plain(`${n[1]} ${noticeName(n)}`), plain(`${n[1]} ${noticeName(n)} ${n[2]} ${ALSO_KNOWN_AS[n[0]] || ""}`)])
    .filter(([, , all]) => words.every(w => all.includes(` ${w}`))).sort((a, b) => words.every(w => b[1].includes(` ${w}`)) - words.every(w => a[1].includes(` ${w}`))).map(([n]) => n);
}
const plain = (text) => ` ${text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, "").replace(/[^a-z0-9]+/g, " ").trim()} `.replace(/^ +$/, "");
const noticed = (() => { try { const was = JSON.parse(localStorage.getItem("noticeboard")); return { tried: new Set(was.tried), lately: was.lately.slice(0, 4), visits: was.visits || {}, favourites: Array.isArray(was.favourites) ? was.favourites : [] }; } catch { return { tried: new Set(), lately: [], visits: {}, favourites: [] }; } })();
let fromTheBoard = false;          // which way Back goes

const everyNotice = () => NOTICES.flatMap(([, list]) => list), notTried = () => everyNotice().filter(([key]) => !noticed.tried.has(key));
const anyNotice = (key) => [...everyNotice(), ...ANNUALS].find(n => n[0] === key);
/* The name on the card, for the few that change. */
const noticeName = ([key, name]) => key === "you" && state.you ? "Your life here" : key === "letters" && state.post ? `The post (${state.post} new)` : key === "churchyard" && state.haunted ? "The churchyard is restless" : name;

/* The top of a card: the small picture, and the name next to it. */
const emblemAnd = (key, name) => el("b", { className: "headed" }, EMBLEMS.has(key) ? EMBLEMS.draw(key) : null, el("span", {}, name));

/* Called whenever a page is open. Nothing leaves your own browser. */
function beenTo(key) {
  if (!anyNotice(key) || noticed.lately[0] === key && noticed.tried.has(key)) return;
  if (noticed.lately[0] !== key) noticed.visits[key] = (noticed.visits[key] || 0) + 1;
  noticed.tried.add(key); noticed.lately = [key, ...noticed.lately.filter(k => k !== key)].slice(0, 4);
  rememberBoard();
}
function rememberBoard() {
  try { localStorage.setItem("noticeboard", JSON.stringify({ tried: [...noticed.tried], lately: noticed.lately, visits: noticed.visits, favourites: noticed.favourites })); } catch { /* it will have to rely on its memory */ }
}
const isFavourite = (key) => noticed.favourites.includes(key), favourites = () => noticed.favourites.map(anyNotice).filter(Boolean);
addEventListener("load", () => setInterval(() => { if (!chosen) { beenTo(tab); temptation(tab); } }, 1000));      // not before app.js has arrived

/* Where the Back at the top of a page goes. */
function goBack() { if (backWay) { const way = backWay; backWay = null; way(); } else if (fromTheBoard) drawBoard(true); else openTab("news"); }

/* Things that will not last, while there are any of them. */
const passing = () => [(state.footing.open || state.footing.waiting) && ["Who goes over which doorstep", () => drawFirstFoot(), "firstfoot"], state.vowing && ["Six New Year’s resolutions", () => drawResolutions(), "resolutions"], state.valentines && ["There are six valentines to deliver", () => drawValentines(), "valentines"], state.loose && ["The lambs have got out", () => drawLambs(), "lambs"], state.rainbow && ["There is a rainbow", () => drawRainbow(), "rainbow"], state.lost && ["There is somebody lost in the fog", () => drawFog(), "fog"], state.leaking && ["The hall roof is leaking", () => drawLeaks(), "leaks"], state.favour && [`${state.favour} is at your door`, () => drawFavours(), "favours"], state.asking && ["Somebody is lost", () => drawAsking(), "asking"], state.seaside && state.seaside.away.length && ["The outing to the seaside", () => drawSeaside(), "seaside"], state.humming.length && ["The tune", () => drawTune(), "tune"], state.rafts && ["The raft race", () => drawRaftPage(), "raft"], state.beast && ["The Beast", () => drawBeastPage(), "beast"], state.straw.length && ["Scarecrow week", () => drawScarecrows(), "scarecrows"], state.bounds && ["Beating the bounds", () => drawBounds(), "bounds"], state.jumble && ["The jumble sale", () => drawJumble(), "jumble"], state.sportsday && ["School sports day", () => drawSportsDay(), "sportsday"], state.flood.on && ["The river is coming up", () => drawFlood(), "flood"], state.treasure.on && ["A treasure map", () => drawTreasure(), "treasure"], state.baking && ["The bake-off", () => drawBakeoff(), "bakeoff"], state.pig.out && [`${state.pig.name} the pig has got out`, () => drawPigPage(), "pig"], (state.dark.out || state.dark.story) && ["The night the lights went out", () => drawPowercut(), "powercut"], (state.tidy.on || state.tidy.plaque) && ["The Best Kept Village", () => drawBestKept(), "bestkept"], state.wedding.name && [`The wedding of ${state.wedding.name}`, () => drawBreakfast(), "breakfast"], state.callers && ["Hallowe'en, at your front door", () => drawCallers(), "callers"], state.concert && [state.concert.on ? "The band is on the green" : "The band on the green", () => drawConcert(), "concert"], state.mayday && ["The maypole", () => drawMaypole(), "maypole"], state.guy && ["The guy, and the fireworks", () => drawBonfire(), "bonfire"], state.panto && (state.panto !== "over" || state.month > 11 || state.month < 2) && [state.panto === "on" ? "The pantomime has started" : "The pantomime", () => drawPanto(), "panto"], state.presents && ["Under the tree", () => drawPresents(), "presents"], state.wassail && ["The Twelfth Night wassail", () => drawWassail(), "wassail"],
  state.football && ["The Boxing Day football", () => drawFootball(), "football"], state.pancakes && ["The Pancake Race", () => drawPancakes(), "pancakes"], state.eggs.length && ["The Easter egg hunt", () => drawEggs(), "eggs"], state.fete && ["The Village Fete", () => drawFete(), "fete"], state.frozen && ["Skating", () => drawSkating(), "skating"], state.snowman && ["The snowman", () => drawSnowman(), "snowman"]].filter(Boolean);

let lookingFor = "";                // what is in the box at the top of it
let moodFor = "";                  // which of the moods you are in, if you have said
let atAGlance = (() => { try { return localStorage.getItem("atAGlance") === "yes"; } catch { return false; } })();
let boardWas = 0;                  // how far down it you were
async function drawBoard(back = false) {
  const { coming, shut, begun, stars, wants } = await get("yearahead").catch(() => ({ coming: [], shut: {}, begun: {}, stars: [], wants: {} }));
  if (back !== true && tab !== "board") lookingFor = moodFor = "";
  if (tab !== "board") { tab = "board"; chosen = null; } fromTheBoard = false; backWay = null;
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-selected", b.dataset.tab === "news");
  const go = (key, open) => () => { boardWas = content.scrollTop; fromTheBoard = true; if (key) beenTo(key); Promise.resolve(open()).catch(() => {}); if (key === "map") drawBoard(true); }, left = notTried().length;
  const card = ([key, name, about, open], n) => { const fresh = !noticed.tried.has(key); return hung(key, name, el("button", { className: `notice${fresh ? " fresh" : ""} lean${n % 5}`, onclick: go(key, open) }, stars.includes(key) ? el("em", { title: "You have a gold star for this", role: "img", "aria-label": "Gold star" }, "★") : null, emblemAnd(key, noticeName([key, name])), el("span", {}, about), moodFor === FOR_A_STAR && wants[key] ? el("i", { className: "shut" }, `A star ${wants[key]}.`) : null, shut[key] ? el("i", { className: "shut" }, shut[key]) : fresh && some ? el("i", {}, "Not tried yet") : null)); };
  // A card, and the heart in the corner of it. They are side by side, because a button can't have another one in it.
  const hung = (key, name, notice) => { const heart = el("button", { className: "fav", onclick: () => keepIt(key, heart) }); heart.dataset.key = key; heart.setAttribute("aria-label", `Keep “${name}” at the top`); lit(heart); return el("div", { className: "oncork" }, notice, heart); };
  const lit = (heart) => { const on = isFavourite(heart.dataset.key); heart.setAttribute("aria-pressed", String(on)); heart.title = on ? "One of your favourites. Take it off the top" : "Keep this at the top"; heart.textContent = on ? "♥\uFE0E" : "♡\uFE0E"; };
  const kept = el("div"), showKept = () => { const list = favourites(); kept.replaceChildren(...(list.length ? [el("h3", { tabIndex: -1 }, "Your favourites"), el("div", { className: "cork" }, list.map((it, n) => when[it[0]] ? yearly(it, when[it[0]], n) : card(it, n)))] : [el("p", { className: "quiet" }, "If there is something that you like, press the heart in the corner of it, and it will be kept up here at the top.")])); };
  /* Everything underneath moves when one goes up or comes down, so the board is moved as well, and the heart stays under your finger. */
  const keepIt = (key, heart) => {
    const list = noticed.favourites, at = list.indexOf(key), up = kept.contains(heart), place = [...kept.querySelectorAll(".fav")].indexOf(heart), was = heart.getBoundingClientRect().top; if (at < 0) list.push(key); else list.splice(at, 1); rememberBoard();
    content.style.overflowAnchor = "none"; showKept(); for (const one of content.querySelectorAll(".fav")) if (one.dataset.key === key) lit(one);
    if (up) { const left = kept.querySelectorAll(".fav"); (left[Math.min(place, left.length - 1)] || box).focus({ preventScroll: true }); } else content.scrollTop += heart.getBoundingClientRect().top - was;
    requestAnimationFrame(() => requestAnimationFrame(() => { content.style.overflowAnchor = ""; }));
  };
  const now = passing(), some = left < everyNotice().length, open = everyNotice().filter(([key]) => !shut[key]), sections = [];
  // Something that can be done this minute, and that you haven't done before if there is any of that left.
  const surprise = (among) => { const open = among, fresh = open.filter(([key]) => !noticed.tried.has(key) && key !== "map"), from = fresh.length ? fresh : open.filter(([key]) => key !== "map"), [key, , , show] = from[Math.floor(Math.random() * from.length)]; go(key, show)(); };
  const starters = everyNotice().length - left < 4 ? FIRST.filter(key => !shut[key] && !noticed.tried.has(key)).slice(0, 4).map(anyNotice) : [];
  // Three times is a habit.
  const habits = everyNotice().filter(([key]) => (noticed.visits[key] || 0) > 2 && !isFavourite(key)).sort((a, b) => noticed.visits[b[0]] - noticed.visits[a[0]]).slice(0, 4);
  const section = (title, ...rest) => { const head = el("h3", { tabIndex: -1 }, title); sections.push([title, head]); return [head, ...rest]; };
  const jump = el("div", { className: "jump", role: "group", "aria-label": "Parts of the noticeboard" });
  const when = Object.fromEntries(coming.map(({ key, date }) => [key, date])), results = el("div", { "aria-live": "polite" }), rest = el("div");
  const box = el("input", { type: "search", maxLength: 40, placeholder: "Look for something: dog, puzzle, music…", value: lookingFor, oninput: () => { lookingFor = box.value; if (lookingFor.trim()) moodFor = ""; find(); } }); box.setAttribute("aria-label", "Look for something on the noticeboard");
  const moods = el("div", { className: "moods" }, el("p", { id: "moodask" }, "Or say what you are in the mood for:"), el("div", { role: "group" }, [...MOODS, [FOR_A_STAR]].map(([name]) => el("button", { className: "action plain small", onclick: () => { moodFor = moodFor === name ? "" : name; lookingFor = box.value = ""; find(); } }, name)))); moods.lastChild.setAttribute("aria-labelledby", "moodask");
  const toWin = everyNotice().map(([key]) => key).filter(key => wants[key]), left_off = Object.keys(begun).map(anyNotice).filter(Boolean);
  const find = () => {
    const wanted = lookingFor.trim(), found = lookFor(lookingFor), mood = !wanted && [...MOODS, [FOR_A_STAR, toWin.length ? `You have ${stars.length === 1 ? "one gold star" : `${stars.length || "no"} gold stars`}. These are still to be won, and some of them will take a while.` : "You have every one that there is to get.", toWin]].find(([name]) => name === moodFor); rest.hidden = Boolean(wanted || mood);
    for (const b of moods.querySelectorAll("button")) b.setAttribute("aria-pressed", String(!wanted && b.textContent === moodFor));
    if (mood) {
      // Whatever you haven't tried comes first, and whatever is shut comes last.
      const rank = ([key]) => (shut[key] ? 2 : 0) + (noticed.tried.has(key) ? 1 : 0), list = mood[2].map(anyNotice).sort((a, b) => rank(a) - rank(b)), able = list.filter(([key]) => !shut[key]);
      return results.replaceChildren(el("p", { className: "quiet" }, mood[1]), ...(able.length > 1 ? [el("button", { className: "action", onclick: () => surprise(able) }, "Choose one for me")] : []), el("div", { className: "cork gap" }, list.map(card)), el("button", { className: "link", onclick: () => { moodFor = ""; find(); moods.querySelector("button").focus(); } }, "Show me everything"));
    }
    const program = [...(/copy|copies|back ?up|save|export|import|share|send|give|transfer|another|computer|safe|file/i.test(wanted) ? [el("button", { className: "toboard", onclick: go("", () => drawKeepsafe()) }, el("b", {}, "Copies of the village"), el("span", {}, "Keep one somewhere safe, take it to another computer, or open one that somebody’s given you."))] : []), ...(/start|stop|quit|exit|close|shut|desktop|menu|terminal|icon|launch|shortcut/i.test(wanted) ? [el("button", { className: "toboard", onclick: go("", () => drawProgram()) }, el("b", {}, "Starting and stopping"), el("span", {}, "Put Little Slumber in your applications menu, or on your desktop, and stop it when you’ve finished."))] : []), ...(/help|tutorial|guide|tour|how|begin|new here|lost|show/i.test(wanted) ? [el("button", { className: "toboard", onclick: go("", () => showMeRound()) }, el("b", {}, "Show me round"), el("span", {}, "Somebody who lives here will show you where everything is."))] : []), ...(/time|clock|speed|slow|fast|quick|pause|stop|setting|option/i.test(wanted) ? [el("button", { className: "toboard", onclick: go("", () => drawHours()) }, el("b", {}, "How time passes"), el("span", {}, "How long a day takes, and what happens while you’re busy, or not looking."))] : []), ...(/updat|upgrad|version|newer|latest/i.test(wanted) ? [el("button", { className: "toboard", onclick: go("", () => drawNewer()) }, el("b", {}, "A newer version"), el("span", {}, "See whether there is one, and what is new in it."))] : [])];
    results.replaceChildren(...program, ...(!wanted ? [] : found.length ? [el("div", { className: "cork" }, found.map((it, n) => when[it[0]] ? yearly(it, when[it[0]], n) : card(it, n)))] : program.length ? [] : [el("p", {}, "There is nothing about that on here. Somebody may have taken it down. Try one word, or a shorter one.")]));
  };
  const yearly = (it, date, n) => hung(it[0], it[1], el("button", { className: `notice lean${n % 5}${date === "Today" ? " soon" : ""}`, onclick: go(it[0], it[3]) }, emblemAnd(it[0], it[1]), el("span", {}, it[2]), el("i", {}, date)));
  fill(el("button", { className: "link", onclick: () => openTab("news") }, "Back"), el("h2", { className: "gap" }, "The noticeboard"), el("p", { className: "quiet" }, left === everyNotice().length ? "Everything that there is to do in the village. You can start anywhere, at any time of year, and nothing here can be broken." : left ? `Everything that there is to do in the village. There ${left === 1 ? "is one thing" : `are ${left} things`} that you haven't tried yet.` : "You have tried everything on here at least once. There is talk of a medal."),
    box, moods, results, rest);
  // Just the pictures and the names, five or six to a row. What each of them is about is still there for anybody who points at it, or who is listening.
  const small = el("button", { className: "action plain gap atonce", onclick: () => { atAGlance = !atAGlance; try { localStorage.setItem("atAGlance", atAGlance ? "yes" : "no"); } catch { /* it will have to rely on its memory */ } glance(); } }), glance = () => { small.textContent = atAGlance ? "With all the details" : "Just the pictures"; rest.classList.toggle("glance", atAGlance); for (const one of rest.querySelectorAll(".notice")) { const about = one.querySelector(":scope > span"); if (about) one.title = atAGlance ? about.textContent : ""; } };
  rest.append(...[el("button", { className: "action gap", onclick: () => surprise(open) }, "Choose for me"), " ", small, jump, kept, 
    left_off.length ? section("Where you left off", el("div", { className: "cork" }, left_off.map(([key, name, , open], n) => el("button", { className: `notice begun lean${n % 5}`, onclick: go(key, open) }, emblemAnd(key, noticeName([key, name])), el("span", {}, begun[key]))))) : null,
    starters.length ? section("Good ones to start with", el("div", { className: "cork" }, starters.map(card))) : null,
    !starters.length && newThings().length ? section("New on the board", el("div", { className: "cork" }, newThings().slice(0, 4).map(card))) : null,
    habits.length ? section("What you keep coming back to", el("div", { className: "cork" }, habits.map(card))) : null,
    now.length ? section("Only for now", el("div", { className: "cork" }, now.map(([name, open, key], n) => el("button", { className: `notice soon lean${n % 5}`, onclick: go("", open) }, emblemAnd(key, name))))) : null,
    NOTICES.map(([title, list]) => section(title, el("div", { className: "cork" }, list.map(card)))),
    coming.length ? section("Once a year", el("p", { className: "quiet" }, "The next one is first. If you can’t wait, ", el("button", { className: "link", onclick: () => { fromTheBoard = true; boardWas = content.scrollTop; drawNap().catch(() => {}); } }, "have a nap"), " until whichever you like, or ", el("button", { className: "link", onclick: () => newVillage() }, "found a new village"), " on the day. This one will be kept for you."), el("div", { className: "cork" }, coming.map(({ key, date }, n) => { const it = anyNotice(key); return it && yearly(it, date, n); }).filter(Boolean))) : null].flat(3).filter(Boolean)); showKept(); find();
  glance();
  jump.append(...sections.filter(([title]) => !/^Good|^Only|^What|^New|^Where/.test(title)).map(([title, head]) => el("button", { className: "link", onclick: () => { head.scrollIntoView({ block: "start", behavior: calm ? "auto" : "smooth" }); head.focus({ preventScroll: true }); } }, title)));
  content.scrollTop = back === true ? boardWas : 0;
}
