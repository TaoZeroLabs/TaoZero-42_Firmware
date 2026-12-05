"""Build the "Basic Layers" overview: several ZMK layers drawn on one set of keys.

Usage: python merge_layers.py parsed.yaml basic-layers.yaml [layout.json [layout-out.json]]

Every 1.5u key in the physical layout is redrawn as 1u (bottom edge kept in place), whatever is
mapped to it. layout.json defaults to corne-layout.json next to this script, and when no output file is given it is
updated in place (safe to run repeatedly), so older workflows keep working.

Everything is decided by what a key DOES (its binding), never by its position,
so remapping keys in your .keymap moves the labels with them. Edit the SETTINGS
block below to change layer names, labels and styles.
"""
import json
import math
import os
import re
import sys

import yaml

# ------------------------------- SETTINGS -------------------------------
BASE_LAYER = "Bravo"        # letters (and : ;) are shown from this layer, bottom right, white
RED_LAYER = "NumPunc"       # legends shown upper left, red
GREEN_LAYER = "Symbols"     # legends shown lower left, green
OUTPUT_LAYER_NAME = "Basic Layers"

# Layer-tap keys on the base layer: target layer -> (key style, label, keep other legends?)
#   label: text, "tap" = the key's own tap function (SPACE -> SPC), or None for no label
LAYER_KEYS = {
    "NumPunc":    ("numpunc", "tap",  False),   # red key
    "Symbols":    ("symbols", "tap",  False),   # green key
    "Navigation": ("nav",     "NAV",  False),   # white key
    "Mouse":      ("mouse",   "MOUS", False),   # white key
    "Function":   ("func",    None,   True),    # blue key
}

SIDE = r"(?:LEFT |RIGHT |L|R)?"
# Plain keys on the base layer that get a label on the bottom half of the key
BOTTOM_LABELS = [
    (r"TAB", "TAB"),
    (SIDE + r"(?:CTRL|CONTROL)", "CTRL"),
    (SIDE + r"(?:GUI|WIN|WINDOWS|CMD|COMMAND|META|SUPER)", "GUI"),
    (SIDE + r"(?:ALT|OPT|OPTION)", "ALT"),
    (r"(?:SFT\+|SHIFT\+)?CAPS ?LOCK", "CAPS"),
    (r"ESC|ESCAPE", "ESC"),
    (r"ENTER|RETURN|RET", "ENT"),
    (r"SPACE", "SPC"),
]
SHORT = {"SPACE": "SPC", "ENTER": "ENT", "ESCAPE": "ESC", "BACKSPACE": "BKSP", "DELETE": "DEL", "TAB": "TAB"}

# Bindings found on ANY layer that get an icon in the top right of their key
GLYPH_FUNCS = [
    (r"UP ARROW|UP", "g_up"), (r"DOWN ARROW|DOWN", "g_down"),
    (r"LEFT ARROW|LEFT", "g_left"), (r"RIGHT ARROW|RIGHT", "g_right"),
    (r"VOLUME UP|VOL UP", "g_vol_up"),
    (r"VOLUME DOWN|VOLUME DN|VOL DOWN|VOL DN", "g_vol_dn"),
    (r"MUTE", "g_mute"),
    (r"BT CLR(?: ALL)?", "g_btx"),
    (r"&MKP (?:LCLK|MB1)", "g_clk_l"),
    (r"&MKP (?:RCLK|MB2)", "g_clk_r"),
    (r"&MKP (?:MCLK|MB3)", "g_clk_m"),
]
# ------------------------------------------------------------------------

src, out = sys.argv[1], sys.argv[2]
layers = yaml.safe_load(open(src))["layers"]


def norm(s):
    return re.sub(r"\s+", " ", str(s).replace("_", " ").upper()).strip()


def find_layer(name, required=False):
    for k in layers:
        if k.lower() == str(name).lower():
            return k
    if required:
        sys.exit(f"Layer '{name}' not found. Layers in file: {list(layers)}")
    return None


def split(k):
    """(tap, hold) text of a parsed key; ('', '') for transparent/empty keys."""
    if isinstance(k, dict):
        if k.get("type") == "trans":
            return "", ""
        return str(k.get("t") or k.get("s") or ""), str(k.get("h") or "")
    s = "" if k is None else str(k)
    return ("", "") if s in ("", "▽") else (s, "")


def match_label(tap):
    for pattern, label in BOTTOM_LABELS:
        if re.fullmatch(pattern, norm(tap)):
            return label
    return None


def glyph_for(k):
    """Icon name for a binding such as an arrow, volume, bluetooth or mouse click."""
    tap, hold = split(k)
    if not tap:
        return None
    if norm(tap) == "BT" and re.fullmatch(r"\d", hold.strip()):
        return f"g_bt{hold.strip()}"
    m = re.fullmatch(r"BT (?:SEL )?(\d)", norm(tap))
    if m:
        return f"g_bt{m.group(1)}"
    if not hold:
        for pattern, glyph in GLYPH_FUNCS:
            if re.fullmatch(pattern, norm(tap)):
                return glyph
    return None


base_name = find_layer(BASE_LAYER, required=True)
base = layers[base_name]
red = layers.get(find_layer(RED_LAYER))
green = layers.get(find_layer(GREEN_LAYER))
layer_keys = {find_layer(n).lower(): v for n, v in LAYER_KEYS.items() if find_layer(n)}

merged = []
for i in range(len(base)):
    key = {}
    tap, hold = split(base[i])
    ntap, nhold = norm(tap), norm(hold)
    target = find_layer(hold) if hold else None
    style = layer_keys.get(target.lower()) if target else None

    # Base layer letters, colon, semicolon -> bottom right (white)
    if len(tap) == 1 and (tap.isalpha() or tap in ":;"):
        key["br"] = tap

    # Red / green layer legends -> upper left / lower left
    delete_glyph = None
    for layer, pos in ((red, "tl"), (green, "bl")):
        if layer is None:
            continue
        t, _ = split(layer[i])
        if not t or norm(t) == "BACKSPACE":
            continue
        if norm(t) in ("DELETE", "DEL"):
            delete_glyph = delete_glyph or "$$g_del$$"          # green circled X
        else:
            key[pos] = t

    # Plain delete on the base layer -> white circled X
    if not hold and ntap in ("DELETE", "DEL"):
        delete_glyph = delete_glyph or "$$g_del_w$$"

    # Arrows, bluetooth, volume, mouse clicks (from any layer) -> top right
    for layer in layers.values():
        g = glyph_for(layer[i])
        if g:
            key["tr"] = f"$${g}$$"
            break

    # Delete (circled X) -> upper right; if an icon already sits there, use the next free corner
    if delete_glyph:
        free = [p for p in ("tr", "tl", "bl", "br") if p not in key]
        key[free[0] if free else "tr"] = delete_glyph

    # Plain modifier-like keys on the base layer -> label on the bottom half
    if tap and not hold:
        if ntap == "BACKSPACE":
            key["h"] = "$$g_bksp$$"
        else:
            label = match_label(tap)
            if label:
                key["h"] = label
        # a bottom label would collide with a lower-left legend: move that one to the left-middle
        if "h" in key and "bl" in key:
            key["left"] = key.pop("bl")

    # Shift hold-tap -> SHFT on the top half, tap function on the bottom half
    if hold and not style and re.search(r"\b(?:SHIFT|SHFT|SFT)\b", nhold):
        bottom = "$$g_bksp$$" if ntap == "BACKSPACE" else (match_label(tap) or tap)
        key = {"s": "SHFT", "h": bottom}

    # Layer-tap keys -> colored by their target layer
    if style:
        typ, label, keep = style
        if keep:
            key["type"] = typ
        else:
            key = {"type": typ}
        if label:
            key["t"] = SHORT.get(ntap, tap.upper()) if label == "tap" else label

    merged.append(key)

yaml.safe_dump({"layers": {OUTPUT_LAYER_NAME: merged}}, open(out, "w"), allow_unicode=True, sort_keys=False)

# Draw every 1.5u physical key (the inner corne thumbs) as 1u, keeping its bottom edge in place
layout_in = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "corne-layout.json")
layout_out = sys.argv[4] if len(sys.argv) > 4 else layout_in
if os.path.exists(layout_in):
    layout = json.load(open(layout_in))
    if len(layout) != len(merged):
        print(f"warning: {layout_in} has {len(layout)} keys but the keymap has {len(merged)}; layout left unchanged",
              file=sys.stderr)
    else:
        for phys in layout:
            if phys["h"] > 1:
                d = (phys["h"] - 1) / 2
                a = math.radians(phys["r"])
                phys["rx"] = round(phys["rx"] - d * math.sin(a), 4)
                phys["ry"] = round(phys["ry"] + d * math.cos(a), 4)
                phys["y"] = round(phys["ry"] - 0.5, 4)
                phys["x"] = round(phys["rx"] - phys["w"] / 2, 4)
                phys["h"] = 1.0
        json.dump(layout, open(layout_out, "w"), indent=1)
