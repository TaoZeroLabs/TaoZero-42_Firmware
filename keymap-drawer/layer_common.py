"""Shared pieces for the layer images: colors, symbols, glyph drawings and helpers.

You normally do not need to edit this file. Look and layout settings live at the top of
merge_layers.py (Basic Layers) and advanced_layers.py (Advanced Layers); the symbols for hotkey
functions (media keys, copy / paste, zoom, ...) are drawn and indexed in glyph_index.py.
"""
import json
import math
import os
import re
import sys
from collections import Counter

import yaml

RED, GREEN, BLUE, WHITE = "#b90301", "#4bb902", "#038eff", "#ffffff"

# Key size / margins (px)
KEY = 72
MARGIN = 11
GLYPH_BOX = 24      # internal glyph box; each glyph's visible height is set in GLYPHS below

SIDE = r"(?:LEFT |RIGHT |L|R)?"
# normalized binding text -> symbol (svg glyph)
SYMBOLS = [
    (r"TAB", "g_tab"),
    (r"(?:SFT\+|SHIFT\+)?CAPS ?LOCK|CAPS|CLCK", "g_caps"),
    (r"ENTER|RETURN|RET|KP ENTER", "g_enter"),
    (r"SPACE", "g_space"),
    (r"BACKSPACE|BSPC", "g_bksp"),
    (r"DELETE|DEL", "g_del"),
    (r"UP ARROW|UP", "g_up"), (r"DOWN ARROW|DOWN", "g_down"),
    (r"LEFT ARROW|LEFT", "g_left"), (r"RIGHT ARROW|RIGHT", "g_right"),
    (r"PAGE UP|PG UP|PGUP", "g_pgup"), (r"PAGE DOWN|PAGE DN|PG DN|PGDN", "g_pgdn"),
    (r"HOME", "g_home"), (r"END", "g_end"),
    (r"VOLUME UP|VOL UP", "g_vol_up"),
    (r"VOLUME DOWN|VOLUME DN|VOL DOWN|VOL DN", "g_vol_dn"),
    (r"MUTE", "g_mute"),
    (r"BT CLR(?: ALL)?", "g_btX"),
    (r"&MKP (?:LCLK|MB1)", "g_clk_l"), (r"&MKP (?:RCLK|MB2)", "g_clk_r"), (r"&MKP (?:MCLK|MB3)", "g_clk_m"),
]
# normalized binding text -> short text (for functions with no good symbol)
TEXTS = [
    (SIDE + r"(?:CTRL|CONTROL)", "CTRL"),
    # GUI remains the display form for the Windows / Command aliases.
    # META is listed separately because some keymaps preserve that spelling.
    (SIDE + r"(?:GUI|WIN|WINDOWS|CMD|COMMAND)", "GUI"),
    (SIDE + r"META", "META"),
    (SIDE + r"SUPER", "SUP"),       # accepted for custom aliases; not a stock ZMK keycode
    (SIDE + r"(?:ALT|OPT|OPTION)", "ALT"),
    (r"ESC|ESCAPE", "ESC"),
    (r"MEH", "MEH"),
    (r"HYPER|HYP", "HYP"),
    (r"INSERT|INS", "INS"),
    (r"PRINT ?SCREEN|PSCRN|PSCR|PRTSCN?|PRT", "PRT"),
    (r"SCROLL ?LOCK|SLCK|SLK", "SLK"),
    (r"NUM ?LOCK|KP NUM ?LOCK|KP NUM|KP NLCK|NLCK|NUM", "NUM"),
    (r"PAUSE(?: ?BREAK)?|BREAK|PAU", "PAU"),
    (r"APPLICATION|MENU|APP", "APP"),
    (r"RETURN2|RET2", "RET2"),
    (r"LOCKING CAPS|LCAPS", "LCAP"),
    (r"LOCKING SCROLL|LSLCK", "LSCR"),
    (r"LOCKING NUM|LNLCK", "LNUM"),
    (r"SYSREQ|ATTENTION", "SYSRQ"),
    (r"K CANCEL", "CANC"),
    (r"CLEAR AGAIN", "CLAG"),
    (r"(?:KP )?CLEAR|CLEAR2", "CLR"),
    (r"CRSEL", "CRSL"),
    (r"PRIOR", "PRIO"),
    (r"SEPARATOR", "SEPR"),
    (r"OPER", "OPER"),
    (r"EXSEL", "EXSL"),
    (r"ALT ERASE", "ERASE"),
    (r"K EDIT", "EDIT"),
    (r"K MENU", "MENU"),
    (r"K SELECT", "SEL"),
    (r"K EXECUTE|K EXEC", "EXEC"),
    (r"K REFRESH", "REFR"),
    (r"K STOP", "STOP"),
    (r"K FORWARD", "FWD"),
    (r"K BACK", "BACK"),
    (r"F\d{1,2}", None),          # None = show as is (F1 ... F24)
]
# hold part of a hold-tap -> symbol or text
HOLDS = [
    (r".*\b(?:SHIFT|SHFT|SFT)\b.*", ("glyph", "g_shift")),
    (r".*\b(?:CTRL|CONTROL)\b.*", ("text", "CTRL")),
    (r".*\b(?:GUI|WIN|WINDOWS|CMD|COMMAND)\b.*", ("text", "GUI")),
    (r".*\bMETA\b.*", ("text", "META")),
    (r".*\bSUPER\b.*", ("text", "SUP")),
    (r".*\b(?:ALT|OPT|OPTION)\b.*", ("text", "ALT")),
    (r".*\bMEH\b.*", ("text", "MEH")),
    (r".*\bHYPER\b.*", ("text", "HYP")),
]

# ---- glyph library: name -> (svg content, bounding box x y w h, visible height in px)
SW = "stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;fill:none"
S2 = "fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round"
BT_LOGO = f'<path d="M1.3 6.3 L11.3 16.3 L6.3 21.3 L6.3 1.3 L11.3 6.3 L1.3 16.3" style="{SW}"/>'
BT_DIGITS = {
    "0": "M5.5 0 C10 0 11 3.5 11 10 C11 16.5 10 20 5.5 20 C1 20 0 16.5 0 10 C0 3.5 1 0 5.5 0 Z",
    "1": "M1 5 L6 0 V20",
    "2": "M0.5 5 C0.5 2 3 0 5.5 0 C8.5 0 10.5 2 10.5 5.5 C10.5 9 7 11.5 0.5 20 H11",
    "3": "M1 3 C2 1 3.5 0 5.5 0 C8.5 0 10.5 2 10.5 5 C10.5 8.5 7.5 10 4.5 10 C8 10 11 11.5 11 15 C11 18.5 8.5 20 5.5 20 C3 20 1.5 19 0.5 17",
    "4": "M8 20 V0 L0.5 14 H11.5",
    "5": "M10 0.5 H2.5 L1.5 9 C3 7.8 4.5 7.3 6 7.3 C9 7.3 11 9.5 11 13.5 C11 17.5 9 20 5.5 20 C3 20 1.3 19 0.5 17",
    "6": "M9.5 2 C8.5 1 7 0 5.5 0 C2.5 0 0.5 4 0.5 10 C0.5 17 2.5 20 5.5 20 C8.5 20 10.5 17.5 10.5 14 C10.5 10.5 8.5 8.5 5.5 8.5 C3 8.5 1.3 10 0.5 12",
    "7": "M0.5 0.5 H11 L4.5 20",
    "8": "M5.5 0 C2.5 0 1 2 1 5 C1 8 3 9.5 5.5 10 C8 9.5 10 8 10 5 C10 2 8.5 0 5.5 0 Z M5.5 10 C2.5 10.5 0.5 12.5 0.5 15 C0.5 18 2.5 20 5.5 20 C8.5 20 10.5 18 10.5 15 C10.5 12.5 8.5 10.5 5.5 10 Z",
    "9": "M1.5 18 C2.5 19 4 20 5.5 20 C8.5 20 10.5 16 10.5 10 C10.5 3 8.5 0 5.5 0 C2.5 0 0.5 2.5 0.5 6 C0.5 9.5 2.5 11.5 5.5 11.5 C8 11.5 9.7 10 10.5 8",
    "X": "M0.5 0 L11 20 M11 0 L0.5 20",
}
GLYPHS = {}
for _d, _p in BT_DIGITS.items():
    GLYPHS[f"g_bt{_d}"] = (f'{BT_LOGO}<g transform="translate(14.6 1.3)"><path d="{_p}" style="{SW}"/></g>',
                           (0, 0, 27.6, 22.6), 17)
_fill = lambda d: f'<path d="{d}" stroke="none"/>'
_line = lambda d: f'<path d="{d}" style="{S2}"/>'
_body = _fill("M2.5 9 H7 L12.5 4 V20 L7 15 H2.5 Z")
_w1 = _line("M16 8.5 A5 5 0 0 1 16 15.5")
_w2 = _line("M18.5 5.5 A9 9 0 0 1 18.5 18.5")
GLYPHS.update({
    "g_up":    (_fill("M12 4 L21 20 H3 Z"), (3, 4, 18, 16), 14),
    "g_down":  (_fill("M12 20 L3 4 H21 Z"), (3, 4, 18, 16), 14),
    "g_left":  (_fill("M4 12 L20 3 V21 Z"), (4, 3, 16, 18), 14),
    "g_right": (_fill("M20 12 L4 3 V21 Z"), (4, 3, 16, 18), 14),
    "g_vol_up": (_body + _w1 + _w2, (1.5, 3, 22, 18), 17),
    "g_vol_dn": (_body + _w1, (1.5, 3, 19, 18), 17),
    "g_mute":   (_body + _line("M16 9 L22 15 M22 9 L16 15"), (1.5, 3, 22, 18), 17),
    "g_del":  ('<circle cx="12" cy="12" r="9" style="fill:none;stroke-width:2"/>' + _line("M8.5 8.5 L15.5 15.5 M15.5 8.5 L8.5 15.5"),
               (2, 2, 20, 20), 20),
    "g_bksp": (_line("M9 5 H21 V19 H9 L2 12 Z") + _line("M12.5 9.5 L17.5 14.5 M17.5 9.5 L12.5 14.5"), (0.5, 3.5, 22, 17), 16),
    "g_shift": (_line("M12 3 L21 12 H16 V20 H8 V12 H3 Z"), (2, 2, 20, 19.5), 17),
    "g_caps":  (_line("M12 2 L20 10 H15.5 V16 H8.5 V10 H4 Z") + _line("M8.5 20.5 H15.5"), (3, 1, 18, 21), 17),
    "g_tab":   (_line("M3 12 H18 M13 7 L18 12 L13 17 M21 5 V19"), (2, 4, 20, 16), 14),
    "g_enter": (_line("M20 5 V13 H6 M10 9 L6 13 L10 17"), (5, 4, 16, 14), 14),
    "g_space": (_line("M3 10 V17 H21 V10"), (2, 9, 20, 9), 10),
    "g_pgup":  (_fill("M12 7 L19 18 H5 Z") + _line("M5 3.5 H19"), (4, 2.5, 16, 15.5), 15),
    "g_pgdn":  (_fill("M12 17 L19 6 H5 Z") + _line("M5 20.5 H19"), (4, 5, 16, 16.5), 15),
    "g_home":  (_line("M18 18 L7 7 M7 15 V7 H15"), (5.5, 5.5, 14, 14), 14),
    "g_end":   (_line("M6 6 L17 17 M17 9 V17 H9"), (5, 5, 13, 13), 14),
    "g_clk_l": (_fill("M11 16 A11 16 0 0 0 0 0 V16 Z"), (0, 0, 11, 16), 14),
    "g_clk_r": (_fill("M0 16 A11 16 0 0 1 11 0 V16 Z"), (0, 0, 11, 16), 14),
    "g_clk_m": (_fill("M3 0 H7 V16 H3 Z M9 0 H13 V16 H9 Z"), (3, 0, 10, 16), 14),
})
from glyph_index import NEW_GLYPHS, INDEX    # proposed glyph index
GLYPHS.update(NEW_GLYPHS)
SYMBOLS += [(p, glyph) for glyph, _, _, patterns, _ in INDEX for p in patterns]

# grid position -> keymap-drawer legend field, css class, and glyph alignment (horizontal, vertical)
FIELD = {7: "tl", 8: "s", 9: "tr", 4: "left", 5: "t", 6: "right", 1: "bl", 2: "h", 3: "br"}
CLS = {7: "tl", 8: "shifted", 9: "tr", 4: "left", 5: "tap", 6: "right", 1: "bl", 2: "hold", 3: "br"}
ALIGN = {7: "lt", 8: "ct", 9: "rt", 4: "lm", 5: "cm", 6: "rm", 1: "lb", 2: "cb", 3: "rb"}

BASE_CSS = """\
rect.key { fill: #000000; stroke: #444444; }
text { fill: #ffffff; }
text.label { fill: #888888; stroke: none; }
text.tap, text.hold, text.shifted { font-size: 19px; font-weight: bold; }
text.tl, text.tr, text.bl, text.br, text.left, text.right { font-size: 21px; font-weight: bold; }
"""


def norm(s):
    return re.sub(r"\s+", " ", str(s).replace("_", " ").upper()).strip()


def split(k):
    """(tap, hold) text of a parsed key; ('', '') for transparent/empty keys."""
    if isinstance(k, dict):
        if k.get("type") == "trans":
            return "", ""
        return str(k.get("t") or k.get("s") or ""), str(k.get("h") or "")
    s = "" if k is None else str(k)
    return ("", "") if s in ("", "▽") else (s, "")


def luminance(color):
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def ink_for(color):
    """Black or white lettering, whichever reads better on this background color."""
    return "#000000" if luminance(color) > 0.4 else "#ffffff"


def glyph_width(name):
    """Visible width (px) of a glyph."""
    _, (x, y, w, h), vis = GLYPHS[name]
    return w * vis / h


def glyph_variant(name, pos):
    """Glyph svg for a grid position: sized for the legend and flush against its corner/edge."""
    inner, (x, y, w, h), vis = GLYPHS[name]
    k = GLYPH_BOX / vis
    W, H = w * k, h * k
    ah, av = ALIGN[pos]
    X = x if ah == "l" else x + w - W if ah == "r" else x + (w - W) / 2
    Y = y if av == "t" else y + h - H if av == "b" else y + (h - H) / 2
    return f'<svg viewBox="{X:.2f} {Y:.2f} {W:.2f} {H:.2f}">{inner}</svg>'


def draw_config(css, used_glyphs):
    return {
        "key_w": KEY, "key_h": KEY, "small_pad": MARGIN,
        "glyph_tap_size": GLYPH_BOX, "glyph_hold_size": GLYPH_BOX, "glyph_shifted_size": GLYPH_BOX,
        "shrink_wide_legends": 0,
        "svg_extra_style": css,
        "glyphs": {f"{g}-{p}": glyph_variant(g, p) for g, p in sorted(used_glyphs)},
    }


def write_view(path, config, layers):
    yaml.safe_dump({"draw_config": config, "layers": layers}, open(path, "w"),
                   allow_unicode=True, sort_keys=False, width=10 ** 6)


MODIFIER_CODES = {
    "CTL": "C", "CTRL": "C", "CONTROL": "C",
    "ALT": "A", "ALTGR": "A", "OPT": "A", "OPTION": "A",
    "SHIFT": "S", "SFT": "S", "SHFT": "S",
    "GUI": "G", "WIN": "G", "WINDOWS": "G", "META": "G", "SUPER": "G",
    "CMD": "G", "COMMAND": "G", "MEH": "ACS", "HYPER": "ACGS",
}
MODIFIER_LABELS = {"AC": "CA", "CS": "CS", "AS": "AS", "ACS": "MEH",
                   "ACG": "CAG", "ACGS": "HYP"}


def modifier_label(text):
    """Only abbreviate pure modifiers. Keep the final key of shortcuts intact."""
    name = norm(text)
    if name in ("ALTGR", "ALT GR", "RIGHT ALT", "RALT"):
        return "AGR"
    codes = set()
    for part in name.split("+"):
        part = part.strip()
        if part not in MODIFIER_CODES:
            part = re.sub(r"^(?:LEFT |RIGHT |L|R)", "", part)
        if part not in MODIFIER_CODES:
            return None
        codes.update(MODIFIER_CODES[part])
    return MODIFIER_LABELS.get("".join(sorted(codes)))


class Resolver:
    """Turns parsed keymap-drawer legends into symbols (svg glyphs) or short text."""

    def __init__(self, layer_names):
        self.low_names = {n.lower(): i for i, n in enumerate(layer_names)}
        self.hidden = Counter()

    def layer_number(self, name):
        return self.low_names.get(str(name).lower())

    def activated_layer(self, k):
        """Number of the layer a binding switches to, whichever way it does it, else None.

        &lt puts the layer name in the hold part; &mo / &tog / &sl / &to put it in the tap part.
        """
        tap, hold = split(k)
        for text in (hold, tap):
            n = self.layer_number(text) if text else None
            if n is not None:
                return n
        return None

    def resolve(self, k, layer):
        """What the tap part of a binding should show: ('glyph', name) / ('text', str) / None."""
        tap, hold = split(k)
        if not tap or tap.lower() in self.low_names:        # empty, or a layer name (&mo / &to)
            return None
        n = norm(tap)

        label = modifier_label(n)
        if label:
            return ("text", label)

        # keymap-drawer formats the built-in ZMK modifier combinations as
        # "Meh+ A" and "Hyper+ A". Keep the modified key visible while shortening
        # only the modifier name; accept the same form for custom Meta/Super maps.
        m = re.fullmatch(r"(MEH|HYPER|SUPER|META)\s*\+\s*(.+)", n)
        if m:
            modifier = {"MEH": "MEH", "HYPER": "HYP", "SUPER": "SUP", "META": "META"}[m.group(1)]
            return ("text", f"{modifier}+{m.group(2)}")

        if n == "BT" and re.fullmatch(r"\d", hold.strip()):
            return ("glyph", f"g_bt{hold.strip()}")
        m = re.fullmatch(r"BT (?:SEL )?(\d)", n)
        if m:
            return ("glyph", f"g_bt{m.group(1)}")
        for pattern, glyph in SYMBOLS:
            if re.fullmatch(pattern, n):
                return ("glyph", glyph)
        for pattern, text in TEXTS:
            if re.fullmatch(pattern, n):
                return ("text", text or tap)

        # ZMK's language and international key families are numbered; retain
        # their number in a compact legend instead of hiding the longer names.
        m = re.fullmatch(r"(?:LANGUAGE|LANG) ?([1-9])", n)
        if m:
            return ("text", f"LANG{m.group(1)}")
        m = re.fullmatch(r"INTERNATIONAL ?([1-9])", n)
        if m:
            return ("text", f"INTL{m.group(1)}")

        if len(tap) == 1 or (not tap.startswith("&") and len(tap) <= 3):
            return ("text", tap)
        self.hidden[(layer, tap)] += 1
        return None

    @staticmethod
    def resolve_hold(hold):
        """Symbol or text for the hold part of a hold-tap (shift, ctrl, ...)."""
        label = modifier_label(hold)
        if label:
            return ("text", label)
        for pattern, legend in HOLDS:
            if re.fullmatch(pattern, norm(hold)):
                return legend
        return None

    def report(self):
        for (layer, text), count in sorted(self.hidden.items()):
            print(f"note: layer {layer} legend '{text}' has no symbol or short form, not shown (x{count})",
                  file=sys.stderr)


def shrink_layout(n_keys, layout_in, layout_out):
    """Draw every 1.5u key in the physical layout as 1u, keeping its bottom edge in place."""
    if not os.path.exists(layout_in):
        return
    layout = json.load(open(layout_in))
    if len(layout) != n_keys:
        print(f"warning: {layout_in} has {len(layout)} keys but the keymap has {n_keys}; layout left unchanged",
              file=sys.stderr)
        return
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


def default_layout():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "corne-layout.json")
