"""Merge several ZMK layers into one keymap-drawer layer.

Usage: python merge_layers.py parsed.yaml merged.yaml

Key indices (3 rows x 12 columns = 0-35, thumb keys = 36-41):
    row 0:  0 .. 11     row 1: 12 .. 23     row 2: 24 .. 35
    thumbs: 36 37 38 | 39 40 41
Glyph names (g_*) are drawn by keymap_drawer.config.yaml.
"""
import sys

import yaml

src, out = sys.argv[1], sys.argv[2]
data = yaml.safe_load(open(src))
layers = data["layers"]


def get_layer(name):
    for k, v in layers.items():
        if k.lower() == name.lower():
            return v
    sys.exit(f"Layer '{name}' not found. Layers in file: {list(layers)}")


def legend(k):
    """Main text of a key, or '' for transparent/empty keys."""
    if isinstance(k, dict):
        if k.get("type") == "trans":
            return ""
        s = str(k.get("t") or k.get("s") or "")
    else:
        s = str(k or "")
    return "" if s in ("", "▽") else s


bravo = get_layer("Bravo")
numpunc = get_layer("NumPunc")
symbols = get_layer("Symbols")

# Large centered labels (taken from the Bravo layer positions)
CENTER = {
    0: "Tab", 11: "Caps",
    12: "Ctrl", 23: "Ctrl",
    24: "GUI", 35: "GUI",
    34: "Alt",
}

# Top-right (blue) glyphs: arrows, bluetooth + number, volume
BLUE_GLYPHS = {
    8: "g_up", 19: "g_left", 20: "g_down", 21: "g_right",
    0: "g_bt0", 1: "g_bt1", 12: "g_bt2", 13: "g_bt3", 24: "g_bt4", 25: "g_btx",
    11: "g_vol_up", 23: "g_vol_dn", 35: "g_mute",
}

# Thumb keys with shift: top half = Shift, bottom half = tap legend
SHIFT_THUMBS = {36: "Esc", 41: "$$g_bksp$$"}

# Layer-switch keys: index -> (css type, label or None)
LAYER_KEYS = {
    37: ("numpunc", None),     # red
    40: ("symbols", None),     # green
    5: ("func", None),         # blue (keeps its Bravo letter and corner legends)
    6: ("func", None),         # blue
    38: ("nav", "Nav"),        # white
    39: ("mouse", "Mouse"),    # white
}

merged = []
for i in range(len(bravo)):
    key = {}

    # Bravo letters only -> bottom right (white)
    b = legend(bravo[i])
    if len(b) == 1 and b.isalpha():
        key["br"] = b

    # NumPunc -> bottom left (red)
    n = legend(numpunc[i])
    if n:
        key["bl"] = n

    # Symbols -> top left (green)
    s = legend(symbols[i])
    if s:
        key["tl"] = s

    # Key 5: show only the delete symbol (no backspace)
    if i == 5:
        key.pop("bl", None)
        key["tl"] = "$$g_del$$"

    # Arrows / bluetooth / volume -> top right (blue)
    if i in BLUE_GLYPHS:
        key["tr"] = f"$$%s$$" % BLUE_GLYPHS[i]

    # Large centered modifier labels
    if i in CENTER:
        key["t"] = CENTER[i]

    # Shift (top) + Esc / Backspace (bottom)
    if i in SHIFT_THUMBS:
        key = {"s": "Shift", "h": SHIFT_THUMBS[i]}

    # Layer-switch keys: colored background
    if i in LAYER_KEYS:
        typ, label = LAYER_KEYS[i]
        if i in (5, 6):
            key["type"] = typ
        else:
            key = {"type": typ}
            if label:
                key["t"] = label

    merged.append(key)

data["layers"] = {"Merged": merged}
data.pop("combos", None)
yaml.safe_dump(data, open(out, "w"), allow_unicode=True, sort_keys=False)
