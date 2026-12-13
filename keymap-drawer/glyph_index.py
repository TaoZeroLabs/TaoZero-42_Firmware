"""Glyph index: common hotkey functions that have a sensible picture, drawn as symbols.

To add one: draw it in NEW_GLYPHS, then add a line to INDEX with the legend patterns that should use it.

Each entry: (glyph name, what it stands for, example bindings, regex patterns on the
normalized legend text (upper case, underscores -> spaces), section)
"""
S2 = "fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round"
fill = lambda d: f'<path d="{d}" stroke="none"/>'
line = lambda d: f'<path d="{d}" style="{S2}"/>'
circ = lambda cx, cy, r: f'<circle cx="{cx}" cy="{cy}" r="{r}" style="{S2}"/>'
rot = lambda a, inner: f'<g transform="rotate({a} 12 12)">{inner}</g>'

# ---- scroll wheel: chevron above a small wheel
_scroll_up = line("M8 8.5 L12 4.5 L16 8.5") + fill("M9.5 13 H14.5 V20 H9.5 Z")

# name: (svg content, bbox x y w h, visible height px)
NEW_GLYPHS = {
    # ---- A: functions in your keymap
    "g_mv_up":    (line("M12 5 L20 19 H4 Z"), (3, 4, 18, 16), 14),
    "g_mv_down":  (line("M12 19 L4 5 H20 Z"), (3, 4, 18, 16), 14),
    "g_mv_left":  (line("M5 12 L19 4 V20 Z"), (4, 3, 16, 18), 14),
    "g_mv_right": (line("M19 12 L5 4 V20 Z"), (4, 3, 16, 18), 14),
    "g_scr_up":    (_scroll_up, (7, 3.5, 10, 16.5), 18),
    "g_scr_down":  (rot(180, _scroll_up), (7, 7.5, 10, 16.5), 18),
    "g_scr_left":  (rot(270, _scroll_up), (3.5, 7, 16.5, 10), 11),
    "g_scr_right": (rot(90, _scroll_up), (7.5, 7, 16.5, 10), 11),
    "g_back": (line("M20 12 H5 M11 6 L5 12 L11 18"), (4, 5, 17, 14), 12),
    "g_fwd":  (line("M4 12 H19 M13 6 L19 12 L13 18"), (3, 5, 17, 14), 12),
    "g_zoom_in":  (circ(10, 10, 7) + line("M15.5 15.5 L21 21") + line("M7 10 H13 M10 7 V13"), (2, 2, 20, 20), 17),
    "g_zoom_out": (circ(10, 10, 7) + line("M15.5 15.5 L21 21") + line("M7 10 H13"), (2, 2, 20, 20), 17),
    # ---- B: media
    "g_play":      (fill("M7 4 L20 12 L7 20 Z"), (7, 4, 13, 16), 14),
    "g_pause":     (fill("M7 4 H10.5 V20 H7 Z M13.5 4 H17 V20 H13.5 Z"), (7, 4, 10, 16), 14),
    "g_playpause": (fill("M3 5 L13 12 L3 19 Z M15.5 5 H18 V19 H15.5 Z M20 5 H22.5 V19 H20 Z"), (3, 5, 19.5, 14), 12),
    "g_stop":      (fill("M6 6 H18 V18 H6 Z"), (6, 6, 12, 12), 11),
    "g_next":      (fill("M3 6 L11 12 L3 18 Z M11 6 L19 12 L11 18 Z M20.5 6 H23 V18 H20.5 Z"), (3, 6, 20, 12), 11),
    "g_prev":      (fill("M1 6 H3.5 V18 H1 Z M13 6 L5 12 L13 18 Z M21 6 L13 12 L21 18 Z"), (1, 6, 20, 12), 11),
    "g_ff":        (fill("M3 6 L12 12 L3 18 Z M12 6 L21 12 L12 18 Z"), (3, 6, 18, 12), 11),
    "g_rew":       (fill("M21 6 L12 12 L21 18 Z M12 6 L3 12 L12 18 Z"), (3, 6, 18, 12), 11),
    "g_eject":     (fill("M12 5 L20 14 H4 Z M4 17 H20 V20 H4 Z"), (4, 5, 16, 15), 14),
    # ---- B: display and power
    "g_bright_up": (circ(12, 12, 4) + line("M12 2 V5 M12 19 V22 M2 12 H5 M19 12 H22 M5 5 L7 7 M17 17 L19 19 M5 19 L7 17 M17 7 L19 5"), (1, 1, 22, 22), 18),
    "g_bright_dn": (circ(12, 12, 3.2) + line("M12 5 V6.5 M12 17.5 V19 M5 12 H6.5 M17.5 12 H19 M7 7 L8 8 M16 16 L17 17 M7 17 L8 16 M16 8 L17 7"), (4, 4, 16, 16), 13),
    "g_sleep":     (line("M19 14.5 A8 8 0 1 1 9.5 5 A6.5 6.5 0 0 0 19 14.5 Z"), (3, 3, 17, 17), 15),
    "g_power":     (line("M12 3 V12 M7 6.5 A8 8 0 1 0 17 6.5"), (3, 2, 18, 20), 16),
    "g_lock":      (line("M5 11 H19 V21 H5 Z") + line("M8 11 V7 A4 4 0 0 1 16 7 V11"), (4, 2, 16, 20), 16),
    # ---- B: editing
    "g_copy":  (line("M9 9 H20 V20 H9 Z") + line("M4 15 V4 H15 V9"), (3, 3, 18, 18), 15),
    "g_cut":   (circ(6, 18, 3) + circ(18, 18, 3) + line("M8 16 L19 4 M16 16 L5 4"), (2, 3, 20, 18), 15),
    "g_paste": (line("M6 5 H18 V21 H6 Z") + line("M9 3 H15 V6 H9 Z"), (5, 2, 14, 20), 16),
    "g_undo":  (line("M8 5 L4 9 L8 13") + line("M4 9 H14 A5.5 5.5 0 0 1 14 20 H9"), (3, 4, 18, 17), 14),
    "g_redo":  (line("M16 5 L20 9 L16 13") + line("M20 9 H10 A5.5 5.5 0 0 0 10 20 H15"), (3, 4, 18, 17), 14),
    "g_refresh": (line("M19 12 A7 7 0 1 1 16.4 6.6") + line("M19.5 3.5 V7.5 H15.5"), (4, 3, 16, 18), 15),
    "g_save":  (line("M4 4 H17 L20 7 V20 H4 Z") + line("M8 4 V9 H15 V4") + line("M7 20 V14 H17 V20"), (3, 3, 18, 18), 15),
    "g_print": (line("M7 8 V3 H17 V8") + line("M7 17 H4 V8 H20 V17 H17") + line("M7 14 H17 V21 H7 Z"), (3, 2, 18, 20), 16),
    "g_find":  (circ(10, 10, 7) + line("M15.5 15.5 L21 21"), (2, 2, 20, 20), 17),
    "g_close": (line("M6 6 L18 18 M18 6 L6 18"), (5, 5, 14, 14), 12),
    "g_add":   (line("M12 5 V19 M5 12 H19"), (4, 4, 16, 16), 13),
    # ---- B: windows, browser, system
    "g_maximize":   (line("M5 5 H19 V19 H5 Z"), (4, 4, 16, 16), 13),
    "g_minimize":   (fill("M4 16 H20 V20 H4 Z"), (4, 16, 16, 4), 3.3),
    "g_snap_left":  (line("M4 4 H20 V20 H4 Z") + fill("M4 4 H12 V20 H4 Z"), (3, 3, 18, 18), 15),
    "g_snap_right": (line("M4 4 H20 V20 H4 Z") + fill("M12 4 H20 V20 H12 Z"), (3, 3, 18, 18), 15),
    "g_desktop":    (line("M3 5 H21 V16 H3 Z") + line("M9 20 H15 M12 16 V20"), (2, 4, 20, 17), 15),
    "g_bookmark":   (line("M12 3 L14.9 9 L21.5 9.8 L16.6 14.3 L17.9 20.8 L12 17.6 L6.1 20.8 L7.4 14.3 L2.5 9.8 L9.1 9 Z"), (2, 2, 20, 20), 17),
    "g_house":      (line("M3 12 L12 4 L21 12") + line("M6 10.5 V20 H18 V10.5"), (2, 3, 20, 18), 15),
    "g_menu":       (line("M5 7 H19 M5 12 H19 M5 17 H19"), (4, 6, 16, 12), 10),
    "g_capture":    (f'<path d="M4 6 H20 V18 H4 Z" style="{S2};stroke-dasharray:3.2 2.6"/>', (3, 5, 18, 14), 12),
}

# (glyph, meaning, example bindings, regex patterns, section)
A, B = "In your keymap", "Other common functions"
INDEX = [
    ("g_mv_up", "mouse pointer up", "&mmv MOVE_UP", [r"&MMV MOVE UP"], A),
    ("g_mv_down", "mouse pointer down", "&mmv MOVE_DOWN", [r"&MMV MOVE DOWN"], A),
    ("g_mv_left", "mouse pointer left", "&mmv MOVE_LEFT", [r"&MMV MOVE LEFT"], A),
    ("g_mv_right", "mouse pointer right", "&mmv MOVE_RIGHT", [r"&MMV MOVE RIGHT"], A),
    ("g_scr_up", "scroll wheel up", "&msc SCRL_UP", [r"&MSC SCRL UP"], A),
    ("g_scr_down", "scroll wheel down", "&msc SCRL_DOWN", [r"&MSC SCRL DOWN"], A),
    ("g_scr_left", "scroll left", "&msc SCRL_LEFT", [r"&MSC SCRL LEFT"], A),
    ("g_scr_right", "scroll right", "&msc SCRL_RIGHT", [r"&MSC SCRL RIGHT"], A),
    ("g_back", "back (mouse button 4)", "&mkp MB4, Alt+Left, C_AC_BACK", [r"&MKP MB4", r"AC BACK", r"ALT\+LEFT"], A),
    ("g_fwd", "forward (mouse button 5)", "&mkp MB5, Alt+Right, C_AC_FORWARD", [r"&MKP MB5", r"AC FORWARD", r"ALT\+RIGHT"], A),
    ("g_zoom_in", "zoom in", "Ctrl++, C_AC_ZOOM_IN", [r"(?:CTL|CTRL)\+\+", r"(?:CTL|CTRL)\+PLUS", r"AC ZOOM IN"], A),
    ("g_zoom_out", "zoom out", "Ctrl+-, C_AC_ZOOM_OUT", [r"(?:CTL|CTRL)\+-", r"(?:CTL|CTRL)\+MINUS", r"AC ZOOM OUT"], A),
    ("g_play", "play", "C_PLAY", [r"PLAY"], B),
    ("g_pause", "pause", "C_PAUSE", [r"PAUSE"], B),
    ("g_playpause", "play / pause", "C_PLAY_PAUSE", [r"PLAY PAUSE"], B),
    ("g_stop", "stop", "C_STOP", [r"STOP"], B),
    ("g_next", "next track", "C_NEXT", [r"NEXT", r"NEXT TRACK"], B),
    ("g_prev", "previous track", "C_PREVIOUS", [r"PREVIOUS", r"PREV", r"PREVIOUS TRACK"], B),
    ("g_ff", "fast forward", "C_FAST_FORWARD", [r"FAST FORWARD"], B),
    ("g_rew", "rewind", "C_REWIND", [r"REWIND"], B),
    ("g_eject", "eject", "C_EJECT", [r"EJECT"], B),
    ("g_bright_up", "brightness up", "C_BRI_UP", [r"BRI UP", r"BRIGHTNESS UP", r"BRI INC"], B),
    ("g_bright_dn", "brightness down", "C_BRI_DN", [r"BRI DN", r"BRI DOWN", r"BRIGHTNESS DOWN", r"BRI DEC"], B),
    ("g_sleep", "sleep", "C_SLEEP", [r"SLEEP"], B),
    ("g_power", "power", "C_POWER", [r"POWER"], B),
    ("g_lock", "lock the PC", "Win+L, C_AL_LOCK", [r"AL LOCK", r"GUI\+L"], B),
    ("g_copy", "copy", "Ctrl+C", [r"(?:CTL|CTRL)\+C"], B),
    ("g_cut", "cut", "Ctrl+X", [r"(?:CTL|CTRL)\+X"], B),
    ("g_paste", "paste", "Ctrl+V", [r"(?:CTL|CTRL)\+V"], B),
    ("g_undo", "undo", "Ctrl+Z", [r"(?:CTL|CTRL)\+Z"], B),
    ("g_redo", "redo", "Ctrl+Y, Ctrl+Shift+Z", [r"(?:CTL|CTRL)\+Y", r"(?:CTL|CTRL)\+(?:SFT|SHIFT)\+Z", r"(?:SFT|SHIFT)\+(?:CTL|CTRL)\+Z"], B),
    ("g_save", "save", "Ctrl+S, C_AC_SAVE", [r"(?:CTL|CTRL)\+S", r"AC SAVE"], B),
    ("g_print", "print", "Ctrl+P, C_AC_PRINT", [r"(?:CTL|CTRL)\+P", r"AC PRINT"], B),
    ("g_find", "find / search", "Ctrl+F, C_AC_SEARCH", [r"(?:CTL|CTRL)\+F", r"AC SEARCH"], B),
    ("g_refresh", "refresh / reload", "Ctrl+R, C_AC_REFRESH", [r"(?:CTL|CTRL)\+R", r"AC REFRESH"], B),
    ("g_close", "close", "Alt+F4, Ctrl+W, C_AC_CLOSE", [r"ALT\+F4", r"(?:CTL|CTRL)\+W", r"AC CLOSE"], B),
    ("g_add", "new / add", "Ctrl+T, Ctrl+N", [r"(?:CTL|CTRL)\+T", r"(?:CTL|CTRL)\+N"], B),
    ("g_maximize", "maximize window", "Win+Up", [r"GUI\+UP(?: ARROW)?"], B),
    ("g_minimize", "minimize window", "Win+Down", [r"GUI\+DOWN(?: ARROW)?"], B),
    ("g_snap_left", "snap window left", "Win+Left", [r"GUI\+LEFT(?: ARROW)?"], B),
    ("g_snap_right", "snap window right", "Win+Right", [r"GUI\+RIGHT(?: ARROW)?"], B),
    ("g_desktop", "show desktop", "Win+D", [r"GUI\+D"], B),
    ("g_bookmark", "bookmark", "Ctrl+D, C_AC_BOOKMARKS", [r"(?:CTL|CTRL)\+D", r"AC BOOKMARKS"], B),
    ("g_house", "home page", "Alt+Home, C_AC_HOME", [r"ALT\+HOME", r"AC HOME"], B),
    ("g_menu", "context menu key", "K_APPLICATION", [r"APPLICATION", r"MENU"], B),
    ("g_capture", "screenshot", "PrintScreen", [r"PRINTSCREEN", r"PRINT SCREEN", r"PSCRN"], B),
]


# ---- legend card: plain-text meaning of the symbols that are NOT self-explanatory.
# (meaning, glyphs it covers, section, max glyphs to draw). Words follow the label rules: what it does,
# what it affects, then a direction; the forward version of a back/forward pair says FORWARD.
# Variations are drawn in the order listed: numbered ones (bluetooth profiles, mouse buttons 4 and 5) ascend.
# Glyphs that are not listed here (arrows, volume, zoom, tab, enter, space, backspace, shift ...) are
# treated as visually obvious and are not explained.
LEGEND = [
    ("CLICK MOUSE", ["g_clk_r", "g_clk_m", "g_clk_l"], "MOUSE", None),     # right, middle, left (the order on the keys)
    ("MOVE MOUSE POINTER", ["g_mv_up", "g_mv_down", "g_mv_left", "g_mv_right"], "MOUSE", None),
    ("SCROLL MOUSE WHEEL", ["g_scr_up", "g_scr_down", "g_scr_left", "g_scr_right"], "MOUSE", None),
    ("GO BACK / FORWARD", ["g_back", "g_fwd"], "MOUSE", None),
    ("MOVE PAGE", ["g_pgup", "g_pgdn"], "KEYS", None),
    ("GO LINE START / END", ["g_home", "g_end"], "KEYS", None),
    ("DELETE FORWARD", ["g_del", "g_del_w"], "KEYS", 1),
    ("SELECT BLUETOOTH PROFILE", [f"g_bt{n}" for n in range(10)], "KEYS", None),
    ("CLEAR BLUETOOTH PROFILE", ["g_btX"], "KEYS", None),
]
