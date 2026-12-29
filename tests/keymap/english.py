"""Base, its combos and the leader."""

from keys import case, chord, hold, hold_two, other_hand, press, release, roll, tap, typed, wait

LEADER = chord("ST")
FN = "TAB"
FULLSCREEN = chord("WFP")
FPS = chord("LUY")

GREEK = dict(zip("ABGDEZHVIKLMNXOPRSTUFCYW", "αβγδεζηθικλμνξοπρστυφχψω"))

# Keys, what they type, and what they type with Shift, if that is worth a case.
COMBOS = [
    ("WF", "<Escape>", None),
    ("FP", "<Return>", "<S-Return>"),
    ("RS", "<BackSpace>", "<Delete>"),
    ("RST", "<C-BackSpace>", None),
    ("ZX", "<C-z>", "<C-S-z>"),
    ("DV", "<C-S-z>", "<C-S-z>"),
    ("XD", "<C-x>", None),
    ("XC", "<C-Insert>", None),
    ("CD", "<S-Insert>", None),
    ("XCD", "<M-v>", None),
    ("AS", "<C-M-Left>", None),
    ("SG", "<C-M-Right>", None),
    ("LU", "«", "‹"),
    ("UY", "»", "›"),
    ("NE", "(", "<"),
    ("EI", ")", ">"),
    ("H,", "[", "{"),
    (",.", "]", "}"),
    ("WR", "@", None),
    ("FS", "#", None),
    ("PT", "$", None),
    ("BG", "%", None),
    ("RX", "`", "~"),
    ("SC", "\\", "|"),
    ("TD", "=", "+"),
    ("GV", "gv", None),
    ("JM", "^", None),
    ("LN", "+", None),
    ("UE", "*", None),
    ("YI", "&", None),
    ("MK", "–", "—"),
    ("NH", "-", "_"),
    ("E,", "/", "?"),
    ("I.", "…", None),
]


def leader():
    for key, letter in GREEK.items():
        yield case(f"Leader E {key}", letter, LEADER, tap("E"), tap(key))
        yield case(f"Leader E Shift+{key}", letter.upper(), LEADER, tap("E"), hold(other_hand(key), tap(key)))
    for key, letter, capital in (("A", "ä", "Ä"), ("O", "ö", "Ö"), ("S", "ß", "ß")):
        yield case(f"Leader {key}", letter, LEADER, tap(key))
        yield case(f"Leader Shift+{key}", capital, LEADER, hold(other_hand(key), tap(key)))
    yield case("Leader U E", "ü", LEADER, tap("U"), tap("E"))
    yield case("Leader Shift+U E", "Ü", LEADER, hold("S", tap("U"), tap("E")))
    # The wait is for Magic not to repeat the letter before.
    yield case("Magic, Leader A", "Ä", wait(1500), tap("MAG", 100), LEADER, tap("A"))
    yield case("Leader, no such letter", "h", LEADER, tap("H"))


def combos():
    for keys, plain, shifted in COMBOS:
        yield case(f"combo {keys}", plain, chord(keys))
        if shifted:
            yield case(f"combo Shift+{keys}", shifted, hold(other_hand(keys[0]), chord(keys)))
    yield case("fullscreen", "<A-Return>", FULLSCREEN)

    # Rolled or overlapping letters stay letters.
    for word in ("ST", "STR", "RS", "LU", "UL", "NE", "EI", "AS"):
        yield case(f"rolled {word}", word.lower(), roll(word, 45))
    for ms in (35, 45, 70):
        yield case(f"rolled ST, {ms} ms apart", "st", roll("ST", ms))
    for word, paces in (("NEI", (20, 45)), ("EIN", (20, 45)), ("NIE", (20, 45)), ("LUY", (20, 45)), ("H,.", (20, 45)),
                        ("WFP", (35, 45))):
        for ms in paces:
            yield case(f"rolled {word}, {ms} ms apart", word.lower(), roll(word, ms))
    for keys in ("LUY", "NEI", "WFP"):
        yield case(f"{keys} right after a letter", "a" + keys.lower(), tap("A", 60), chord(keys))
    for word in ("HELPFUL", "AWFUL", "STEPFATHER", "CUPFUL"):
        for step, held in ((60, 75), (90, 110), (140, 100)):
            yield case(f"{word}, a letter each {step} ms", word.lower(), typed(word, step, held))


def enter_and_backspace():
    for ms in (5, 15, 28):
        for first, second in ("FP", "PF"):
            yield case(f"Enter right after a letter, {first} {second} {ms} ms apart", "a<Return>",
                       press("A", 40), release("A", 20), press(first, ms), press(second, 60), release(first, 3),
                       release(second, 400))
    yield case("Enter held, F first", "<Return>", press("F", 20), press("P", 500), release("F", 3), release("P", 400))
    yield case("Esc, 28 ms apart", "<Escape>", press("W", 28), press("F", 60), release("W", 3), release("F", 400))
    # Held it repeats, so that the key has to be down before the letter comes.
    for first, second in ("RS", "SR"):
        yield case(f"Backspace held, {first} first", "<BackSpace>k",
                   press(first, 3), press(second, 500), tap("K", 100), release(first, 3), release(second, 400))
        yield case(f"Alt+Shift, {first} then {second}", "<A-S-k>",
                   press(first, 200), press(second, 400), tap("K", 100), release(second, 3), release(first, 400))


def keys_and_layers():
    yield case(".", ".", tap("."))
    yield case("Shift+.", ":", hold("S", tap(".")))
    yield case("Ctrl+.", "<C-.>", hold("T", tap(".")))
    yield case("Ctrl+Shift+.", "<C-S-.>", hold_two("T", "S", tap(".")))
    yield case("Super+Shift+.", "<M-S-.>", hold_two("A", "S", tap(".")))
    yield case("Alt+Shift+.", "<A-S-.>", hold_two("R", "S", tap(".")))
    yield case(",", ",", tap(","))
    yield case("Shift+,", ";", hold("S", tap(",")))
    yield case("Ctrl+Shift+,", "<C-S-,>", hold_two("T", "S", tap(",")))
    yield case("thumb Enter", "<Return>", tap("ENT"))
    yield case("Shift+thumb Enter", "<S-Return>", hold("S", tap("ENT")))
    yield case("right Fn", "<Home>", hold("ENT", tap("J")))
    yield case("Fn, arrow, Enter", "<Up><Return>", hold(FN, tap("U"), tap("ENT")))
    yield case("Num, Enter", "<Return>", hold("Z", tap("TAB")))
    yield case("Fn V is F14", "<XF86Launch5>", hold(FN, tap("V")))
    yield case("French", "{FRENCH on}é{FRENCH off}te",
               hold(FN, tap("G")), hold("T", tap("E")), hold(FN, tap("G")), tap("T"), tap("E"))
    yield case("mouse", "{MOUSE on}{MOUSE off}q", LEADER, tap("M"), tap("U"), tap("Q"))
    yield case("reset key let go early", "q",
               press("TAB", 400), press("ENT", 400), press("Z", 300),
               release("Z", 200), release("ENT", 100), release("TAB", 300), tap("Q"))


def cases():
    yield from leader()
    yield from combos()
    yield from enter_and_backspace()
    yield from keys_and_layers()
