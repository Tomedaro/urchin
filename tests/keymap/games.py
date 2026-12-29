"""The game profiles: their keys, the ways between them, and typing in a game."""

from cyrillic import SWITCH
from english import FN, FPS, LEADER
from keys import case, chord, hold, press, release, roll, tap, wait

PROFILES = {"FPS": FPS, "RPG": chord("NEI"), "FACT": chord("H,.")}
MORE = {"FPS": "A", "RPG": "TAB", "FACT": "TAB"}  # The key for the numbers.
TYPE = tap("ENT")
RUN = tap("F", 90)  # The first W of two.


def game(profile, name, types, *steps):
    switch = PROFILES[profile]
    return case(f"{profile}: {name}", f"{{{profile} on}}{types}{{{profile} off}}", switch, *steps, switch)


def shared(profile):
    """What every profile has, some of it on other keys."""
    fps, factorio = profile == "FPS", profile == "FACT"
    more = MORE[profile]
    number_keys = "X C D R S T W F P SPC".split() if factorio else "W P B G V D C X".split()
    numbers = "1234567890" if factorio else "12345678"
    on_q = "7" if factorio else "1"  # The number on Q.

    yield game(profile, "left hand", "<Tab>qwerasdf" + ("g" if fps else "z") + "xcv ",
               *map(tap, "Q W F P B R S T G X C D V SPC".split()))
    yield game(profile, "right hand", "yuiophjkl;nm,./<Return>", *map(tap, "J L U Y ' M N E I O K H , . ? MAG".split()))
    yield game(profile, "Shift", "Q", hold("TAB" if fps else "A", tap("W")))

    yield game(profile, "numbers, held", numbers, hold(more, *map(tap, number_keys)))
    yield game(profile, "numbers, tapped", numbers, *(tap(more) + tap(key) for key in number_keys))
    yield game(profile, "number, then a letter", on_q + "q", tap(more), tap("W"), tap("W"))
    yield game(profile, "tapped twice", on_q + "q", tap(more), tap(more), tap("W"), tap("W"))
    yield game(profile, "tapped and forgotten", "q", tap(more), wait(700 if fps else 1250), tap("W"))
    yield game(profile, "number while W is held", "w" + on_q, press("F", 150), tap(more), tap("W"), release("F", 300))
    yield game(profile, "F-keys", "<F1><F5><F6><F10><F11><F12>", hold(more, *map(tap, "J'MOKH")))
    yield game(profile, "tapped, then Tab", {"FPS": "<Escape>", "RPG": "<Tab>", "FACT": "<C-y>"}[profile],
               tap(more), tap("Q"))
    yield game(profile, "tapped, then a modifier held", "<C-q>" if fps else "Q", tap(more), hold("Z" if fps else "A", tap("W")))

    yield game(profile, "letters between keys", "tbmi", *map(chord, ("BG", "VD", "DC", "CX")))
    yield game(profile, "letter between F and V", "z" if fps else "g", chord("GV"))
    yield game(profile, "Enter on Z+C", "<Return>", chord("XD"))
    yield game(profile, "between, while W is held", "wt", hold("F", chord("BG")))
    yield game(profile, "between, just after a key", "dt", tap("T", 60), chord("BG"))
    yield game(profile, "60 ms apart they are two keys", "rfcx", roll("BG", 60), roll("DC", 60))

    yield game(profile, "type and send", "{TYPE on}hi/<Return>{TYPE off}q",
               TYPE, tap("H"), tap("I"), chord("E,"), tap("ENT"), tap("W"))
    yield game(profile, "type and cancel", "{TYPE on}w<Escape>{TYPE off}q", TYPE, tap("W"), chord("WF"), tap("W"))
    yield game(profile, "type, sent with F+P", "{TYPE on}F<Return>{TYPE off}q",
               TYPE, hold("E", tap("F")), chord("FP"), tap("W"))
    yield game(profile, "type, first key soon", "{TYPE on}f<Return>{TYPE off}", tap("ENT", 40), tap("F"), tap("ENT"))
    yield game(profile, "type, with Fn", "{TYPE on}<Up><Return>{TYPE off}", TYPE, hold(FN, tap("U")), tap("ENT"))


def ways_out(profile):
    switch = PROFILES[profile]
    on, off = f"{{{profile} on}}", f"{{{profile} off}}"
    yield case(f"{profile}: thumb twice is Base", f"{on}{off}w", switch, tap("ENT", 80), tap("ENT"), tap("W"))
    yield game(profile, "thumb twice, slowly", "{TYPE on}<Return>{TYPE off}", tap("ENT", 300), tap("ENT"))
    yield case(f"{profile}: over Qwerty", f"e{on}w{off}ef",
               LEADER, tap("Q"), tap("F"), switch, tap("F"), switch, tap("F"), LEADER, tap("C"), tap("F"))
    yield case(f"{profile}: from Cyrillic", "{CYR on}{CYR off}" + f"{on}q{off}w",
               SWITCH, switch, tap("W"), switch, tap("W"))


def fps():
    yield game("FPS", "Q+E and E+R stay letters", "qeer", chord("WP"), chord("PB"))
    yield game("FPS", "jump with the weapons held", " 2", hold("A", tap("SPC"), tap("P")))
    yield game("FPS", "quick swap and back", "25", press("A", 40), tap("P", 40), release("A", 60),
               press("A", 40), tap("V", 40), release("A", 200))
    yield case("FPS: Leader G", "{FPS on}q{FPS off}w", LEADER, tap("G"), tap("W"), FPS, tap("W"))
    yield case("FPS: left while W is held", "{FPS on}w{FPS off}w", FPS, hold("F", FPS), tap("W"))


def rpg_and_factorio():
    for profile in ("RPG", "FACT"):
        yield game(profile, "H on E+R", "h", chord("PB"))
        yield game(profile, "Esc on Q+E", "<Escape>", chord("WP"))
        yield game(profile, "More, then Space", "0" if profile == "FACT" else " ", tap("TAB"), tap("SPC"))
    yield game("RPG", "quick save", "<F5>", chord("CV"))
    yield game("RPG", "jump with More held", " 3", hold("TAB", tap("SPC"), tap("B")))
    yield game("RPG", "Alt with More", "<A-Tab>", hold("TAB", hold("Z", tap("Q"))))
    yield game("RPG", "W twice runs", "wWq", RUN, tap("F"), tap("W"))
    yield game("RPG", "W twice slowly walks", "wwq", tap("F", 300), tap("F"), tap("W"))
    yield game("RPG", "W, then A walks", "wa", tap("F", 80), tap("R"))
    yield game("RPG", "letter between keys right after W", "wt", tap("F", 70), chord("BG"))
    yield game("RPG", "number while running has its Shift", "wW!",
               RUN, press("F", 300), tap("TAB", 150), tap("W"), release("F", 300))
    yield game("FACT", "production", "p", chord("CV"))
    yield game("FACT", "Alt with More", "<C-A-y>", hold("TAB", hold("Z", tap("Q"))))
    yield game("FACT", "planners", "<A-d><A-u><A-b>", *(tap("TAB") + tap(key) for key in "BGV"))
    yield game("FACT", "quickbar choice", "!@", hold("A", tap("TAB"), tap("X")),
               press("A", 200), press("TAB", 300), tap("C"), release("TAB", 100), release("A", 300))
    yield game("FACT", "copy, cut, paste, undo", "<C-c><C-x><C-v><C-z>", *(hold("Z", tap(key)) for key in "DCVX"))


def round_trips():
    for order in (("FPS", "RPG", "FACT", "FPS"), ("FACT", "RPG", "FPS", "FACT")):
        yield case(" to ".join(order), "".join(f"{{{profile} on}}{{{profile} off}}" for profile in order) + "w",
                   *(PROFILES[profile] for profile in order), PROFILES[order[-1]], tap("W"))


def cases():
    for profile in PROFILES:
        yield from shared(profile)
        yield from ways_out(profile)
    yield from fps()
    yield from rpg_and_factorio()
    yield from round_trips()
