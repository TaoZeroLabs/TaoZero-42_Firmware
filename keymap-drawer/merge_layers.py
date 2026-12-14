"""Basic Layers: several ZMK layers drawn on one set of keys.

Usage: python merge_layers.py parsed.yaml basic-layers.yaml [layout.json [layout-out.json]]

Formatting is LAYER based. Every layer has a spot on a 3x3 grid on the keycap (numbered from the
bottom-left corner) and a color, and all of its legends go there:

        7 8 9
        4 5 6
        1 2 3

Only five spots are ever used: 7 and 9 (top corners), 1 and 3 (bottom corners) and 2 (bottom center,
for strings longer than one character). Spot 2 excludes spots 1 and 3, so when 2 is taken only 7 and 9
remain.

Layers are referenced by NUMBER (their order in the .keymap, starting at 0, the same number you use
in &lt / &mo / &to). Nothing depends on key positions, so remapping keys in your keymap moves the
legends with them. Edit the SETTINGS block below to change the look.

How a key is filled in:
  1. The base layer comes first: its tap legend takes spot 3 (or 2 if it is a string longer than one
     character) and the hold part of a hold-tap (mod-tap, layer-tap, &mo, &tog ...) takes spot 9.
  2. Then every other layer, in the order of LAYERS, takes its own spot.
  3. If a spot is taken, or the legend would touch its neighbor, it moves on: a string longer than one
     character tries spot 2 first, then the next free corner (same row, same column, then diagonal).
  4. If nothing is free the legend is skipped and listed in the build log.
Text is never shrunk. Legends become symbols where one exists (see glyph_index.py); keys that switch
layers follow the same rules as every other key.
"""
import sys

import yaml

from layer_common import (BASE_CSS, CLS, FIELD, WHITE, RED, GREEN, BLUE, Resolver, draw_config, default_layout,
                          glyph_width, ink_for, shrink_layout, split, write_view)

# ============================== SETTINGS ==============================
BASE = 0            # layer number of the base layer ("Alpha")
BASE_LONG_POS = 2   # spot for strings longer than 1 character (base layer always; other layers when their own spot is taken)
HOLD_POS = 9        # spot for the hold part of a hold-tap: mod-tap holds (shift, ctrl ...) and layer-switch labels

# layer number -> grid position and color of its legends.
#   "label": optional text shown, in the hold spot (HOLD_POS), on keys that ACTIVATE this layer.
#   "size":  optional font size (px) for this layer's text legends (default 21).
# When two layers share a position, the one listed first wins on keys where both have a legend.
# (Layer numbers are the order of the layers in your .keymap, starting at 0. If you add, delete or
# reorder layers, update the numbers here - the build log prints which name each number points to.)
LAYERS = {
    0: {"pos": 3, "color": WHITE},                    # Alpha
    1: {"pos": 7, "color": RED},                      # NumPunc
    2: {"pos": 1, "color": GREEN},                    # Symbols
    4: {"pos": 9, "color": WHITE, "label": "MOUS"},   # Mouse
    3: {"pos": 9, "color": WHITE, "label": "NAV"},    # Navigation
    6: {"pos": 9, "color": BLUE, "size": 16},         # Function
}

# Functions that are never shown from non-base layers (none: every legend is shown if it has a spot)
HIDE = set()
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
print("info: Basic Layers uses " + ", ".join(f"{n}={names[n]}" for n in LAYERS), file=sys.stderr)

GAP = 1             # minimum space (px) between legends on the same row
HALF = 23           # distance (px) from the key center to the corner legends
SPOTS = (7, 9, 1, 2, 3)                                     # the only spots ever used
NEXT_CORNER = {7: (9, 1, 3), 9: (7, 3, 1), 1: (3, 7, 9), 3: (1, 9, 7), 2: (7, 9, 1, 3)}   # same row, same column, diagonal


def font_px(n, pos):
    """Font size of a text legend of layer n at a grid position (matches the css below)."""
    return LAYERS[n].get("size", 19 if pos == 2 else 21)


def width_px(item, pos):
    kind, val, n = item
    return glyph_width(val) if kind == "glyph" else len(val) * 0.6 * font_px(n, pos)


def span(pos, w):
    """Horizontal extent (px from the key center) of a legend at a spot."""
    if pos in (7, 1):
        return -HALF, -HALF + w
    if pos in (9, 3):
        return HALF - w, HALF
    return -w / 2, w / 2


def usable(pos, item, slots):
    """Free, not excluded by position 2 / positions 1 and 3, and not touching its neighbor on the row."""
    if pos in slots:
        return False
    if (pos == 2 and (1 in slots or 3 in slots)) or (pos in (1, 3) and 2 in slots):
        return False
    row = {7: 0, 9: 0, 1: 1, 3: 1}.get(pos)
    a0, a1 = span(pos, width_px(item, pos))
    for p, other in slots.items():
        if row is not None and {7: 0, 9: 0, 1: 1, 3: 1}.get(p) == row:
            b0, b1 = span(p, width_px(other, p))
            if a0 < b1 + GAP and b0 < a1 + GAP:
                return False
    return True


def place(item, natural, slots, where):
    """Put a legend on its natural spot, or move it on: position 2 for strings, then the next free corner."""
    kind, val, _ = item
    options = [natural]
    if kind == "text" and len(val) > 1 and natural != BASE_LONG_POS:
        options.append(BASE_LONG_POS)
    options += [c for c in NEXT_CORNER.get(natural, (7, 9, 1, 3)) if c not in options]
    for pos in options:
        if pos in SPOTS and usable(pos, item, slots):
            slots[pos] = item
            return
    print(f"note: {where}: no free spot for '{val}', not shown", file=sys.stderr)


merged, used_glyphs = [], set()
for i in range(len(base)):
    slots = {}                                              # grid position -> (kind, value, layer)

    # base layer: the tap legend (position 3, or 2 if longer than one character) and the hold legend
    tap, hold = split(base[i])
    base_legend = R.resolve(base[i], BASE)
    if base_legend:
        kind, val = base_legend
        place((kind, val, BASE), BASE_LONG_POS if kind == "text" and len(val) > 1 else LAYERS[BASE]["pos"],
              slots, f"key {i}")
    activated = R.activated_layer(base[i])                  # &lt, &mo, &tog, &sl, &to ...
    if hold and activated is None:
        h_legend = R.resolve_hold(hold)
        if h_legend:
            place((*h_legend, BASE), HOLD_POS, slots, f"key {i}")

    # keys that activate a styled layer: colored background (+ optional label in the hold spot)
    act = activated if activated in LAYERS and activated != BASE else None
    if act is not None and LAYERS[act].get("label"):
        place(("text", LAYERS[act]["label"], act), HOLD_POS, slots, f"key {i}")

    # the other layers, in order: each takes its own spot, or moves on if it is taken
    for n, cfg in LAYERS.items():
        if n == BASE:
            continue
        legend = R.resolve(nums[n][i], n)
        if not legend or legend == base_legend or legend in HIDE:
            continue
        place((*legend, n), cfg["pos"], slots, f"key {i}")

    key = {}
    for pos, (kind, val, n) in slots.items():
        if kind == "glyph":
            used_glyphs.add((val, pos))
            key[FIELD[pos]] = f"$${val}-{pos}$$"
        else:
            key[FIELD[pos]] = val
    tokens = sorted(f"P{pos}L{n}" for pos, (_, _, n) in slots.items()) + ([f"A{act}"] if act is not None else [])
    if tokens:
        key["type"] = " ".join(tokens)
    merged.append(key)

# ---- style: base look + one block per layer, generated from LAYERS
css = BASE_CSS
for n, cfg in LAYERS.items():
    col = cfg["color"]
    for pos in SPOTS:
        c = CLS[pos]
        size = f" font-size: {cfg['size']}px;" if cfg.get("size") else ""
        css += (f"text.{c}.P{pos}L{n} {{ fill: {col};{size} }}\n"
                f"use.{c}.P{pos}L{n} {{ fill: {col}; stroke: {col}; }}\n")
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
