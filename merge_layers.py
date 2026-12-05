"""Merge several ZMK layers into one keymap-drawer layer.

Usage: python merge_layers.py parsed.yaml merged.yaml
"""
import re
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
    """Return the main text of a key, or '' for transparent/empty keys."""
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
nav = get_layer("Navigation")
func = get_layer("Function")

# Key indices: 3 rows x 12 columns = 0-35, thumb keys = 36-41
NAV_ARROWS = [8, 19, 20, 21]                 # up, left, down, right
FN_BLUETOOTH = [0, 1, 12, 13, 24, 25]        # BT 0-4 and BT clear
FN_VOLUME = [11, 23, 35]                     # vol up, vol down, mute

# Layer-switch keys: index -> (label, css type)
LAYER_KEYS = {
    37: ("NumPunc", "numpunc"),   # &lt 2 SPACE
    38: ("Nav", "nav"),           # &lt 4 ENTER
    39: ("Mouse", "mouse"),       # &lt 5 ENTER
    40: ("Symbols", "symbols"),   # &lt 3 SPACE
    5: ("Fn", "func"),            # &lt 7 (left inner top key)
    6: ("Fn", "func"),            # &lt 7 (right inner top key)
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

    # Arrows / bluetooth / volume -> top right (blue)
    blue = ""
    if i in NAV_ARROWS:
        blue = legend(nav[i])
    elif i in FN_BLUETOOTH or i in FN_VOLUME:
        blue = legend(func[i])
    if blue:
        key["tr"] = re.sub(r"\s+", "", blue)

    # Layer-switch keys get a colored background
    if i in LAYER_KEYS:
        name, typ = LAYER_KEYS[i]
        key["type"] = typ
        if i in (5, 6):
            key["tr"] = name              # keep the Bravo letter, add label
        else:
            key = {"t": name, "type": typ}  # thumb keys: label only

    merged.append(key)

data["layers"] = {"Merged": merged}
data.pop("combos", None)
yaml.safe_dump(data, open(out, "w"), allow_unicode=True, sort_keys=False)
