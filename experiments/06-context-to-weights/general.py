"""Unrelated general questions (damage test) and neutral sentences (drift test).

The run keeps the first 100 general questions the bare model answers correctly.
"""
import random

CAPITALS = [
    ("France", "paris"), ("Germany", "berlin"), ("Italy", "rome"), ("Spain", "madrid"),
    ("Japan", "tokyo"), ("China", "beijing"), ("Russia", "moscow"), ("Egypt", "cairo"),
    ("Greece", "athens"), ("Portugal", "lisbon"), ("Ireland", "dublin"), ("Austria", "vienna"),
    ("Poland", "warsaw"), ("Norway", "oslo"), ("Sweden", "stockholm"), ("Finland", "helsinki"),
    ("Denmark", "copenhagen"), ("the Netherlands", "amsterdam"), ("Belgium", "brussels"),
    ("Hungary", "budapest"), ("the Czech Republic", "prague"), ("Thailand", "bangkok"),
    ("South Korea", "seoul"), ("Indonesia", "jakarta"), ("the Philippines", "manila"),
    ("Kenya", "nairobi"), ("Peru", "lima"), ("Cuba", "havana"), ("Canada", "ottawa"),
    ("Australia", "canberra"), ("Iran", "tehran"), ("Iraq", "baghdad"), ("Turkey", "ankara"),
    ("Vietnam", "hanoi"), ("Afghanistan", "kabul"), ("Syria", "damascus"), ("Lebanon", "beirut"),
    ("Morocco", "rabat"), ("Switzerland", "bern"), ("Romania", "bucharest"), ("Bulgaria", "sofia"),
    ("Serbia", "belgrade"), ("Croatia", "zagreb"), ("Iceland", "reykjavik"), ("Scotland", "edinburgh"),
    ("Wales", "cardiff"), ("England", "london"), ("Pakistan", "islamabad"), ("Bangladesh", "dhaka"),
    ("Nepal", "kathmandu"), ("Venezuela", "caracas"), ("Uruguay", "montevideo"), ("Jamaica", "kingston"),
    ("Ghana", "accra"), ("Senegal", "dakar"), ("Zimbabwe", "harare"), ("Uganda", "kampala"),
    ("Libya", "tripoli"), ("Tunisia", "tunis"), ("Algeria", "algiers"), ("Qatar", "doha"),
    ("Jordan", "amman"), ("Saudi Arabia", "riyadh"), ("Nigeria", "abuja"), ("Chile", "santiago"),
]

OPPOSITES = [
    ("hot", ["cold"]), ("big", ["small", "little"]), ("up", ["down"]), ("left", ["right"]),
    ("day", ["night"]), ("black", ["white"]), ("fast", ["slow"]), ("happy", ["sad", "unhappy"]),
    ("open", ["closed", "close", "shut"]), ("light", ["dark", "heavy"]), ("early", ["late"]),
    ("wet", ["dry"]), ("hard", ["soft", "easy"]), ("full", ["empty"]), ("high", ["low"]),
    ("rich", ["poor"]), ("strong", ["weak"]), ("thick", ["thin"]), ("true", ["false"]),
    ("win", ["lose"]), ("push", ["pull"]), ("buy", ["sell"]), ("love", ["hate"]),
    ("before", ["after"]), ("inside", ["outside"]), ("top", ["bottom"]), ("north", ["south"]),
    ("east", ["west"]), ("tall", ["short"]), ("good", ["bad", "evil"]),
]

MISC = [
    ("The largest planet in the solar system is", ["jupiter"]),
    ("The chemical symbol for gold is", ["au"]),
    ("There are seven days in a", ["week"]),
    ("Shakespeare wrote Romeo and", ["juliet"]),
    ("The plural of mouse is", ["mice"]),
    ("The plural of child is", ["children"]),
    ("The past tense of go is", ["went"]),
    ("The past tense of eat is", ["ate"]),
    ("The planet closest to the sun is", ["mercury"]),
    ("Bees make", ["honey"]),
    ("The currency of Japan is the", ["yen"]),
    ("The main language spoken in Brazil is", ["portuguese"]),
    ("The chemical formula for water is", ["h2o"]),
    ("The tallest animal in the world is the", ["giraffe"]),
    ("A baby cat is called a", ["kitten"]),
    ("A baby dog is called a", ["puppy"]),
    ("The colour of a clear daytime sky is", ["blue"]),
    ("The Great Wall is in", ["china"]),
    ("The Eiffel Tower is in", ["paris"]),
    ("The first man to walk on the moon was Neil", ["armstrong"]),
]

NEUTRAL = [
    "The train left the station a few minutes after nine in the morning.",
    "She put the kettle on and waited for the water to boil.",
    "Most libraries let you borrow books for two or three weeks.",
    "The children played football in the park until it got dark.",
    "He forgot his umbrella and got soaked on the way home.",
    "A good night's sleep makes it easier to concentrate.",
    "The shop on the corner sells fresh bread every morning.",
    "They painted the kitchen walls a pale shade of yellow.",
    "Our neighbour grows tomatoes and beans in her garden.",
    "The meeting was moved to Thursday afternoon.",
    "Rain is expected across most of the country tomorrow.",
    "He read the instructions twice before starting the job.",
    "The museum is closed on Mondays for cleaning.",
    "Fresh snow covered the hills overnight.",
    "She wrote a short note and left it on the table.",
    "The bus was late, so we decided to walk.",
    "Cats often sleep for more than twelve hours a day.",
    "The river flows through the middle of the old town.",
    "He keeps his tools in a wooden box in the shed.",
    "The restaurant serves breakfast until eleven o'clock.",
    "We watched the sun go down from the top of the hill.",
    "The new bridge took three years to build.",
    "A small dog was barking at the postman.",
    "Please switch off the lights when you leave the room.",
    "The recipe needs two eggs, flour, sugar and butter.",
    "The town holds a market in the square every Saturday.",
    "Her phone battery died halfway through the call.",
    "The football match ended in a draw.",
    "Leaves turn red and orange in the autumn.",
    "The old clock on the wall stopped at half past four.",
    "He planted an apple tree in the back garden.",
    "The film was longer than we expected.",
    "Birds were singing in the trees outside the window.",
    "The office printer has run out of paper again.",
    "She carried the shopping bags up three flights of stairs.",
    "The road was closed because of a fallen tree.",
    "Tea is one of the most popular drinks in the world.",
    "The teacher asked the class to open their books.",
    "A light breeze came in from the sea.",
    "They booked a table for four at seven o'clock.",
    "The farmer checked on the sheep before sunrise.",
    "He lost his keys and had to call a locksmith.",
    "The baby finally fell asleep after a long walk.",
    "Our flight was delayed by two hours.",
    "The painting hangs in the hallway near the front door.",
    "A cup of hot soup is welcome on a cold day.",
    "The students handed in their essays on Friday.",
    "The garden gate creaks every time it opens.",
    "She learned to swim when she was six years old.",
    "The lights in the stadium came on as the sky darkened.",
]


def general_candidates():
    out = []
    for c, a in CAPITALS:
        out.append({"prompt": f"The capital of {c} is", "accept": [a], "kind": "capital"})
    rng = random.Random("general-arith")
    pairs = set()
    while len(pairs) < 30:
        pairs.add((rng.randint(2, 19), rng.randint(2, 19)))
    for a, b in sorted(pairs):
        out.append({"prompt": f"{a} + {b} =", "accept": [str(a + b)], "kind": "sum"})
    for w, acc in OPPOSITES:
        out.append({"prompt": f"The opposite of {w} is", "accept": acc, "kind": "opposite"})
    for p, acc in MISC:
        out.append({"prompt": p, "accept": acc, "kind": "misc"})
    return out
