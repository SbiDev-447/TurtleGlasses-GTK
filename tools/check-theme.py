#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check-theme.py - Validation harness for the TurtleGlasses-GTK GTK3 theme.

Extracts tokens from both token layers (base and dark, with transitive alias
resolution), probes gtk.css and gtk-dark.css for parse errors and missing
@imports, bans literal colors outside the token layers, renders an offscreen
widget gallery per variant and probes pixels (frozen anchors, 1-device-pixel
borders, exact token colors, chrome regression guard, classic scrollbar with no
steppers, light switch knob on the dark track), and computes WCAG 2.1 contrast
from the tokens. Report strings are neutral professional Spanish; identifiers,
function names and docstrings are English.
"""

import os
import re
import shutil
import sys
import tempfile

THEME_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GTK_3_0 = os.path.join(THEME_ROOT, "gtk-3.0")
TOKENS_PATH = os.path.join(GTK_3_0, "parts", "00-tokens.css")
ENTRY_CSS = os.path.join(GTK_3_0, "gtk.css")
EXPECTED_IMPORTS = ["parts/%02d-%s.css" % (i, n) for i, n in enumerate(
    ("tokens", "base", "chrome", "controls", "views", "menus", "scroll", "feedback"))]
# Dark variant: a second entrypoint reusing the same structural partials, with
# its own token layer and a small structural override layer.
DARK_TOKENS_PATH = os.path.join(GTK_3_0, "parts-dark", "00-tokens-dark.css")
DARK_OVERRIDES_PATH = os.path.join(GTK_3_0, "parts-dark", "10-overrides-dark.css")
DARK_ENTRY_CSS = os.path.join(GTK_3_0, "gtk-dark.css")
# Selectable dark theme: a sibling folder exposing the dark chain under its own
# name, so theme pickers (XFCE, LXDE) can choose it on desktops without a
# dark-mode switch.
DARK_THEME_NAME = "TurtleGlasses-GTK-Dark"
DARK_THEME_DIR = os.path.join(THEME_ROOT, DARK_THEME_NAME)
DARK_THEME_INDEX = os.path.join(DARK_THEME_DIR, "index.theme")
DARK_THEME_CSS = os.path.join(DARK_THEME_DIR, "gtk-3.0", "gtk.css")
DARK_EXPECTED_IMPORTS = (
    ["parts/00-tokens.css", "parts-dark/00-tokens-dark.css"]
    + ["parts/%02d-%s.css" % (i, n) for i, n in enumerate(
        ("base", "chrome", "controls", "views", "menus", "scroll", "feedback"), start=1)]
    + ["parts-dark/10-overrides-dark.css"]
)
TOKEN_LAYER_FILES = {os.path.normpath(TOKENS_PATH), os.path.normpath(DARK_TOKENS_PATH)}
DARK_EXTRA_CONTRAST = [
    ("contrast-focus", "tk_link", "tk_bg", 3.0, False),
    ("contrast-knob", "tk_fg", "tk_accent", 4.5, False),
    ("contrast-fg-chrome", "tk_fg", "tk_chrome", 4.5, False),
]
FROZEN_BEIGE = (0xF0, 0xE9, 0xD2)          # signed anchor of the theme
OLD_MUDDY_SELECTION = (0x8A, 0x7F, 0x6A)   # old selection color, banned in chrome

COLOR_LITERAL_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|\brgb(?:a)?\s*\(")
DEFINE_COLOR_RE = re.compile(r"@define-color\s+([A-Za-z_][A-Za-z0-9_-]*)\s+([^;]+);")
RGBA_RE = re.compile(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([0-9.]+)\s*\)")
RGB_RE = re.compile(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)")
IMPORT_RE = re.compile(r"@import\s+(?:url\(\s*)?(?:\"([^\"]+)\"|'([^']+)'|([^)\s;]+))", re.IGNORECASE)
CSS_RULE_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
# (check_id, fg token, bg token, minimum ratio, informational)
CONTRAST_RULES = [
    ("contrast-fg-bg", "tk_fg", "tk_bg", 4.5, False),
    ("contrast-fg-ivory", "tk_fg", "tk_ivory", 4.5, False),
    ("contrast-on-accent", "tk_on_accent", "tk_accent", 4.5, False),
    ("contrast-secondary-bg", "tk_fg_secondary", "tk_bg", 4.5, False),
    ("contrast-secondary-ivory", "tk_fg_secondary", "tk_ivory", 4.5, False),
    ("contrast-warning-bg", "tk_warning_text", "tk_bg", 4.5, False),
    ("contrast-muted-bg", "tk_fg_muted", "tk_bg", 3.0, False),
    ("contrast-disabled-bg", "tk_fg_disabled", "tk_bg", 2.5, True),
]
CSS_CONTRAST_RULES = [
    ("subtitle-chrome", "parts/02-chrome.css", "headerbar .subtitle",
     "tk_fg_secondary", "parts/02-chrome.css", "headerbar", "tk_chrome", 4.5),
    ("subtitle-chrome-backdrop", "parts/02-chrome.css",
     "headerbar .subtitle:backdrop", "tk_fg_secondary",
     "parts/02-chrome.css", "headerbar:backdrop", "tk_chrome_backdrop", 4.5),
    ("tab-chrome", "parts/02-chrome.css", "notebook tab",
     "tk_fg_secondary", "parts/02-chrome.css", "notebook tab", "tk_chrome", 4.5),
    ("tab-chrome-backdrop", "parts/02-chrome.css", "notebook tab:backdrop",
     "tk_fg_secondary", "parts/02-chrome.css", "notebook tab:backdrop",
     "tk_chrome_backdrop", 4.5),
    ("tab-checked-backdrop", "parts/02-chrome.css",
     "notebook tab:checked:backdrop", "tk_fg_secondary",
     "parts/02-chrome.css", "notebook tab:checked:backdrop",
     "tk_bg_backdrop", 4.5),
    ("menu-accelerator", "parts/05-menus.css",
     "menu menuitem label.accelerator", "tk_fg_secondary",
     "parts/05-menus.css", ".menu", "tk_ivory", 4.5),
    ("menu-accelerator-backdrop", "parts/05-menus.css",
     "menu menuitem label.accelerator", "tk_fg_secondary",
     "parts/05-menus.css", ".menu:backdrop", "tk_bg_backdrop", 4.5),
    ("warning-ivory", "parts/07-feedback.css", "infobar.warning label",
     "tk_warning_text", "parts/07-feedback.css", "infobar", "tk_ivory", 4.5),
    ("warning-ivory-backdrop", "parts/07-feedback.css",
     "infobar.warning label", "tk_warning_text",
     "parts/07-feedback.css", "infobar:backdrop", "tk_ivory_backdrop", 4.5),
]
LIGHT_CALENDAR_CONTRAST_RULES = [
    ("calendar-highlight-backdrop", "parts/07-feedback.css",
     "calendar.highlight:backdrop", "tk_fg_backdrop",
     "parts/07-feedback.css", "calendar:backdrop", "tk_ivory_backdrop", 4.5),
]
DARK_CALENDAR_CONTRAST_RULES = [
    ("calendar-highlight-backdrop", "parts-dark/10-overrides-dark.css",
     "calendar.highlight:backdrop", "tk_fg_backdrop",
     "parts/07-feedback.css", "calendar:backdrop", "tk_ivory_backdrop", 4.5),
]
DARK_TOOLBAR_DISABLED_OPACITY = "0.95"
DARK_TOOLBAR_STATE_RULES = [
    ("normal", "toolbar button.flat", "tk_toolbar_button", "tk_fg",
     "tk_accent", "1px", "3px", None, "tk_chrome", "toolbar"),
    ("hover", "toolbar button.flat:hover",
     "tk_toolbar_button_hover", "tk_fg", "tk_on_accent",
     "1px", "3px", None, "tk_chrome", "toolbar"),
    ("active", "toolbar button.flat:active",
     "tk_toolbar_button_active", "tk_fg", "tk_on_accent",
     "2px", "2px", None, "tk_chrome", "toolbar"),
    ("checked", "toolbar button.flat:checked",
     "tk_toolbar_button_active", "tk_fg", "tk_on_accent",
     "2px", "2px", None, "tk_chrome", "toolbar"),
    ("active-backdrop", "toolbar button.flat:active:backdrop",
     "tk_toolbar_button_active", "tk_on_accent", "tk_on_accent",
     "2px", "2px", None, "tk_chrome_backdrop", "toolbar:backdrop"),
    ("checked-backdrop", "toolbar button.flat:checked:backdrop",
     "tk_toolbar_button_active", "tk_on_accent", "tk_on_accent",
     "2px", "2px", None, "tk_chrome_backdrop", "toolbar:backdrop"),
    ("backdrop", "toolbar button.flat:backdrop",
     "tk_toolbar_button", "tk_on_accent", "tk_border_backdrop",
     "1px", "3px", None,
     "tk_chrome_backdrop", "toolbar:backdrop"),
    ("disabled", "toolbar button.flat:disabled",
     "tk_toolbar_button_hover", "tk_on_accent", "tk_border_backdrop",
     "1px", "3px", DARK_TOOLBAR_DISABLED_OPACITY,
     "tk_chrome", "toolbar"),
    ("disabled-backdrop", "toolbar button.flat:disabled:backdrop",
      "tk_toolbar_button_hover", "tk_on_accent", "tk_border_backdrop",
      "1px", "3px", DARK_TOOLBAR_DISABLED_OPACITY,
      "tk_chrome_backdrop", "toolbar:backdrop"),
    ("disabled-checked-backdrop",
     "toolbar button.flat:disabled:checked:backdrop",
     "tk_toolbar_button_hover", "tk_on_accent", "tk_border_backdrop",
     "1px", "3px", DARK_TOOLBAR_DISABLED_OPACITY,
     "tk_chrome_backdrop", "toolbar:backdrop"),
]
DARK_TOOLBAR_FIXED_GLYPHS = [
    ("dark", (0x28, 0x28, 0x28)),
    ("light", (0xEB, 0xDB, 0xB2)),
]
TOKEN_LAYER_MSG = "capa de tokens ausente (no existe gtk-3.0/parts/00-tokens.css)"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
try:
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import Gtk, Gdk, GdkPixbuf
    GTK_OK = True
except Exception:
    GTK_OK = False


class Report(object):
    def __init__(self):
        self.checks = []  # (check_id, ok, detail, informational)

    def add(self, check_id, ok, detail, informational=False):
        self.checks.append((check_id, bool(ok), detail, informational))

    def emit(self):
        width = max(len(c[0]) for c in self.checks) + 2
        for cid, ok, detail, info in self.checks:
            status = "PASS" if ok else "FAIL"
            tag = "  [informativo]" if info else ""
            sys.stdout.write("%s  %-*s  %s%s\n" % (status, width, cid, detail, tag))
        gated = [c for c in self.checks if not c[3]]
        passed = sum(1 for c in gated if c[1])
        failed = len(gated) - passed
        sys.stdout.write("%d passed, %d failed\n" % (passed, failed))
        return 0 if failed == 0 else 1


def hex_to_rgba(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        return (int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16), 255)
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    if len(h) == 8:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16))
    return None


def _resolve_value(value, raws, memo):
    if value.startswith("#"):
        return hex_to_rgba(value)
    m = RGBA_RE.match(value) or RGB_RE.match(value)
    if m:
        rgb = tuple(int(m.group(i)) for i in (1, 2, 3))
        alpha = int(round(float(m.group(4)) * 255)) if m.lastindex == 4 else 255
        return rgb + (alpha,)
    if value.startswith("@"):
        target = value[1:]
        if target in memo:
            return memo[target]
        if target not in raws:
            memo[target] = None
            return None
        memo[target] = None  # cycle guard
        result = _resolve_value(raws[target], raws, memo)
        memo[target] = result
        return result
    return None


def extract_tokens(path=TOKENS_PATH):
    if not os.path.exists(path):
        return None, 0, 0
    raws = {}
    aliases = 0
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            m = DEFINE_COLOR_RE.search(line)
            if m:
                value = re.sub(r"/\*.*", "", m.group(2)).strip()
                raws[m.group(1)] = value
                aliases += value.startswith("@")
    return {name: _resolve_value(raws[name], raws, {}) for name in raws}, len(raws), aliases


def probe_css_parse(report, entry=ENTRY_CSS, check_id="parse-gtk-css",
                    label="gtk-3.0/gtk.css"):
    if not GTK_OK:
        report.add(check_id, False, "módulo gi/Gtk no disponible")
        return
    if not os.path.exists(entry):
        report.add(check_id, False, "no existe %s" % label)
        return
    errors = []
    provider = Gtk.CssProvider()
    provider.connect("parsing-error",
                     lambda _p, section, error: errors.append((section, error.message)))
    try:
        provider.load_from_path(entry)
    except Exception as exc:
        report.add(check_id, False, "no se pudo cargar %s: %s" % (label, exc))
        return
    if not errors:
        report.add(check_id, True, "0 errores de parseo en %s" % label)
        return
    detail = []
    for section, message in errors:
        f = section.get_file()
        path = f.get_path() if f is not None else None
        rel = os.path.relpath(path, THEME_ROOT) if path else "?"
        detail.append("%s:%d: %s" % (rel, section.get_start_line() + 1, message))
    report.add(check_id, False, "; ".join(detail))


def check_imports(report):
    targets = set()
    if os.path.exists(ENTRY_CSS):
        with open(ENTRY_CSS, encoding="utf-8") as handle:
            for line in handle:
                if "@import" not in line.lower():
                    continue
                for m in IMPORT_RE.finditer(line):
                    target = m.group(1) or m.group(2) or m.group(3)
                    if target:
                        targets.add(target.strip())
    missing = os.path.exists(ENTRY_CSS)
    for partial in EXPECTED_IMPORTS:
        check_id = "import-" + partial[6:-4]
        if any(t == partial or t.endswith(partial) for t in targets):
            report.add(check_id, True, "@import %s presente" % partial)
        elif missing:
            report.add(check_id, False, "falta @import de %s en gtk.css" % partial)
        else:
            report.add(check_id, False, "no existe gtk-3.0/gtk.css")


def check_stray_colors(report):
    if not os.path.isdir(GTK_3_0):
        report.add("stray-hex", False, "no existe el directorio gtk-3.0")
        return
    hits = []
    for root, _dirs, files in os.walk(GTK_3_0):
        for filename in sorted(files):
            if not filename.endswith(".css") or filename.endswith(".orig"):
                continue
            full = os.path.join(root, filename)
            if os.path.normpath(full) in TOKEN_LAYER_FILES:
                continue
            with open(full, encoding="utf-8") as handle:
                hits += ["%s:%d: %s" % (os.path.relpath(full, THEME_ROOT), n, m.group(0))
                         for n, line in enumerate(handle, 1)
                         for m in COLOR_LITERAL_RE.finditer(line)]
    if hits:
        for hit in hits:
            report.add("stray-hex", False,
                       "literal de color fuera de las capas de tokens: %s" % hit)
    else:
        report.add("stray-hex", True,
                   "sin literales de color fuera de las capas de tokens")


def render_gallery():
    try:
        Gtk.Settings.get_default().set_property("gtk-theme-name", "TurtleGlasses-GTK")
        win = Gtk.OffscreenWindow()
        win.set_size_request(460, 760)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_margin_top(6); box.set_margin_bottom(6)
        box.set_margin_start(6); box.set_margin_end(6)
        win.add(box)
        add = lambda w, e=False, f=False: box.pack_start(w, e, f, 0)
        hb = Gtk.HeaderBar(); hb.set_title("TurtleGlasses"); hb.set_show_close_button(False)
        cb = Gtk.Button.new_from_icon_name("window-close-symbolic", Gtk.IconSize.BUTTON)
        cb.get_style_context().add_class("titlebutton"); hb.pack_end(cb); add(hb)

        plain = Gtk.Button(label="Botón"); add(plain)
        sug = Gtk.Button(label="Sugerido")
        sug.get_style_context().add_class("suggested-action"); add(sug)

        entry = Gtk.Entry(); entry.set_text("texto seleccionado"); entry.select_region(0, 8); add(entry)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        chk = Gtk.CheckButton(label="Opción"); chk.set_active(True); row.pack_start(chk, False, False, 0)
        sw = Gtk.Switch(); sw.set_active(True); row.pack_start(sw, False, False, 0)
        add(row)

        row2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        row2.pack_start(Gtk.SpinButton(adjustment=Gtk.Adjustment(
            value=5, lower=0, upper=10, step_increment=1, page_increment=1, page_size=0)), False, False, 0)
        pb = Gtk.ProgressBar(); pb.set_fraction(0.62); row2.pack_start(pb, True, True, 0)
        add(row2)

        lb = Gtk.LevelBar(); lb.set_min_value(0.0); lb.set_max_value(1.0); lb.set_value(0.62); add(lb)

        store = Gtk.ListStore(str, str)
        for r in (("alpha", "uno"), ("beta", "dos"), ("gamma", "tres")):
            store.append(r)
        tv = Gtk.TreeView(model=store)
        for i, t in enumerate(("Columna A", "Columna B")):
            tv.append_column(Gtk.TreeViewColumn(t, Gtk.CellRendererText(), text=i))
        tv.set_size_request(260, 80)
        tv.get_selection().select_path(Gtk.TreePath.new_from_string("1"))
        add(tv)

        nb = Gtk.Notebook()
        for t in ("Pestaña A", "Pestaña B"):
            nb.append_page(Gtk.Label(label=t), Gtk.Label(label=t))
        add(nb)

        sc = Gtk.ScrolledWindow(); sc.set_size_request(260, 56)
        txt = Gtk.TextView(); txt.get_buffer().set_text("línea uno\nlínea dos\nlínea tres")
        sc.add(txt); add(sc)

        combo = Gtk.ComboBoxText()
        for item in ("ítem uno", "ítem dos", "ítem tres"):
            combo.append_text(item)
        combo.set_active(0); add(combo)

        sca = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL,
                        adjustment=Gtk.Adjustment(value=50, lower=0, upper=100,
                                                  step_increment=1, page_increment=5, page_size=0))
        sca.set_size_request(260, -1); add(sca)

        win.set_focus(entry); win.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        return win.get_pixbuf(), win, plain, None
    except Exception as exc:  # degrade gracefully, never emit a traceback
        return None, None, None, str(exc)


def render_scrollbar_probe():
    """Renderiza el probe de steppers: barra clasica sobre un TextView largo.

    Desactiva overlay scrolling para forzar la barra clasica (con steppers)
    y devuelve el pixbuf, la ventana y el GtkScrollbar vertical. English:
    render a classic (non-overlay) vertical scrollbar over a tall TextView.
    """
    try:
        Gtk.Settings.get_default().set_property("gtk-theme-name", "TurtleGlasses-GTK")
        win = Gtk.OffscreenWindow()
        win.set_size_request(300, 200)
        sw = Gtk.ScrolledWindow()
        sw.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.ALWAYS)
        sw.set_overlay_scrolling(False)
        txt = Gtk.TextView()
        buf = txt.get_buffer()
        buf.set_text("\n".join("línea %d" % i for i in range(1, 201)))
        sw.add(txt)
        win.add(sw)
        win.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        return win.get_pixbuf(), win, sw.get_vscrollbar(), None
    except Exception as exc:  # degrade gracefully, never emit a traceback
        return None, None, None, str(exc)


def pixel_at(pixbuf, x, y):
    if pixbuf is None or x < 0 or y < 0 or x >= pixbuf.get_width() or y >= pixbuf.get_height():
        return None
    data = pixbuf.get_pixels()
    offset = y * pixbuf.get_rowstride() + x * pixbuf.get_n_channels()
    return (data[offset], data[offset + 1], data[offset + 2])


def count_color_pixels(pixbuf, rgb, x_start=0, y_start=0, x_end=None, y_end=None):
    """Cuenta los pixel exactamente iguales a rgb dentro del rectangulo dado.

    Los limites son inclusivos-exclusivos ([x_start, x_end) x [y_start, y_end)).
    Con x_end/y_end en None se recorre toda la imagen. English: count exact
    color matches inside a rectangle of the pixbuf.
    """
    if pixbuf is None:
        return 0
    width = pixbuf.get_width()
    height = pixbuf.get_height()
    x_end = width if x_end is None else min(x_end, width)
    y_end = height if y_end is None else min(y_end, height)
    x_start, y_start = max(0, x_start), max(0, y_start)
    if x_start >= x_end or y_start >= y_end:
        return 0
    data = pixbuf.get_pixels()
    stride = pixbuf.get_rowstride()
    channels = pixbuf.get_n_channels()
    total = 0
    for y in range(y_start, y_end):
        base = y * stride
        for x in range(x_start, x_end):
            offset = base + x * channels
            if (data[offset], data[offset + 1], data[offset + 2]) == rgb:
                total += 1
    return total


def first_color_hit(pixbuf, rgb, y_start=0, y_end=None):
    if pixbuf is None:
        return None
    width = pixbuf.get_width()
    height = pixbuf.get_height()
    y_end = height if y_end is None else min(y_end, height)
    data = pixbuf.get_pixels()
    stride = pixbuf.get_rowstride()
    channels = pixbuf.get_n_channels()
    pattern = bytes(rgb) if channels == 3 else bytes(rgb + (255,))
    for y in range(max(0, y_start), max(0, y_end)):
        index = data[y * stride:y * stride + width * channels].find(pattern)
        if index != -1:
            return (y, index // channels)
    return None


def hex_str(rgb):
    return "#%02X%02X%02X" % (rgb[0], rgb[1], rgb[2])


def require_rgb(tokens, name):
    if tokens is None:
        return None, TOKEN_LAYER_MSG
    if name not in tokens:
        return None, "token `%s` no definido en la capa de tokens" % name
    if tokens[name] is None:
        return None, "token `%s` sin valor de color resoluble" % name
    return tokens[name][:3], None


def check_render(report, pixbuf, error):
    if pixbuf is None:
        report.add("render-gallery", False, "no se pudo renderizar la galería: %s" % error)
    else:
        report.add("render-gallery", True, "galería %dx%d, %d canales, stride %d" % (
            pixbuf.get_width(), pixbuf.get_height(),
            pixbuf.get_n_channels(), pixbuf.get_rowstride()))


def check_frozen_beige(report, pixbuf):
    if pixbuf is None:
        report.add("frozen-beige", False, "renderizado no disponible")
        return
    observed = pixel_at(pixbuf, 2, 2)
    if observed is not None and observed == FROZEN_BEIGE:
        report.add("frozen-beige", True, "px(2,2)=%s (ancla firmada)" % hex_str(observed))
    else:
        report.add("frozen-beige", False, "px(2,2)=%s, se esperaba %s" % (
            hex_str(observed) if observed else "fuera de rango", hex_str(FROZEN_BEIGE)))


def check_button_border(report, tokens, pixbuf, win, button, check_id="button-border"):
    needed = {}
    for name in ("tk_border", "tk_button", "tk_bg"):
        rgb, reason = require_rgb(tokens, name)
        if rgb is None:
            report.add(check_id, False, "no se pudo verificar el borde: %s" % reason)
            return
        needed[name] = rgb
    if pixbuf is None:
        report.add(check_id, False, "renderizado no disponible")
        return
    pos = button.translate_coordinates(win, 0, 0)
    if pos is None:
        report.add(check_id, False, "no se pudo ubicar el botón en la ventana")
        return
    bx, by = int(round(pos[0])), int(round(pos[1]))
    mid_y = by + button.get_allocation().height // 2
    runs, run = [], None
    for x in range(bx - 10, bx + 11):
        px = pixel_at(pixbuf, x, mid_y)
        if px is not None and px == needed["tk_border"]:
            run = [x, x] if run is None else [run[0], x]
        elif run is not None:
            runs.append(tuple(run)); run = None
    if run is not None:
        runs.append(tuple(run))
    target = next((r for r in runs if r[0] <= bx <= r[1]), None)
    if target is None:
        seen = ", ".join("[%d,%d]" % r for r in runs) if runs else "ninguna"
        report.add(check_id, False,
                   "sin píxeles del color tk_border en el borde izquierdo del botón "
                   "(x=%d, fila=%d; corridas observadas: %s)" % (bx, mid_y, seen))
        return
    length = target[1] - target[0] + 1
    interior = pixel_at(pixbuf, target[0] + 1, mid_y)
    exterior = pixel_at(pixbuf, target[0] - 1, mid_y)
    problems = []
    if length != 1:
        problems.append("el borde no mide 1px (observado %dpx)" % length)
    if target[0] != bx:
        problems.append("el borde no cae en el borde exacto del botón (x=%d)" % target[0])
    if interior != needed["tk_button"]:
        problems.append("el píxel interior es %s, no tk_button %s" % (
            hex_str(interior) if interior else "n/d", hex_str(needed["tk_button"])))
    if exterior != needed["tk_bg"]:
        problems.append("el píxel exterior es %s, no tk_bg %s" % (
            hex_str(exterior) if exterior else "n/d", hex_str(needed["tk_bg"])))
    detail = "corrida tk_border=%dpx en x=%d (fila=%d), interior=%s, exterior=%s" % (
        length, target[0], mid_y, hex_str(interior) if interior else "n/d",
        hex_str(exterior) if exterior else "n/d")
    if problems:
        detail += " (" + "; ".join(problems) + ")"
    report.add(check_id, not problems, detail)


def check_scrollbar_steppers(report, tokens, pixbuf, win, vscroll):
    """Barra clasica sin steppers: 0 px de tk_button, tira 15px, slider 8px.

    Renderiza un ScrolledWindow con overlay desactivado y exige: cero pixeles
    del color tk_button en toda la imagen, tira de 15px y slider de 8px dentro
    de la region de la barra. English: classic scrollbar has no steppers, the
    strip is 15px wide and the slider pill 8px wide.
    """
    needed = {}
    for name in ("tk_button", "tk_border_strong"):
        rgb, reason = require_rgb(tokens, name)
        if rgb is None:
            report.add("scrollbar-steppers", False, "no se pudo verificar: %s" % reason)
            return
        needed[name] = rgb
    if pixbuf is None:
        report.add("scrollbar-steppers", False, "renderizado no disponible")
        return
    if win is None or vscroll is None:
        report.add("scrollbar-steppers", False, "no se pudo ubicar la barra en la ventana")
        return
    pos = vscroll.translate_coordinates(win, 0, 0)
    if pos is None:
        report.add("scrollbar-steppers", False, "no se pudo ubicar la barra en la ventana")
        return
    alloc = vscroll.get_allocation()
    sx, sy = int(round(pos[0])), int(round(pos[1]))
    x0, y0 = sx, sy
    x1, y1 = sx + alloc.width, sy + alloc.height
    strip_w = alloc.width
    button_pixels = count_color_pixels(pixbuf, needed["tk_button"])
    best_run = 0
    for y in range(y0, y1):
        run, width = 0, 0
        for x in range(x0, x1):
            if pixel_at(pixbuf, x, y) == needed["tk_border_strong"]:
                width += 1
            else:
                width = 0
            if width > run:
                run = width
        if run > best_run:
            best_run = run
    problems = []
    if button_pixels != 0:
        problems.append("píxeles tk_button=%d (se exigen 0)" % button_pixels)
    if strip_w != 15:
        problems.append("tira=%dpx (se esperan 15px)" % strip_w)
    if best_run != 8:
        problems.append("slider=%dpx (se esperan 8px)" % best_run)
    detail = "píxeles tk_button=%d, tira=%dpx, slider=%dpx" % (button_pixels, strip_w, best_run)
    if problems:
        detail += " (" + "; ".join(problems) + ")"
    report.add("scrollbar-steppers", not problems, detail)


def check_color_presence(report, tokens, pixbuf, check_id, token, description):
    rgb, reason = require_rgb(tokens, token)
    if rgb is None:
        report.add(check_id, False, "no se pudo verificar %s: %s" % (description, reason))
        return
    if pixbuf is None:
        report.add(check_id, False, "renderizado no disponible")
        return
    hit = first_color_hit(pixbuf, rgb)
    if hit is not None:
        report.add(check_id, True, "%s presente (fila %d, columna %d)" % (
            description, hit[0], hit[1]))
    else:
        report.add(check_id, False, "%s ausente en toda la galería" % description)


def check_no_stray_chrome(report, pixbuf):
    if pixbuf is None:
        report.add("chrome-no-stray", False, "renderizado no disponible")
        return
    hit = first_color_hit(pixbuf, OLD_MUDDY_SELECTION, y_start=0, y_end=40)
    if hit is None:
        report.add("chrome-no-stray", True,
                   "sin píxeles %s en las 40 filas superiores" % hex_str(OLD_MUDDY_SELECTION))
    else:
        report.add("chrome-no-stray", False,
                   "color antiguo de selección %s en la fila %d (zona de chrome)" % (
                       hex_str(OLD_MUDDY_SELECTION), hit[0]))


def wcag_contrast(rgb_a, rgb_b):
    def lin(channel):
        value = channel / 255.0
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
    lum = lambda rgb: 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2])
    la, lb = lum(rgb_a), lum(rgb_b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def composite_over(rgb, background, opacity):
    return tuple(int(round(opacity * channel + (1.0 - opacity) * base))
                 for channel, base in zip(rgb, background))


def rgb_within_tolerance(actual, expected, tolerance=1):
    return all(abs(a - e) <= tolerance for a, e in zip(actual, expected))


def run_contrast_checks(report, tokens, rules=CONTRAST_RULES, prefix="",
                        token_message=TOKEN_LAYER_MSG):
    for check_id, fg, bg, minimum, informational in rules:
        check_id = prefix + check_id
        if tokens is None:
            report.add(check_id, False, token_message, informational)
            continue
        fg_rgb, fg_reason = require_rgb(tokens, fg)
        bg_rgb, bg_reason = require_rgb(tokens, bg)
        if fg_rgb is None or bg_rgb is None:
            report.add(check_id, False, fg_reason if fg_rgb is None else bg_reason, informational)
            continue
        ratio = wcag_contrast(fg_rgb, bg_rgb)
        report.add(check_id, ratio >= minimum,
                   "%s %s sobre %s %s: ratio %.2f:1 (mínimo %.1f:1)" % (
                       fg, hex_str(fg_rgb), bg, hex_str(bg_rgb), ratio, minimum),
                    informational)


def css_declarations_for_selector(path, selector):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as handle:
        text = re.sub(r"/\*.*?\*/", "", handle.read(), flags=re.DOTALL)
    declarations = {}
    found = False
    for match in CSS_RULE_RE.finditer(text):
        selectors = [item.strip() for item in match.group(1).split(",")]
        if selector not in selectors:
            continue
        found = True
        for declaration in match.group(2).split(";"):
            if ":" not in declaration:
                continue
            name, value = declaration.split(":", 1)
            declarations[name.strip().lower()] = value.strip()
    return declarations if found else None


def check_css_contrast_rule(report, tokens, rule, prefix=""):
    (check_id, fg_path, fg_selector, fg_token,
     bg_path, bg_selector, bg_token, minimum) = rule
    check_id = prefix + "css-contrast-" + check_id
    fg_css = os.path.join(GTK_3_0, fg_path)
    bg_css = os.path.join(GTK_3_0, bg_path)
    fg_declarations = css_declarations_for_selector(fg_css, fg_selector)
    bg_declarations = css_declarations_for_selector(bg_css, bg_selector)
    if fg_declarations is None or bg_declarations is None:
        missing = fg_selector if fg_declarations is None else bg_selector
        report.add(check_id, False, "no se encontró el selector `%s`" % missing)
        return

    actual_fg = fg_declarations.get("color")
    actual_bg = bg_declarations.get("background-color")
    expected_fg = "@" + fg_token
    expected_bg = "@" + bg_token
    if actual_fg != expected_fg or actual_bg != expected_bg:
        report.add(
            check_id, False,
            "%s color=%s (esperado %s); %s background-color=%s (esperado %s)" % (
                fg_selector, actual_fg or "ausente", expected_fg,
                bg_selector, actual_bg or "ausente", expected_bg))
        return

    fg_rgb, fg_reason = require_rgb(tokens, fg_token)
    bg_rgb, bg_reason = require_rgb(tokens, bg_token)
    if fg_rgb is None or bg_rgb is None:
        report.add(check_id, False, fg_reason if fg_rgb is None else bg_reason)
        return
    ratio = wcag_contrast(fg_rgb, bg_rgb)
    report.add(
        check_id, ratio >= minimum,
        "%s %s sobre %s %s: ratio %.2f:1 (mínimo %.1f:1)" % (
            fg_token, hex_str(fg_rgb), bg_token, hex_str(bg_rgb), ratio, minimum))


def run_css_contrast_checks(report, tokens, rules, prefix=""):
    for rule in rules:
        check_css_contrast_rule(report, tokens, rule, prefix)


def check_dark_tokens(report, light_tokens):
    dark_tokens, total, aliases = extract_tokens(DARK_TOKENS_PATH)
    if not os.path.exists(DARK_TOKENS_PATH):
        report.add("dark-tokens-layer", False,
                   "capa de tokens oscura ausente (no existe "
                   "gtk-3.0/parts-dark/00-tokens-dark.css)")
    elif dark_tokens is None or total == 0:
        report.add("dark-tokens-layer", False,
                   "no se encontró ningún @define-color en parts-dark/00-tokens-dark.css")
    else:
        report.add("dark-tokens-layer", True,
                   "%d tokens definidos, %d resueltos (%d alias)" % (
                       total, sum(1 for v in dark_tokens.values() if v is not None), aliases))
    if light_tokens is None or dark_tokens is None:
        report.add("dark-token-completeness", False,
                   "no se pudo comparar las capas de tokens")
    else:
        missing = sorted(name for name in light_tokens
                         if name.startswith("tk_") and name not in dark_tokens)
        if missing:
            report.add("dark-token-completeness", False,
                       "tokens tk_* sin definir en la capa oscura: %s" % ", ".join(missing))
        else:
            report.add("dark-token-completeness", True,
                       "todos los tokens tk_* del tema claro están redefinidos en la capa oscura")
    if light_tokens is not None and dark_tokens is not None:
        light_bg = light_tokens.get("tk_bg")
        dark_bg = dark_tokens.get("tk_bg")
        ok = light_bg is not None and dark_bg is not None and light_bg[:3] != dark_bg[:3]
        report.add("dark-distinct", ok,
                   "tk_bg oscuro %s, tk_bg claro %s" % (
                       hex_str(dark_bg[:3]) if dark_bg else "n/d",
                       hex_str(light_bg[:3]) if light_bg else "n/d"))
    else:
        report.add("dark-distinct", False, "no se pudieron comparar los fondos")
    return dark_tokens


def check_dark_imports(report):
    if not os.path.exists(DARK_ENTRY_CSS):
        report.add("dark-imports", False, "no existe gtk-3.0/gtk-dark.css")
        return
    targets = set()
    with open(DARK_ENTRY_CSS, encoding="utf-8") as handle:
        for line in handle:
            if "@import" not in line.lower():
                continue
            for m in IMPORT_RE.finditer(line):
                target = m.group(1) or m.group(2) or m.group(3)
                if target:
                    targets.add(target.strip())
    missing = [p for p in DARK_EXPECTED_IMPORTS
               if not any(t == p or t.endswith(p) for t in targets)]
    if missing:
        report.add("dark-imports", False,
                   "faltan @import en gtk-dark.css: %s" % ", ".join(missing))
    else:
        report.add("dark-imports", True,
                   "gtk-dark.css importa tokens, parciales estructurales y overrides (%d)" %
                   len(DARK_EXPECTED_IMPORTS))


def check_dark_theme_entry(report):
    """La variante oscura tambien debe ser seleccionable por nombre.

    English: the sibling theme folder must declare its name and reexport the
    dark chain, so a theme picker can list it without duplicating CSS.
    """
    problems = []
    if not os.path.exists(DARK_THEME_INDEX):
        problems.append("falta %s/index.theme" % DARK_THEME_NAME)
    else:
        with open(DARK_THEME_INDEX, encoding="utf-8") as handle:
            index_text = handle.read()
        if ("GtkTheme=" + DARK_THEME_NAME) not in index_text:
            problems.append("index.theme no declara GtkTheme=%s" % DARK_THEME_NAME)
    if not os.path.exists(DARK_THEME_CSS):
        problems.append("falta %s/gtk-3.0/gtk.css" % DARK_THEME_NAME)
    else:
        with open(DARK_THEME_CSS, encoding="utf-8") as handle:
            css_text = handle.read()
        targets = []
        for m in IMPORT_RE.finditer(css_text):
            target = (m.group(1) or m.group(2) or m.group(3) or "").strip()
            if target:
                targets.append(target)
        reexport = [t for t in targets if t.endswith("gtk-dark.css")]
        if not reexport:
            problems.append("gtk.css no reexporta gtk-dark.css")
        else:
            target = reexport[0]
            # El @import es relativo a la carpeta hermana instalada, no a este
            # repo: se reproduce la instalacion documentada en un directorio
            # temporal (fuera del worktree) y se comprueba que resuelve.
            scratch = tempfile.mkdtemp(prefix="turtleglasses-theme-")
            try:
                os.symlink(THEME_ROOT, os.path.join(scratch, "TurtleGlasses-GTK"))
                os.symlink(DARK_THEME_DIR, os.path.join(scratch, DARK_THEME_NAME))
                installed_css = os.path.join(scratch, DARK_THEME_NAME, "gtk-3.0", "gtk.css")
                resolved = os.path.normpath(
                    os.path.join(os.path.dirname(installed_css), target))
                if os.path.realpath(resolved) != os.path.realpath(DARK_ENTRY_CSS):
                    problems.append(
                        "el @import %s no resuelve a gtk-3.0/gtk-dark.css al instalar "
                        "ambas carpetas como hermanas" % target)
            finally:
                shutil.rmtree(scratch, ignore_errors=True)
    if problems:
        report.add("dark-theme-selectable", False, "; ".join(problems))
    else:
        report.add("dark-theme-selectable", True,
                   "%s/index.theme declara su nombre y reexporta gtk-dark.css" % DARK_THEME_NAME)


def render_dark_gallery():
    """Inyecta gtk-dark.css como provider de aplicación y renderiza la galería.

    No depende de que la variante oscura esté instalada: el CSS oscuro se carga
    directamente desde el repositorio. English: render the dark entrypoint via an
    application-priority CSS provider, independent of installed theme resolution.
    """
    if not os.path.exists(DARK_ENTRY_CSS):
        return None, None, None, None, "no existe gtk-3.0/gtk-dark.css"
    try:
        provider = Gtk.CssProvider()
        provider.load_from_path(DARK_ENTRY_CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        win = Gtk.OffscreenWindow()
        win.set_size_request(320, 420)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.set_margin_top(6)
        box.set_margin_bottom(6)
        box.set_margin_start(6)
        box.set_margin_end(6)
        win.add(box)

        hb = Gtk.HeaderBar()
        hb.set_title("TurtleGlasses Dark")
        hb.set_show_close_button(False)
        box.pack_start(hb, False, False, 0)

        plain = Gtk.Button(label="Botón")
        box.pack_start(plain, False, False, 0)

        sw = Gtk.Switch()
        sw.set_active(True)
        box.pack_start(sw, False, False, 0)

        entry = Gtk.Entry()
        entry.set_text("texto seleccionado")
        box.pack_start(entry, False, False, 0)

        store = Gtk.ListStore(str)
        for value in ("uno", "dos", "tres"):
            store.append((value,))
        view = Gtk.TreeView(model=store)
        view.append_column(Gtk.TreeViewColumn("Columna", Gtk.CellRendererText(), text=0))
        view.set_size_request(260, 80)
        view.get_selection().select_path(Gtk.TreePath.new_from_string("1"))
        box.pack_start(view, False, False, 0)

        win.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        return win.get_pixbuf(), win, plain, sw, None
    except Exception as exc:  # degrade gracefully, never emit a traceback
        return None, None, None, None, str(exc)


def check_dark_window_bg(report, tokens, pixbuf):
    rgb, reason = require_rgb(tokens, "tk_bg")
    if rgb is None:
        report.add("dark-window-bg", False, "no se pudo verificar: %s" % reason)
        return
    if pixbuf is None:
        report.add("dark-window-bg", False, "renderizado no disponible")
        return
    observed = pixel_at(pixbuf, 2, 2)
    report.add("dark-window-bg", observed == rgb,
               "px(2,2)=%s, se esperaba tk_bg %s" % (
                   hex_str(observed) if observed else "fuera de rango", hex_str(rgb)))


def check_dark_switch_knob(report, tokens, pixbuf, win, switch):
    """El knob del switch debe ser claro sobre el track de acento oscuro.

    English: the switch knob must be light against the dark accent track.
    """
    knob_rgb, knob_reason = require_rgb(tokens, "tk_fg")
    track_rgb, track_reason = require_rgb(tokens, "tk_accent")
    if knob_rgb is None or track_rgb is None:
        report.add("dark-switch-knob", False,
                   "no se pudo verificar: %s" % (knob_reason if knob_rgb is None else track_reason))
        return
    if pixbuf is None or win is None or switch is None:
        report.add("dark-switch-knob", False, "renderizado no disponible")
        return
    pos = switch.translate_coordinates(win, 0, 0)
    if pos is None:
        report.add("dark-switch-knob", False, "no se pudo ubicar el switch en la ventana")
        return
    alloc = switch.get_allocation()
    x0, y0 = int(round(pos[0])), int(round(pos[1]))
    x1, y1 = x0 + alloc.width, y0 + alloc.height
    knob = count_color_pixels(pixbuf, knob_rgb, x0, y0, x1, y1)
    track = count_color_pixels(pixbuf, track_rgb, x0, y0, x1, y1)
    ok = knob >= 40 and track >= 40
    report.add("dark-switch-knob", ok,
               "knob tk_fg=%d px, track tk_accent=%d px" % (knob, track))


def render_dark_toolbar():
    """Renderiza una GtkToolbar oscura para medir la superficie de sus botones.

    English: render a GtkToolbar through the dark entrypoint so the toolbar
    button surface can be measured independently of the installed theme.
    """
    if not os.path.exists(DARK_ENTRY_CSS):
        return None, None, None, None, "no existe gtk-3.0/gtk-dark.css"
    try:
        provider = Gtk.CssProvider()
        provider.load_from_path(DARK_ENTRY_CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        win = Gtk.OffscreenWindow()
        win.set_size_request(320, 120)
        toolbar = Gtk.Toolbar()
        toolbar.set_style(Gtk.ToolbarStyle.ICONS)
        buttons = []
        for icon_name in ("document-open", "zoom-in", "media-playback-start"):
            item = Gtk.ToolButton()
            item.set_icon_name(icon_name)
            toolbar.insert(item, -1)
            buttons.append(item)
        win.add(toolbar)
        win.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        return win.get_pixbuf(), win, toolbar, buttons, None
    except Exception as exc:  # degrade gracefully, never emit a traceback
        return None, None, None, None, str(exc)


def render_dark_disabled_baked_icons():
    """Render disabled toolbar buttons with fixed dark and light glyph fixtures."""
    try:
        provider = Gtk.CssProvider()
        provider.load_from_path(DARK_ENTRY_CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        win = Gtk.OffscreenWindow()
        win.set_size_request(200, 100)
        toolbar = Gtk.Toolbar()
        images = []
        for _name, rgb in DARK_TOOLBAR_FIXED_GLYPHS:
            glyph = GdkPixbuf.Pixbuf.new(
                GdkPixbuf.Colorspace.RGB, True, 8, 16, 16)
            glyph.fill((rgb[0] << 24) | (rgb[1] << 16) | (rgb[2] << 8) | 0xFF)
            image = Gtk.Image.new_from_pixbuf(glyph)
            button = Gtk.ToolButton.new(image, None)
            button.set_sensitive(False)
            toolbar.insert(button, -1)
            images.append(image)
        win.add(toolbar)
        win.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        return win.get_pixbuf(), win, images, None
    except Exception as exc:  # degrade gracefully, never emit a traceback
        return None, None, None, str(exc)


def check_dark_toolbar_buttons(report, tokens):
    """En oscuro los botones de toolbar tienen que separarse de la barra.

    English: the dark variant gives GtkToolButton's inner flat button a
    tk_toolbar_button surface that must separate at least 3:1 from tk_chrome.
    """
    surface_rgb, surface_reason = require_rgb(tokens, "tk_toolbar_button")
    bar_rgb, bar_reason = require_rgb(tokens, "tk_chrome")
    if surface_rgb is None or bar_rgb is None:
        report.add("dark-toolbar-buttons", False,
                   "no se pudo verificar: %s" %
                   (surface_reason if surface_rgb is None else bar_reason))
        return
    pixbuf, win, toolbar, buttons, error = render_dark_toolbar()
    if toolbar is None:
        report.add("dark-toolbar-buttons", False,
                   "no se pudo renderizar la toolbar oscura: %s" % error)
        return
    pos = toolbar.translate_coordinates(win, 0, 0)
    if pos is None:
        report.add("dark-toolbar-buttons", False,
                   "no se pudo ubicar la toolbar en la ventana")
        return
    alloc = toolbar.get_allocation()
    x0, y0 = int(round(pos[0])), int(round(pos[1]))
    x1, y1 = x0 + alloc.width, y0 + alloc.height
    surface = count_color_pixels(pixbuf, surface_rgb, x0, y0, x1, y1)
    bar = count_color_pixels(pixbuf, bar_rgb, x0, y0, x1, y1)
    # This base-state probe checks the toolbar edge, symbolic foreground, and a
    # representative dark fixed-color glyph. The full state matrix also covers
    # a light fixed-color glyph (#ebdbb2) and transient toolbar states.
    separation = wcag_contrast(surface_rgb, bar_rgb)
    symbolic_glyph = wcag_contrast(require_rgb(tokens, "tk_fg")[0], surface_rgb)
    baked_glyph = wcag_contrast((0x28, 0x28, 0x28), surface_rgb)
    ok = (surface >= 400 and bar >= 100 and separation >= 3.0
          and symbolic_glyph >= 3.0 and baked_glyph >= 3.0)
    report.add("dark-toolbar-buttons", ok,
               "superficie tk_toolbar_button=%d px, separacion tk_chrome=%d px, "
                "contraste superficie/barra=%.2f:1, icono simbolico/%.2f:1, "
                "icono incrustado/%.2f:1 (minimo 3.0:1 los tres)" % (
                    surface, bar, separation, symbolic_glyph, baked_glyph))


def check_dark_toolbar_states(report, tokens):
    css_path = os.path.join(GTK_3_0, "parts-dark", "10-overrides-dark.css")
    toolbar_css = os.path.join(GTK_3_0, "parts", "02-chrome.css")
    base_controls_css = os.path.join(GTK_3_0, "parts", "03-controls.css")
    for (state, selector, surface_token, symbol_token, border_token,
         expected_border_width, expected_padding, expected_opacity,
         bar_token, bar_selector) in DARK_TOOLBAR_STATE_RULES:
        check_id = "dark-toolbar-state-" + state
        declarations = css_declarations_for_selector(css_path, selector)
        if declarations is None:
            report.add(check_id, False,
                       "no se encontró el selector `%s`" % selector)
            continue
        bar_declarations = css_declarations_for_selector(toolbar_css, bar_selector)
        if bar_declarations is None:
            report.add(check_id, False,
                       "no se encontró la superficie de barra `%s`" % bar_selector)
            continue
        expected_surface = "@" + surface_token
        actual_surface = declarations.get("background-color")
        expected_bar = "@" + bar_token
        actual_bar = bar_declarations.get("background-color")
        expected_color = "@" + symbol_token
        if state in ("normal", "hover", "active", "checked"):
            color_source = css_declarations_for_selector(
                base_controls_css, "button.flat")
            actual_color = color_source.get("color") if color_source else None
            color_source_name = "button.flat inherited color"
        else:
            actual_color = declarations.get("color")
            color_source_name = "state rule"
        expected_border = "@" + border_token
        actual_border = declarations.get("border-color")
        actual_border_width = declarations.get("border-width")
        actual_padding = declarations.get("padding")
        opacity_ok = (expected_opacity is None
                      or declarations.get("opacity") == expected_opacity)
        if (actual_surface != expected_surface
                or actual_bar != expected_bar
                or actual_border != expected_border
                or actual_border_width != expected_border_width
                or actual_padding != expected_padding
                or actual_color != expected_color
                or not opacity_ok):
            report.add(
                check_id, False,
                "%s background=%s (esperado %s), %s background=%s (esperado %s), "
                "border=%s/%s (esperado %s/%s), color=%s (%s; esperado %s%s)" % (
                    selector, actual_surface or "ausente", expected_surface,
                    bar_selector, actual_bar or "ausente", expected_bar,
                    actual_border or "ausente", actual_border_width or "inherited",
                    expected_border, expected_border_width,
                    actual_color or "heredado",
                    color_source_name, expected_color,
                    ", opacity " + expected_opacity
                    if expected_opacity is not None else ""))
            continue

        surface_rgb, surface_reason = require_rgb(tokens, surface_token)
        symbol_rgb, symbol_reason = require_rgb(tokens, symbol_token)
        border_rgb, border_reason = require_rgb(tokens, border_token)
        bar_rgb, bar_reason = require_rgb(tokens, bar_token)
        if (surface_rgb is None or symbol_rgb is None
                or border_rgb is None or bar_rgb is None):
            report.add(check_id, False,
                       surface_reason if surface_rgb is None else
                       symbol_reason if symbol_rgb is None else
                       border_reason if border_rgb is None else bar_reason)
            continue
        opacity = float(expected_opacity) if expected_opacity is not None else 1.0
        effective_surface = composite_over(surface_rgb, bar_rgb, opacity)
        effective_symbol = composite_over(symbol_rgb, bar_rgb, opacity)
        fixed_glyphs = []
        for glyph_name, glyph_rgb in DARK_TOOLBAR_FIXED_GLYPHS:
            effective_glyph = composite_over(glyph_rgb, bar_rgb, opacity)
            fixed_glyphs.append(
                (glyph_name, wcag_contrast(effective_glyph, effective_surface)))
        symbolic_glyph = wcag_contrast(effective_symbol, effective_surface)
        separation = wcag_contrast(effective_surface, bar_rgb)
        border_cue = wcag_contrast(border_rgb, effective_surface)
        border_cue_required = state in (
            "hover", "active", "checked", "active-backdrop",
            "checked-backdrop")
        ok = (all(ratio >= 3.0 for _name, ratio in fixed_glyphs)
              and symbolic_glyph >= 3.0 and separation >= 3.0
              and (not border_cue_required or border_cue >= 3.0))
        report.add(
            check_id, ok,
            "fijo oscuro/claro=%.2f/%.2f:1, simbolico/superficie=%.2f:1, "
            "superficie/barra=%.2f:1%s (opacidad %.2f, minimo 3.0:1)" % (
                fixed_glyphs[0][1], fixed_glyphs[1][1],
                symbolic_glyph, separation,
                ", borde de estado/superficie=%.2f:1" % border_cue
                if border_cue_required else "",
                opacity))


def check_dark_disabled_baked_icon(report, tokens):
    if not GTK_OK:
        report.add("dark-toolbar-disabled-glyph", False,
                   "módulo gi/Gtk/GdkPixbuf no disponible")
        return
    surface_rgb, surface_reason = require_rgb(tokens, "tk_toolbar_button_hover")
    bar_rgb, bar_reason = require_rgb(tokens, "tk_chrome")
    if surface_rgb is None or bar_rgb is None:
        report.add("dark-toolbar-disabled-glyph", False,
                   surface_reason if surface_rgb is None else bar_reason)
        return
    pixbuf, win, images, error = render_dark_disabled_baked_icons()
    if pixbuf is None or win is None or len(images) != len(DARK_TOOLBAR_FIXED_GLYPHS):
        report.add("dark-toolbar-disabled-glyph", False,
                   "no se pudo renderizar el glifo fijo: %s" % error)
        return
    opacity = float(DARK_TOOLBAR_DISABLED_OPACITY)
    expected_surface = composite_over(surface_rgb, bar_rgb, opacity)
    measurements = []
    for (name, source_rgb), image in zip(DARK_TOOLBAR_FIXED_GLYPHS, images):
        pos = image.translate_coordinates(win, 0, 0)
        if pos is None:
            report.add("dark-toolbar-disabled-glyph", False,
                       "no se pudo ubicar el glifo %s en la ventana" % name)
            return
        alloc = image.get_allocation()
        x0, y0 = int(round(pos[0])), int(round(pos[1]))
        glyph = pixel_at(pixbuf, x0 + alloc.width // 2,
                         y0 + alloc.height // 2)
        bg_left = pixel_at(pixbuf, x0 - 2, y0 + alloc.height // 2)
        bg_right = pixel_at(pixbuf, x0 + alloc.width + 2,
                            y0 + alloc.height // 2)
        expected_glyph = composite_over(source_rgb, bar_rgb, opacity)
        if glyph != expected_glyph:
            report.add(
                "dark-toolbar-disabled-glyph", False,
                "%s glyph pixel %s differs from expected %s after opacity %.2f" % (
                    name, hex_str(glyph) if glyph else "n/d",
                    hex_str(expected_glyph), opacity))
            return
        if (bg_left is None or bg_right is None or bg_left != bg_right
                or not rgb_within_tolerance(bg_left, expected_surface)):
            report.add("dark-toolbar-disabled-glyph", False,
                       "no se pudo medir la superficie esperada para %s" % name)
            return
        measurements.append((name, glyph, bg_left, wcag_contrast(glyph, bg_left)))
    ok = all(ratio >= 3.0 for _name, _glyph, _surface, ratio in measurements)
    detail = "; ".join("%s %s sobre %s: %.2f:1" % (
        name, hex_str(glyph), hex_str(surface), ratio)
        for name, glyph, surface, ratio in measurements)
    report.add("dark-toolbar-disabled-glyph", ok,
               "%s (mínimo 3.0:1; glifos y superficie comprobados tras opacidad %.2f)" % (
                   detail, opacity))


def run_dark_suite(report, light_tokens):
    if os.path.exists(DARK_ENTRY_CSS):
        report.add("dark-entry", True, "gtk-3.0/gtk-dark.css presente")
    else:
        report.add("dark-entry", False, "no existe gtk-3.0/gtk-dark.css")
    dark_tokens = check_dark_tokens(report, light_tokens)
    probe_css_parse(report, DARK_ENTRY_CSS, "dark-parse", "gtk-3.0/gtk-dark.css")
    check_dark_imports(report)
    check_dark_theme_entry(report)
    dark_msg = ("capa de tokens oscura ausente "
                "(no existe gtk-3.0/parts-dark/00-tokens-dark.css)")
    run_contrast_checks(report, dark_tokens, CONTRAST_RULES, prefix="dark-",
                        token_message=dark_msg)
    run_contrast_checks(report, dark_tokens, DARK_EXTRA_CONTRAST, prefix="dark-",
                        token_message=dark_msg)
    run_css_contrast_checks(report, dark_tokens, CSS_CONTRAST_RULES,
                            prefix="dark-")
    run_css_contrast_checks(report, dark_tokens, DARK_CALENDAR_CONTRAST_RULES,
                            prefix="dark-")
    if GTK_OK:
        pixbuf, win, plain, switch, error = render_dark_gallery()
    else:
        pixbuf, win, plain, switch, error = (None, None, None, None,
                                             "módulo gi/Gtk no disponible")
    if pixbuf is None:
        report.add("dark-render-gallery", False,
                   "no se pudo renderizar la galería oscura: %s" % error)
    else:
        report.add("dark-render-gallery", True, "galería oscura %dx%d" % (
            pixbuf.get_width(), pixbuf.get_height()))
    check_dark_window_bg(report, dark_tokens, pixbuf)
    check_button_border(report, dark_tokens, pixbuf, win, plain,
                        check_id="dark-button-border")
    check_dark_switch_knob(report, dark_tokens, pixbuf, win, switch)
    check_dark_toolbar_buttons(report, dark_tokens)
    check_dark_toolbar_states(report, dark_tokens)
    check_dark_disabled_baked_icon(report, dark_tokens)


def main():
    report = Report()
    tokens, total, aliases = extract_tokens()
    if tokens is None:
        report.add("tokens-layer", False, TOKEN_LAYER_MSG)
    elif total == 0:
        report.add("tokens-layer", False,
                   "no se encontró ningún @define-color en parts/00-tokens.css")
    else:
        report.add("tokens-layer", True,
                   "%d tokens definidos, %d resueltos (%d alias)" % (
                       total, sum(1 for v in tokens.values() if v is not None), aliases))
    probe_css_parse(report)
    check_imports(report)
    check_stray_colors(report)
    if GTK_OK:
        pixbuf, win, plain_button, render_error = render_gallery()
    else:
        pixbuf, win, plain_button, render_error = (None, None, None,
                                                   "módulo gi/Gtk no disponible")
    check_render(report, pixbuf, render_error)
    check_frozen_beige(report, pixbuf)
    check_button_border(report, tokens, pixbuf, win, plain_button)
    if GTK_OK:
        sb_pixbuf, sb_win, sb_vscroll, sb_error = render_scrollbar_probe()
    else:
        sb_pixbuf, sb_win, sb_vscroll, sb_error = (None, None, None,
                                                   "módulo gi/Gtk no disponible")
    if sb_pixbuf is None:
        report.add("scrollbar-steppers", False,
                   "no se pudo renderizar el probe de la barra: %s" % sb_error)
    else:
        check_scrollbar_steppers(report, tokens, sb_pixbuf, sb_win, sb_vscroll)
    for check_id, token, description in (
            ("color-selection", "tk_accent", "color de acento exacto"),
            ("color-text", "tk_fg", "texto principal exacto"),
            ("color-ivory", "tk_ivory", "marfil exacto"),
            ("color-chrome", "tk_chrome", "chrome exacto")):
        check_color_presence(report, tokens, pixbuf, check_id, token, description)
    check_no_stray_chrome(report, pixbuf)
    run_contrast_checks(report, tokens)
    run_css_contrast_checks(report, tokens, CSS_CONTRAST_RULES)
    run_css_contrast_checks(report, tokens, LIGHT_CALENDAR_CONTRAST_RULES)
    run_dark_suite(report, tokens)
    return report.emit()


if __name__ == "__main__":
    sys.exit(main())
