"""Legend card: explains the symbols in your images that are not self-explanatory.

Usage: python legend_card.py legend-card.svg width-from.svg view.yaml [view.yaml ...]

* The card lists only the symbols that are actually drawn in the given views (the generated
  basic-layers.yaml / advanced-layers.yaml), so it follows your mapping every time the images are rebuilt.
* The wording lives in LEGEND in glyph_index.py. Symbols that are not listed there are treated as
  visually obvious and are not explained.
* The card is as wide as width-from.svg (the keymap image); its height depends on the entries.
"""
import re
import sys

import yaml

from glyph_index import LEGEND
from layer_common import GLYPHS

out, width_from, views = sys.argv[1], sys.argv[2], sys.argv[3:]
W = int(re.search(r'<svg width="(\d+)"', open(width_from).read(1000)).group(1))

# ---- which symbols are drawn, and in which color
used = {}
for path in views:
    y = yaml.safe_load(open(path))
    colors = {(int(p), int(n)): c for p, n, c in re.findall(r"use\.\w+\.P(\d)L(\d+) \{ fill: (#[0-9a-fA-F]{6})", y["draw_config"]["svg_extra_style"])}
    for keys in y["layers"].values():
        for k in keys:
            tokens = k.get("type", "").split()
            for value in k.values():
                m = re.fullmatch(r"\$\$(g_\w+?)-(\d)(?:-\d+)?\$\$", str(value))
                if not m:
                    continue
                pos = int(m.group(2))
                layer = next((int(t.split("L")[1]) for t in tokens if t.startswith(f"P{pos}L")), None)
                used.setdefault(m.group(1), colors.get((pos, layer), "#ffffff"))

entries = []
for meaning, glyphs, section, limit in LEGEND:
    present = [g for g in glyphs if g in used]
    if present:
        entries.append((meaning, present[:limit] if limit else present, section))
if not entries:
    print("note: no symbol needs an explanation, no legend card written", file=sys.stderr)
    sys.exit(0)

# ---- layout: sections, entries flow left to right by their real width, then wrap
PAD, ROW, HEAD, GAP, CHAR = 12, 52, 26, 34, 8.4
parts, y, x = [f'<text x="{PAD}" y="26" font-family="monospace" font-size="14" font-weight="bold" fill="#6e7781">Legend:</text>'], 40, PAD
section = None
for meaning, glyphs, sec in entries:
    box = 14 + 36 * len(glyphs)
    width = box + 12 + len(meaning) * CHAR
    if sec != section:                                      # new section: header on its own line
        if x > PAD:
            y += ROW
        section, x = sec, PAD
        parts.append(f'<text x="{PAD}" y="{y + 12}" font-family="monospace" font-size="11" letter-spacing="2" fill="#6e7781">{sec}</text>')
        y += HEAD
    elif x > PAD and x + width > W - PAD:                   # does not fit on this row: wrap
        x, y = PAD, y + ROW
    parts.append(f'<rect x="{x}" y="{y}" width="{box}" height="42" rx="8" fill="#000" stroke="#444" stroke-width="2"/>')
    for i, name in enumerate(glyphs):
        inner, (bx, by, bw, bh), vis = GLYPHS[name]
        s = min(vis * 1.45, 26) / bh if bh >= bw else min(vis * 1.45 * bw / bh, 26) / bw
        cx, cy = x + 7 + 18 + i * 36, y + 21
        parts.append(f'<g transform="translate({cx} {cy}) scale({s:.4f}) translate({-(bx + bw / 2)} {-(by + bh / 2)})" '
                     f'fill="{used[name]}" stroke="{used[name]}">{inner}</g>')
    parts.append(f'<text x="{x + box + 12}" y="{y + 26}" font-family="monospace" font-size="14" font-weight="bold" fill="#111">{meaning}</text>')
    x += width + GAP
y += ROW
H = y + 6
# own background: the card must read the same on light and dark pages (README themes), so it is not transparent
parts.insert(0, f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="#ffffff" stroke="#d0d7de" stroke-width="2"/>')
open(out, "w").write(f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">' + "".join(parts) + "</svg>\n")
print(f"legend card: {len(entries)} entries, {W}x{H}")
