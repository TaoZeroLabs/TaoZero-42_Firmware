"""Basic Layers: several ZMK layers drawn on one set of keys.

Usage: python merge_layers.py parsed.yaml basic-layers.yaml [layout.json [layout-out.json]]

Formatting is LAYER based: every layer has a spot on a 3x3 grid on the keycap
(numbered from the bottom-left corner) and a color, and all of its legends go there:

        7 8 9
        4 5 6
        1 2 3

Layers are referenced by NUMBER (their order in the .keymap, starting at 0, the same
number you use in &lt / &mo / &to). Nothing depends on key positions, so remapping keys
in your keymap moves the legends with them. Edit the SETTINGS block to change the look.
"""
import sys

import yaml

from layer_common import (BASE_CSS, CLS, FIELD, WHITE, RED, GREEN, BLUE, Resolver, draw_config, default_layout,
                          ink_for, shrink_layout, split, write_view)

# ============================== SETTINGS ==============================
BASE = 1            # layer number of the base layer ("Bravo")
BASE_LONG_POS = 2   # base-layer legends longer than 1 character go here instead of their normal spot
CROWDED_POS = 5     # ...or here when something already sits in the bottom-left corner (position 1)
HOLD_POS = 8        # hold part of a base-layer hold-tap (e.g. the shift of &mt LEFT_SHIFT ESCAPE)

# layer number -> grid position and color of its legends.
#   "label": optional text shown in the center of keys that ACTIVATE this layer.
#   "size":  optional font size (px) for this layer's text legends (default 21).
# When two layers share a position, the one listed first wins on keys where both have a legend.
LAYERS = {
    1: {"pos": 3, "color": WHITE},                    # Bravo
    2: {"pos": 7, "color": RED},                      # NumPunc
    3: {"pos": 1, "color": GREEN},                    # Symbols
    5: {"pos": 9, "color": WHITE, "label": "MOUS"},   # Mouse
    4: {"pos": 9, "color": WHITE, "label": "NAV"},    # Navigation
    7: {"pos": 9, "color": BLUE, "size": 16},         # Function
}

# Functions that are never shown from non-base layers (they only repeat what the base layer has)
HIDE = {("glyph", "g_bksp")}
# ======================================================================

src, out = sys.argv[1], sys.argv[2]
layers = yaml.safe_load(open(src))["layers"]
names = list(layers)
nums = list(layers.values())                # layer number -> keys
for n in LAYERS:
    if n >= len(nums):
        sys.exit(f"LAYERS refers to layer {n}, but the keymap only has {len(nums)} layers: {dict(enumerate(names))}")
if BASE not in LAYERS:
    sys.exit("BASE must also be listed in LAYERS")
base = nums[BASE]
R = Resolver(names)

merged, used_glyphs = [], set()
for i in range(len(base)):
    slots = {}                                              # grid position -> (kind, value, layer)

    # base layer: the tap legend (position 3, or 2 if longer than one character) and the hold legend
    tap, hold = split(base[i])
    base_legend = R.resolve(base[i], BASE)
    if base_legend:
        kind, val = base_legend
        slots[BASE_LONG_POS if kind == "text" and len(val) > 1 else LAYERS[BASE]["pos"]] = (kind, val, BASE)
    activated = R.layer_number(hold) if hold else None
    if hold and activated is None:
        h_legend = R.resolve_hold(hold)
        if h_legend:
            slots[HOLD_POS] = (*h_legend, BASE)

    # the other layers, each at its own position
    for n, cfg in LAYERS.items():
        if n == BASE:
            continue
        legend = R.resolve(nums[n][i], n)
        if not legend or legend == base_legend or legend in HIDE or cfg["pos"] in slots:
            continue
        slots[cfg["pos"]] = (*legend, n)

    # a long base label (position 2) would run into a bottom-left legend (position 1): move it to the center
    if BASE_LONG_POS in slots and 1 in slots and CROWDED_POS not in slots:
        slots[CROWDED_POS] = slots.pop(BASE_LONG_POS)

    # keys that activate a styled layer: colored background (+ optional label)
    act = activated if activated in LAYERS and activated != BASE else None
    if act is not None and LAYERS[act].get("label") and 5 not in slots:
        slots[5] = ("text", LAYERS[act]["label"], act)

    key = {}
    for pos, (kind, val, n) in slots.items():
        if kind == "glyph":
            used_glyphs.add((val, pos))
            key[FIELD[pos]] = f"$${val}-{pos}$$"
        else:
            key[FIELD[pos]] = val
    tokens = sorted({f"L{n}" for *_, n in slots.values()}) + ([f"A{act}"] if act is not None else [])
    if tokens:
        key["type"] = " ".join(tokens)
    merged.append(key)

# ---- style: base look + one block per layer, generated from LAYERS
css = BASE_CSS
for n, cfg in LAYERS.items():
    col = cfg["color"]
    classes = {CLS[cfg["pos"]]} | ({CLS[BASE_LONG_POS], CLS[CROWDED_POS], CLS[HOLD_POS]} if n == BASE else set())
    for c in sorted(classes):
        size = f" font-size: {cfg['size']}px;" if cfg.get("size") else ""
        css += f"text.{c}.L{n} {{ fill: {col};{size} }}\nuse.{c}.L{n} {{ fill: {col}; stroke: {col}; }}\n"
for n, cfg in LAYERS.items():
    if n == BASE:
        continue
    ink = ink_for(cfg["color"])
    css += (f"rect.A{n} {{ fill: {cfg['color']}; }}\n"
            f"text.A{n} {{ fill: {ink} !important; }}\n"
            f"use.A{n} {{ fill: {ink} !important; stroke: {ink} !important; }}\n")

write_view(out, draw_config(css, used_glyphs), {"Basic Layers": merged})
R.report()
shrink_layout(len(merged),
              sys.argv[3] if len(sys.argv) > 3 else default_layout(),
              sys.argv[4] if len(sys.argv) > 4 else (sys.argv[3] if len(sys.argv) > 3 else default_layout()))
