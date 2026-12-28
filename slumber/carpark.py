"""The car park. It's a field, and everybody has parked in it, and now somebody has to leave.

Each vehicle can only go forwards and backwards, and the gate is at the right-hand end of the third row. There are three
fields, with twenty muddles in each, and every one of them has been done by a computer first, to make sure that it can be. The
number at the start of each line is the fewest moves that it takes, where sliding one vehicle as far as you like is one move.

The dragging is in web/carpark.js.
"""

import random
from collections import deque

from . import resident

ACROSS, GATE, LONGEST = 6, 2, 600      # how big a field is; which row the gate's on; and the most moves that anybody can make
STAR = 12                              # how many to do for the gold star, with at least one in each field
NAMES = (("The top field", "Everybody was in a hurry, but not all at once."), ("The bottom field", "It’s wetter down here, and people parked wherever they stopped."), ("The field behind the pub", "Nobody can remember parking in it."))
FIELDS = (
    """
     6 ...BB.DD.III..AAH...GGH.FFECC...E...
     6 F...K.F.EJKDAAEJCD.BBBC..H.II..H.GGG
     6 ..HCCG..H.EG..AAE...JJJFIIIBDF...BD.
     6 ....D.EEC.DGAAC.FGBBB.F..HH.II.JJJ..
     6 J.H...J.HDDCAAKF.C..KFICBB..I..EEEGG
     7 E..FB.E..FB...AAC.H..IC.H.GIDDH.G...
     7 ..FF...HHHI.AAGDIB.CGD.B.CGE...C.E..
     7 CCCFHH...FIIAA.F.G.....GEDDD.GE...BB
     7 BBB.II.KKG...AAGJEH.FCJEH.FCJEH..CDD
     7 .EEHH...BI.CAABIDC.FBID..F..G..F..G.
     8 ..LK....LKGG.AAJ.EBB.JDEF.HHDEFIICCC
     8 .HHH.D.GEEED.G.AADIBBBJJI..CCC..FFKK
     8 .GGBFFHHHBI...AAI..DDDC..EEEC.....C.
     8 D..GHHD..GE..BAAEFIBJJCFI...CFI...C.
     8 .....I.....I.AAFGB.C.FGB.CEEDD.HHH..
     9 ..IBDDFFIBH..EAAH..ECCC..E..G.....G.
     9 KKK.D.HHEED..AAFJB..CFJBI.C.JGI.CLLG
     9 DDD.BB..IIF.AA.EF...CEF...CEGG....HH
     9 ...FF.DDEEB..AAHB....HB..GIC...GICJJ
     9 .KKLLHFFFCCHAAJ..H..JBBBEG..DDEGMMII
    """,
    """
    10 ....BB.CCHHHAAG.FK..G.FK..JJFD.IIEED
    10 ..CJJJ..C.HIBAAKHIB..K.DE..K.DEGGGFF
    10 ELKG.JELKGMJAAB.M.C.B.IICHDDDFCH...F
    10 .ICCC..IGGBBAA.JDKHH.JDK....FE....FE
    11 .HHEE.IIFDDDAAF.....FGCC.JJGB..KKKB.
    11 K.BBBFK..EEFAA.D.J...D.J.CIIGG.C.HHH
    11 MMCCCELLFF.EAAH..J..HGGJIID.BBKKD...
    11 M.GGJJMLLIIIAA.CDHFFFCDH.KE.DB.KE..B
    12 ..D.IIJJDE.FAACELFHKC.LGHKC..GHKBBBG
    12 .GG..B.DDDEBAAJ.E..FJ....FIIHH.F.CCC
    12 .BBBFC..G.FCAAG..CI.HHDDI.J...EEJ...
    12 ..JLHHDDJLEMAAKCEM..KCBB.FFC..GGGII.
    13 ...DHHKKKD...CJAAI.CJ..I..JFGBEEEFGB
    13 ....H...MMHBAAL.GBJJLFGBDIIFEEDKKCCC
    13 ...KDDGGCK..AACK.JEFFF.JE.IHH.BBI...
    13 I.....IEECCCAAH..J..H.GJ.DFFGJ.D..BB
    14 .K..BB.KJJJFAAGEDFIIGEDH.CCCDH...LLL
    14 ...KDD.GGK..AACK..E.CFFFE.IHHJBBI..J
    14 ..JIBBHHJI..FCAAK.FCE.K..CEDG.LLLDG.
    14 GEEDDDG.JJJ.GAAI..FF.IHHBBKK.L.CC..L
    """,
    """
    15 I....BICCFFBAAD.....D...GGGEH....EH.
    15 BBJJC...FEC.AAFEC...DHGG..DHKK....II
    16 CCC.FG..JJFGAAHKFD..HK.D.EI....EIBBB
    16 HKK.DDH.GCCCAAGL...FFL.MBBJJJMIIEEE.
    17 DDD.K.JMM.K.JEHAAFBEHCIFBG.CIFBG.CLL
    17 GJ.FFLGJIIHLAA.DH.KBBD..K.ECCCK.E...
    18 .J..E..JFFE.AAC.E.GGCBB.IHHK..IDDK..
    18 ..FFFJ.EEEKJAAI.KC..I..C..G.DDHHG.BB
    19 IHLL.BIHGD.BAAGDEBK.GFE.K..FJ.KCCCJ.
    19 .LEEEB.L.FJBAAKFJ.GGKFIIDHHMM.D..CCC
    20 JJJFFD.....D.AA.KHBBBGKH..EGII..EGCC
    20 .LJJJG.LEEDGCAAKDMC..KDMF.HIIIF.HBB.
    21 ..BDFF..BDE..AADE.....IG.CHHIG.C...G
    21 ..I.....ICDHAAICDH.BBEEH.J.GFF.J.G..
    22 .HBBBD.HG.EDAAG.EJCCF.EJK.FILLK..I..
    23 GKKIIIG.HBJJAAHB.E...B.E.DDDCE.FFFC.
    23 KIII.CK...GCKAABG.JJJBG...EDDDHHE.FF
    24 ..LMCCEDLMJFEDAAJFIIGBBF..G.H..KK.H.
    24 ..D....BD.CC.BAAJ..HH.JF.IIIEF..GGE.
    29 ..BBB.G..FH.GAAFH.IIEJH...EJCCDDD...
    """,
)
LEAVING = (                            # who has to get out, and why, and what happens when they do
    ("ices", "the ice-cream van", "It’s due at the school in ten minutes, and the ice cream isn’t getting any younger.", "You can hear the tune going away up the lane. It’s got quicker."),
    ("vicar", "the vicar’s car", "There’s a wedding at two o’clock, and they can’t start without a vicar.", "It went through the gate with one hand waving out of the window, and one sleeve shut in the door."),
    ("doctor", "the doctor’s car", "Somebody has sat on a wasp.", "The wasp is said to be comfortable."),
    ("post", "the post van", "There’s a parcel in it marked “Urgent”. It’s been marked “Urgent” since Tuesday.", "The parcel turned out to be a cushion."),
    ("milk", "the milk float", "It ought to be at the other end of the village by now, and so ought breakfast.", "It went off up the lane at twelve miles an hour, with everything clinking."),
    ("bride", "the wedding car", "The bride’s in the back. She says that she could have walked it by now.", "The bride threw you a sandwich, which was all that she had."),
)
WHERE = ("{first} is in the tea tent, and has left the keys in it.", "{first} has gone for a walk, and took the keys as well. It rolls, though.", "{first} is asleep in the back. Go gently.", "{first} says that it was like that already.",
         "{first} would like it put back afterwards, exactly where it was.", "There’s a dog at the wheel. It isn’t {first}’s dog.", "{first} parked it there in the spring, and it’s been no trouble.", "{first} is watching you from over by the hedge.",
         "The handbrake’s a brick. {first} says to mind the brick.", "{first} only popped in for some milk.")
SORTS = {2: ("car", "estate", "van", "pickup", "car"), 3: ("lorry", "caravan", "horsebox", "tractor")}
CALLED = dict(car="car", estate="car", van="van", pickup="pickup", lorry="lorry", caravan="car and caravan", horsebox="car and horsebox", tractor="tractor and trailer")


def _read(line):
    """One muddle, as the fewest moves, and then [whether it lies across, which row or column it's in, how long it is, and how far along it is], with whoever's leaving first."""
    least, plan = line.split()
    found = []
    for letter in sorted(set(plan) - {"."}):
        at = [i for i, mark in enumerate(plan) if mark == letter]
        across = at[1] == at[0] + 1
        found.append([across, at[0] // ACROSS if across else at[0] % ACROSS, len(at), at[0] % ACROSS if across else at[0] // ACROSS])
    return int(least), found


MUDDLES = [(field, *_read(line)) for field, lines in enumerate(FIELDS) for line in lines.strip().splitlines()]
EACH = len(MUDDLES) // len(FIELDS)


def _squares(vehicle, along):
    across, line, long, _ = vehicle
    return [line * ACROSS + along + i if across else (along + i) * ACROSS + line for i in range(long)]


def _slides(vehicles, where):
    """Everything that could be done next, as (which, how far along it would be)."""
    taken = {square for vehicle, along in zip(vehicles, where) for square in _squares(vehicle, along)}
    for n, (vehicle, along) in enumerate(zip(vehicles, where)):
        mine = set(_squares(vehicle, along))
        for way in (1, -1):
            to = along + way
            while 0 <= to <= ACROSS - vehicle[2] and not (taken - mine) & set(_squares(vehicle, to)):
                yield n, to
                to += way


def out(vehicles, where):
    return where[0] == ACROSS - vehicles[0][2]


def quickest(vehicles, where):
    """The shortest way out from here, as a list of slides. It tries everything, but there isn't so very much to try."""
    start = tuple(where)
    came, queue = {start: None}, deque([start])
    masks = [[sum(1 << square for square in _squares(vehicle, along)) for along in range(ACROSS - vehicle[2] + 1)] for vehicle in vehicles]
    while queue:
        now = queue.popleft()
        if out(vehicles, now):
            way = []
            while came[now]:
                now, slide = came[now]
                way.append(slide)
            return way[::-1]
        full = sum(mask[along] for mask, along in zip(masks, now))
        for n, along in enumerate(now):
            rest = full - masks[n][along]
            for step in (1, -1):
                to = along + step
                while 0 <= to < len(masks[n]) and not masks[n][to] & rest:
                    after = now[:n] + (to,) + now[n + 1:]
                    if after not in came:
                        came[after] = (now, (n, to))
                        queue.append(after)
                    to += step
    return None


def _done(village):
    return village.parking["done"] if village.parking else {}


def _open(village, n):
    """You can have another go at anything that you've done, and you can do the next one in each field."""
    done = _done(village)
    return str(n) in done or all(str(i) in done for i in range(n - n % EACH, n))


def _follow(village, n, moves):
    """Goes through what you did, from the beginning, and says where everything is now."""
    if type(n) is not int or not 0 <= n < len(MUDDLES) or not _open(village, n):
        raise ValueError("that field’s locked")
    if type(moves) is not list or len(moves) > LONGEST:
        raise ValueError("everybody has lost count. Put them all back, and start again")
    vehicles = MUDDLES[n][2]
    where = [vehicle[3] for vehicle in vehicles]
    for move in moves:
        if type(move) is not list or len(move) != 2 or any(type(part) is not int for part in move) or tuple(move) not in set(_slides(vehicles, where)):
            raise ValueError("there’s something in the way")
        where[move[0]] = move[1]
    return vehicles, where


def hint(village, n, moves):
    """What the steward would do next."""
    vehicles, where = _follow(village, n, moves)
    way = quickest(vehicles, where)
    if not way:
        raise ValueError("it’s out already")
    return dict(which=way[0][0], to=way[0][1], left=len(way))


def leave(village, n, moves, helped):
    """Somebody has got out of the gate."""
    vehicles, where = _follow(village, n, moves)
    if type(helped) is not bool:
        raise ValueError("ask the steward")
    if not out(vehicles, where):
        raise ValueError("it isn’t out yet")
    had, before, star = dict(_done(village)), len(_done(village)), tally(village)[1]
    took, least, was = len(moves), MUDDLES[n][1], had.get(str(n))
    had[str(n)] = took if not helped and (not was or took < was) else was or 0              # nought is with some help from the steward
    village.parking = dict(done=had)
    name, after = _leaving(n)[1], _leaving(n)[3]
    me = resident.you(village) if village.you else None
    who, starred = me.name if me else "A visitor", tally(village)[1] and not star
    if not before:
        village.tell(f"{who} has been sorting out the cars in the top field. {name[0].upper() + name[1:]} is out, and nobody else is." if n < EACH else f"{who} has got {name} out of the car park, by moving everybody else’s.", "village", 3, [me] if me else [])
    elif starred:
        village.tell(f"{who} has now got {len(had)} people out of the car park, and has been given a hat that says “Steward”.", "village", 5, [me] if me else [])
    said = f"{name[0].upper() + name[1:]} is out. {after} "
    said += "The steward will be telling people about that." if helped else f"That took {took} moves, and nobody could do it in fewer." if took <= least else f"That took {took} moves. It can be done in {least}."
    return dict(said=said, star=starred, best=not helped and took <= least)


def _leaving(n):
    return LEAVING[(n + n // EACH) % len(LEAVING)]


def tally(village):
    done = _done(village)
    return len(done), len(done) >= STAR and all(any(int(n) // EACH == field for n in done) for field in range(len(FIELDS)))


def _whose(village, n):
    """Who belongs to everything that's in the way. They're the same people for as long as the same people live here."""
    dice = random.Random(f"parked {village.seed} {n}")
    folk = sorted((p for p in village.living() if village.is_adult(p) and not (p.you or p.guest or p.visiting)), key=lambda p: p.id)
    dice.shuffle(folk)
    where, found = dice.sample(WHERE, len(WHERE)), []
    waiting, colours = {long: [] for long in SORTS}, []
    for i, (_, _, long, _) in enumerate(MUDDLES[n][2][1:]):
        waiting[long] = waiting[long] or dice.sample(SORTS[long], len(SORTS[long]))                    # one of each, before there are two of anything
        colours = colours or dice.sample(range(8), 8)
        sort, colour, back = waiting[long].pop(), colours.pop(), dice.random() < .5
        name, first = (folk[i % len(folk)].name, folk[i % len(folk)].first) if folk else ("Somebody", "Somebody")
        found.append(dict(sort=sort, colour=colour, back=back, name=f"{name}’s {CALLED[sort]}", says=where[i % len(where)].format(first=first)))
    return found


def page(village):
    done = _done(village)
    fields = []
    for field, (name, says) in enumerate(NAMES):
        these = range(field * EACH, (field + 1) * EACH)
        fields.append(dict(name=name, says=says, muddles=[dict(n=n, open=_open(village, n), done=str(n) in done, took=done.get(str(n), 0), least=MUDDLES[n][1]) for n in these], next=next((n for n in these if str(n) not in done), these[0])))
    return dict(fields=fields, done=len(done), all=len(MUDDLES), star=tally(village)[1], enough=STAR)


def muddle(village, n):
    """One of them, with everybody in it."""
    vehicles, _ = _follow(village, n, [])
    key, name, why, _ = _leaving(n)
    return dict(n=n, least=MUDDLES[n][1], why=why, vehicles=[dict(across=across, line=line, long=long, at=at, **who) for (across, line, long, at), who in zip(vehicles, [dict(sort=key, colour=0, back=False, name=name[0].upper() + name[1:], says=why)] + _whose(village, n))])
