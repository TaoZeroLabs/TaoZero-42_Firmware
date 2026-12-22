"""Advanced Layers: the Power layer and every layer after it, with hotkeys labeled in plain words.

Usage: python advanced_layers.py parsed.yaml advanced-layers.yaml [hotkey-index.yaml]

* Shows layers from number ADV_START onward (empty and placeholder layers are skipped).
* A key that sends a hotkey combo (Ctrl+T, Win+Left, ...) gets its plain-word label from the hotkey
  index: 1 to 3 words, drawn top to bottom in grid positions 8, 5, 2
  (what it does, what it affects, direction or descriptor).
  Combos that are not in the index get an automatic label and a note in the build log.
* Keys that activate the Navigation / Mouse layers stay black on white, wherever they are mapped,
  labeled with the name of the layer being shown (PWR on the Power layer).
Nothing depends on key positions, so remapping keys in your keymap moves the labels with them.
"""
import os
import re
import sys

import yaml

from layer_common import BASE_CSS, FIELD, WHITE, Resolver, draw_config, glyph_variant, ink_for, modifier_label, norm, split, write_view

# ============================== SETTINGS ==============================
BASE = 0            # layer number of the base layer ("Alpha"): where the Nav / Mouse keys are found
ADV_START = 8       # first layer number shown (the Power layer)
HOTKEYS = "hotkeys-windows.yaml"   # hotkey index (next to this script); one index per operating system
WORD_SIZE = 12      # font size (px) of hotkey words
# layer number -> color of the keys that activate it (+ their default label)
ACTIVATORS = {
    4: {"color": WHITE, "label": "NAV"},    # Navigation
    5: {"color": WHITE, "label": "MOUS"},   # Mouse
}
# shown layer number -> label on those keys while that layer is drawn (the keys you hold to reach it)
LAYER_LABELS = {
    8: "PWR",                                # Power
}
# ======================================================================

MODS = {"CTL": ("CTRL",), "CTRL": ("CTRL",), "CONTROL": ("CTRL",), "SFT": ("SHIFT",), "SHIFT": ("SHIFT",),
        "ALT": ("ALT",), "ALTGR": ("ALT",), "GUI": ("WIN",), "WIN": ("WIN",), "CMD": ("WIN",), "META": ("WIN",),
        "SUPER": ("WIN",),
        "MEH": ("CTRL", "ALT", "SHIFT"),                    # keymap-drawer's name for Ctrl+Alt+Shift
        "HYPER": ("CTRL", "ALT", "SHIFT", "WIN")}           # ...and for Ctrl+Alt+Shift+Win
MOD_ORDER = ["CTRL", "ALT", "SHIFT", "WIN"]
MOD_SHORT = {"CTRL": "C", "ALT": "A", "SHIFT": "S", "WIN": "W"}
CHARS = {"+": "PLUS", "-": "MINUS", "=": "EQUALS", ",": "COMMA", ".": "PERIOD", "/": "SLASH", "\\": "BACKSLASH",
         ";": "SEMICOLON", "'": "QUOTE", "`": "GRAVE", "[": "LEFTBRACKET", "]": "RIGHTBRACKET"}
KEYS = {"ESCAPE": "ESC", "RETURN": "ENTER", "RET": "ENTER", "BKSP": "BACKSPACE", "BSPC": "BACKSPACE",
        "DEL": "DELETE", "INS": "INSERT", "PGUP": "PAGEUP", "PGDN": "PAGEDOWN", "PAGEDN": "PAGEDOWN",
        "PRTSC": "PRINTSCREEN", "PSCRN": "PRINTSCREEN", "LEFTARROW": "LEFT", "RIGHTARROW": "RIGHT",
        "UPARROW": "UP", "DOWNARROW": "DOWN", "SPC": "SPACE"}


def canon_key(text):
    t = text.strip()
    if t in CHARS:
        return CHARS[t]
    t = re.sub(r"[\s_]+", "", t.upper())
    return KEYS.get(t, t)


def parse_combo(text):
    """'Ctl+Gui+LEFT ARROW' -> (frozenset({'CTRL', 'WIN'}), 'LEFT'). A plain key has no modifiers."""
    mods, rest = set(), text.strip()
    while True:
        m = re.match(r"^([A-Za-z]+)\+(.+)$", rest)
        if m and m.group(1).upper() in MODS:
            mods.update(MODS[m.group(1).upper()])
            rest = m.group(2)
        else:
            return frozenset(mods), canon_key(rest)


def load_index(path):
    index = {}
    if os.path.exists(path):
        for combo, label in (yaml.safe_load(open(path)) or {}).items():
            index[parse_combo(str(combo))] = str(label).split()[:3]
    else:
        print(f"warning: hotkey index {path} not found; combos get automatic labels", file=sys.stderr)
    return index


def fallback_words(mods, key):
    """No entry in the index: spell the combo out in up to 3 short words."""
    words = [m for m in MOD_ORDER if m in mods] + [key]
    if len(words) > 3:
        words = ["+".join(MOD_SHORT[m] for m in MOD_ORDER if m in mods), key]
    return words


src, out = sys.argv[1], sys.argv[2]
index = load_index(sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), HOTKEYS))
layers = yaml.safe_load(open(src))["layers"]
names = list(layers)
nums = list(layers.values())
if BASE >= len(nums):
    sys.exit(f"BASE is layer {BASE}, but the keymap only has {len(nums)} layers: {dict(enumerate(names))}")
base = nums[BASE]
R = Resolver(names)
print(f"info: Advanced Layers: base layer {BASE}={names[BASE]}, "
      + ", ".join(f"{n}={names[n]} ({c['label']})" for n, c in ACTIVATORS.items() if n < len(names))
      + f", showing layer {ADV_START}" + (f"={names[ADV_START]}" if ADV_START < len(names) else "") + " and after", file=sys.stderr)
unlabeled = {}

# which keys activate Navigation / Mouse (found from the base layer, so it follows remapping)
activator = {}
for i, k in enumerate(base):
    n = R.activated_layer(k)                                 # &lt, &mo, &tog, &sl, &to ...
    if n in ACTIVATORS:
        activator[i] = n

words_pos = {1: [8], 2: [8, 5], 3: [8, 5, 2]}   # words fill positions 8, 5, 2 in order from the top
out_layers, used_glyphs = {}, set()
for n in range(ADV_START, len(nums)):
    keys, has_content = [], False
    for i, k in enumerate(nums[n]):
        key, tokens = {}, []
        tap, _ = split(k)
        if tap and tap.lower() not in R.low_names:
            mods, name = (frozenset(), tap) if modifier_label(tap) else parse_combo(tap)
            words = index.get((mods, name))
            if words is None and mods:
                words = fallback_words(mods, name)
                unlabeled[tap] = unlabeled.get(tap, 0) + 1
            legend = None if mods else R.resolve(k, n)        # plain keys: symbol or short text if there is one
            if legend:
                kind, val = legend
                if kind == "glyph":
                    used_glyphs.add((val, 5))
                    key[FIELD[5]] = f"$${val}-5$$"
                else:
                    key[FIELD[5]] = val
            elif words:
                for pos, word in zip(words_pos[len(words)], words):
                    key[FIELD[pos]] = word.upper()
                tokens.append("W")
        has_content = has_content or bool(key)
        if i in activator:
            tokens.append(f"A{activator[i]}")
            if not key:
                key[FIELD[5]] = LAYER_LABELS.get(n, ACTIVATORS[activator[i]]["label"])
        if tokens:
            key["type"] = " ".join(tokens)
        keys.append(key)
    if has_content:                                           # skip empty / placeholder layers
        out_layers[names[n]] = keys

css = BASE_CSS + "use { fill: #ffffff; stroke: #ffffff; }\n" + f"text.W {{ font-size: {WORD_SIZE}px; }}\n"
for n, cfg in ACTIVATORS.items():
    ink = ink_for(cfg["color"])
    css += (f"rect.A{n} {{ fill: {cfg['color']}; }}\n"
            f"text.A{n} {{ fill: {ink} !important; }}\n"
            f"use.A{n} {{ fill: {ink} !important; stroke: {ink} !important; }}\n")

if not out_layers:
    print(f"note: nothing to show - no layer at number {ADV_START} or after has any bindings", file=sys.stderr)
    sys.exit(0)
write_view(out, draw_config(css, used_glyphs), out_layers)
R.report()
for combo, count in sorted(unlabeled.items()):
    print(f"note: hotkey '{combo}' is not in {HOTKEYS}, using an automatic label (x{count})", file=sys.stderr)
