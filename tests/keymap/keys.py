"""Key presses for the simulated keyboard.

A key goes by what Base types on it, and the thumbs by SPC TAB ENT MAG. Every function returns
a list of events, (key, pressed, ms until the next event), so that they add up and nest.
"""

from dataclasses import dataclass

KEYS = """Q W F P B J L U Y '
          A R S T G M N E I O
          Z X C D V K H , . ?
          SPC TAB ENT MAG""".split()
LEFT_HAND = "QWFPBARSTGZXCDV"
COLUMNS = 10


def press(key, ms):
    return [(key, True, ms)]


def release(key, ms):
    return [(key, False, ms)]


def tap(key, then=200):
    return press(key, 60) + release(key, then)


def chord(keys, then=400, apart=3, held=60):
    """Two or more keys pressed almost together."""
    *first, last = keys
    events = [event for key in first for event in press(key, apart)] + press(last, held)
    return events + [event for key in first for event in release(key, 2)] + release(last, then)


def hold(key, *steps):
    """A key held for as long as the steps take."""
    return press(key, 400) + sum(steps, []) + release(key, 400)


def hold_two(first, second, *steps):
    return press(first, 400) + press(second, 400) + sum(steps, []) + release(second, 100) + release(first, 400)


def roll(keys, ms):
    """All pressed in turn before the first one is let go."""
    return [event for key in keys for event in press(key, ms)] + [event for key in keys for event in release(key, ms)]


def typed(keys, step, held):
    """Typing at an even pace: a key every `step` ms, each down for `held`."""
    moments = sorted([(i * step, True, key) for i, key in enumerate(keys)]
                     + [(i * step + held, False, key) for i, key in enumerate(keys)])
    ends = [at for at, _, _ in moments[1:]] + [moments[-1][0] + 500]
    return [(key, pressed, end - at) for (at, pressed, key), end in zip(moments, ends)]


def wait(ms):
    """Changes the pause after the step before it."""
    return [(None, None, ms)]


def other_hand(key, left="S", right="E"):
    """The home-row Shift on the hand that does not press `key`."""
    return right if key in LEFT_HAND else left


@dataclass
class Case:
    name: str
    types: str  # what the computer gets, as decode.py writes it
    events: list


def case(name, types, *steps):
    """All cases run in one go. Each types "jj" first, by which decode.py tells them apart, and
    has to end where the next one can: on Base, with every key up."""
    events = tap("J", 60) + tap("J")
    for event in [*wait(700), *sum(steps, []), *wait(700)]:
        if event[0] is None:
            events[-1] = (*events[-1][:2], event[2])
        else:
            events.append(event)
    return Case(name, types, events)


def devicetree(events):
    """The events as the mock keyboard matrix takes them."""
    lines = []
    for key, pressed, ms in events:
        row, column = divmod(KEYS.index(key), COLUMNS)
        lines.append(f"ZMK_MOCK_{'PRESS' if pressed else 'RELEASE'}({row},{column},{ms})")
    return "\n".join(lines)
