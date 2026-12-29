"""Ukrainian and Russian on the computer's Ukrainian layout, and the switch between the languages."""

from english import COMBOS, FN
from keys import case, chord, hold, hold_two, other_hand, roll, tap, wait

SWITCH = hold(FN, tap("B"))
SECOND = chord("GV")

LETTERS = dict(zip("Q W F P B J L U Y ' A R S T G M N E I O Z X C D V K H".split(), "ьшзпбйлуіяарстгмнеиоыхчдвкж"))
RELATIVES = dict(zip("Q W G C V J U E Y A O".split(), "ъщґцф'юєїэё"))
KEY_OF = {letter: key for key, letter in LETTERS.items()}
SECOND_KEY_OF = {letter: key for key, letter in RELATIVES.items()}

UKRAINIAN = "Чуєш їх, доцю, га? Кумедна ж ти, прощайся без ґольфів."
RUSSIAN = "Съешь же ещё этих мягких французских булок, да выпей чаю."

# Public-domain prose, and words with the rarer letters.
LONG_UKRAINIAN = (
    "Як умру, то поховайте мене на могилі, серед степу широкого, на Вкраїні милій, щоб лани широкополі, і Дніпро, "
    "і кручі було видно, було чути, як реве ревучий. Реве та стогне Дніпр широкий, сердитий вітер завива, додолу "
    "верби гне високі, горами хвилю підійма. Село! І серце одпочине. Село на нашій Україні неначе писанка, село. "
    "Зеленим гаєм поросло. Її об'їзд, з'їзд, ґанок, цей фільм, щогла, ще й єдність, подвір'я, цікаво, ґудзик, фея, "
    "щастя, цяцька, їжак, моєї, твоєї")
LONG_RUSSIAN = (
    "Все счастливые семьи похожи друг на друга, каждая несчастливая семья несчастлива по-своему. Всё смешалось в "
    "доме Облонских. Мой дядя самых честных правил, когда не в шутку занемог, он уважать себя заставил и лучше "
    "выдумать не мог. Его пример другим наука. Объезд, подъём, съёмка, эхо, этот, поэт, щётка, цифра, фонарь, "
    "эффект, юный, люблю, ещё, её, моё, щука, суббота, вожжи, длинный")

# Where Cyrillic types something else than Base with the same combo.
SHIFTED = {"LU": "„", "UY": "“", "ZX": None, "DV": None}


def write(text, pace=110, thumb_shift=False):
    events = []
    for character in text:
        letter = character.lower()
        if character == "!":
            events += hold("MAG", tap("?"))
        elif character == "-":
            events += chord("NH", 200)
        elif letter in SECOND_KEY_OF or letter in KEY_OF:
            key = SECOND_KEY_OF.get(letter) or KEY_OF[letter]
            steps = (chord("GV", 120) if letter in SECOND_KEY_OF else []) + tap(key, pace)
            shift = "MAG" if thumb_shift else other_hand(key)
            events += steps if character == letter else hold(shift, steps)
        else:
            events += tap("SPC" if character == " " else character, pace)
    return events


def cyrillic(name, types, *steps):
    return case(f"Cyrillic: {name}", "{CYR on}" + types + "{CYR off}", SWITCH, *steps, SWITCH)


def letters():
    yield cyrillic("letters", "".join(LETTERS.values()), *map(tap, LETTERS))
    yield cyrillic("capitals", "".join(LETTERS.values()).upper(), *(hold(other_hand(key), tap(key)) for key in LETTERS))
    yield cyrillic("relatives", "".join(RELATIVES.values()), *(SECOND + tap(key) for key in RELATIVES))
    yield cyrillic("relatives' capitals", "ЪЩҐЦФЮЄЇЭЁ",
                   *(hold(other_hand(key), SECOND, tap(key)) for key in RELATIVES if key != "J"))
    yield cyrillic("no relative", "ка", SECOND, tap("K"), tap("A"))
    yield cyrillic("relative amid a quick word", "моє", tap("M", 50), tap("O", 35), chord("GV", 60), tap("E"))
    for word in ("не", "ст", "пр", "гв", "то", "вд", "рс", "ли"):
        yield cyrillic(f"rolled {word}", word, roll([KEY_OF[letter] for letter in word], 45))


def prose():
    yield cyrillic("Ukrainian", UKRAINIAN, write(UKRAINIAN))
    yield cyrillic("Russian", RUSSIAN, write(RUSSIAN))
    yield cyrillic("apostrophe", "м'яч", write("м'яч"))
    for pace, thumb_shift in ((110, False), (70, True)):
        yield cyrillic(f"long Ukrainian, {pace} ms", LONG_UKRAINIAN, write(LONG_UKRAINIAN, pace, thumb_shift))
        yield cyrillic(f"long Russian, {pace} ms", LONG_RUSSIAN, write(LONG_RUSSIAN, pace, thumb_shift))


def symbols():
    # A letter follows each, as the computer may be on English for a moment.
    for keys, plain, shifted in COMBOS:
        if keys == "GV":  # The Second layer.
            continue
        yield cyrillic(f"combo {keys}", plain + "ф", chord(keys), SECOND, tap("V"))
        shifted = SHIFTED.get(keys, shifted)
        if shifted:
            yield cyrillic(f"combo Shift+{keys}", shifted + "а", hold(other_hand(keys[0]), chord(keys)), tap("A"))
    yield cyrillic("fullscreen", "<A-Return>ф", chord("WFP"), SECOND, tap("V"))
    yield cyrillic("punctuation", ",.?;:!", tap(","), tap("."), tap("?"), hold("S", tap(","), tap("."), tap("?")))
    yield cyrillic("sentence end", "а. Б", tap("A"), hold("MAG", tap("SPC")), tap("B"))
    yield cyrillic("a letter right after @", "@м", chord("WR", 25), tap("M"))
    yield cyrillic("numbers", "12,5.3/4-6+7=8*9ы", hold("Z", *map(tap, "H , ? E ENT . ' N J I M L K U O Y".split())), tap("Z"))


def shortcuts():
    """With Ctrl, Alt or Super the English key goes out."""
    for key in LETTERS:
        if key != "T":  # It is the Ctrl.
            yield cyrillic(f"Ctrl+{key}", f"<C-{key.lower()}>", hold(other_hand(key, "T", "N"), tap(key)))
    yield cyrillic("two modifiers", "<M-S-v><C-S-t><C-,><C-.><C-S-.>",
                   hold_two("O", "E", tap("V")), hold_two("N", "E", tap("T")),
                   hold("T", tap(",")), hold("T", tap(".")), hold_two("T", "S", tap(".")))
    yield cyrillic("Ctrl on the thumb", "<C-c><C-v>", hold("SPC", tap("C"), tap("V")))
    yield cyrillic("Ctrl+symbols", "<C-/><C-`><C-\\><C-[>",
                   hold("T", chord("E,")), hold("N", chord("RX")), hold("N", chord("SC")), hold("T", chord("H,")))


def magic():
    yield cyrillic("Magic repeats", "аллббжжххєє", tap("A"), tap("L"), tap("MAG"), tap("B"), tap("MAG"), tap("H"),
                   tap("MAG"), tap("X"), tap("MAG"), SECOND, tap("E"), tap("MAG"))
    yield cyrillic("Magic is Shift", ".Жа", tap("."), tap("MAG", 150), tap("H"), tap("A"))
    yield cyrillic("caps-word", "ЖБХЮЄЇЫҐЭЪ'Я а", wait(1500), hold("S", tap("MAG")), tap("H"), tap("B"), tap("X"),
                   *(SECOND + tap(key) for key in "UEY"), tap("Z"), *(SECOND + tap(key) for key in "GAQJ"),
                   tap("'"), tap("SPC"), tap("A"))


def switching():
    yield cyrillic("Fn", "<Up><F1><XF86Launch5>", hold(FN, tap("U"), tap("X"), tap("V")))
    yield cyrillic("Fn G does nothing", "а", hold(FN, tap("G")), tap("A"))
    right_switch = hold("ENT", tap("B"))
    yield case("switch with the right Fn", "{CYR on}а{CYR off}a", right_switch, tap("A"), right_switch, tap("A"))
    yield case("French off, then Cyrillic and back", "{FRENCH on}{FRENCH off}{CYR on}т{CYR off}e",
               hold(FN, tap("G")), SWITCH, tap("T"), SWITCH, tap("E"))


def cases():
    yield from letters()
    yield from prose()
    yield from symbols()
    yield from shortcuts()
    yield from magic()
    yield from switching()
