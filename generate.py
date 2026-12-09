#!/usr/bin/env python3
"""Builds themes/osaka-jade.json from src/base.json.

src/base.json holds the two palettes (Vivid, Pastel) as dark / medium / regular.
Each one is expanded into:
  - 2 appearances: dark, light
  - 3 contrast levels: hard, medium, soft
  - 3 styles: regular, material, blur
Styles are written to separate files: themes/osaka-jade-<style>.json.
Also writes SVG palette previews to assets/ for the README.
Do not edit generated files directly; edit src/base.json and re-run.
"""
import copy
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
EDITOR = "#111c18"
DARKEST = "#0b130f"
ACTIVE = "#1a2a22"

# Material: flat chrome that matches the editor, with darker borders.
FLAT = [
    "background", "surface.background", "panel.background", "tab_bar.background",
    "tab.inactive_background", "toolbar.background", "title_bar.background",
    "title_bar.inactive_background", "status_bar.background",
    "element.background", "scrollbar.track.background", "scrollbar.track.border",
]

# Blur: these become fully transparent so the window blur shows through.
TRANSPARENT = [
    "editor.background", "editor.gutter.background", "editor.active_line.background",
    "panel.background", "scrollbar.track.background", "scrollbar.track.border",
    "tab_bar.background", "tab.inactive_background", "toolbar.background",
    "terminal.background",
]

# Blur: these get a slight transparency.
TRANSLUCENT = [
    "background", "surface.background", "status_bar.background",
    "title_bar.background", "title_bar.inactive_background",
    "tab.active_background", "border.disabled", "drop_target.background",
    "editor.active_wrap_guide", "editor.foreground",
    "editor.document_highlight.read_background",
    "editor.document_highlight.write_background",
    "editor.highlighted_line.background", "editor.indent_guide",
    "editor.indent_guide_active", "editor.invisible", "editor.line_number",
    "editor.subheader.background", "editor.wrap_guide", "icon",
    "panel.indent_guide", "panel.indent_guide_active", "panel.indent_guide_hover",
    "scrollbar.thumb.background", "scrollbar.thumb.hover_background",
    "scrollbar.thumb.border", "search.match_background",
    "terminal.foreground", "terminal.bright_foreground", "terminal.dim_foreground",
]
for status in ("conflict", "created", "deleted", "error", "hidden", "hint",
               "ignored", "info", "modified", "predictive", "renamed",
               "success", "unreachable", "warning"):
    TRANSLUCENT += [f"{status}.background", f"{status}.border"]


def material(style):
    s = copy.deepcopy(style)
    for key in FLAT:
        s[key] = EDITOR
    s["border"] = DARKEST
    s["border.variant"] = DARKEST
    s["tab.active_background"] = ACTIVE
    return s


def blur(style):
    s = material(style)
    s["background.appearance"] = "blurred"
    for key in TRANSLUCENT:
        value = s.get(key)
        if isinstance(value, str) and len(value) == 7:
            s[key] = value + "dd"
    for key in TRANSPARENT:
        s[key] = s[key][:7] + "00"
    return s


def swatches(style):
    a = lambda n: style[f"terminal.ansi.{n}"]
    return [
        ("background", style["editor.background"]),
        ("foreground", style["editor.foreground"]),
        ("accent", style["border.focused"]),
        ("cyan", a("cyan")),
        ("green", a("bright_green")),
        ("yellow", a("yellow")),
        ("orange", style["syntax"]["operator"]["color"]),
        ("red", a("red")),
        ("magenta", a("magenta")),
    ]


# One token = (text, syntax key or None for plain text).
SAMPLE = [
    [("// fetch a user by id", "comment")],
    [("async ", "keyword"), ("function ", "keyword"), ("loadUser", "function"),
     ("(", "punctuation"), ("id", "variable.parameter"), (": ", "punctuation"),
     ("number", "type.builtin"), (") {", "punctuation")],
    [("  const ", "keyword"), ("url", "variable"), (" = ", "operator"),
     ('"/api/users/"', "string"), (" + ", "operator"), ("id", "variable.parameter"),
     (";", "punctuation")],
    [("  const ", "keyword"), ("user", "variable"), (" = ", "operator"),
     ("await ", "keyword"), ("fetch", "function.builtin"), ("(url);", "punctuation")],
    [("  return ", "keyword"), ("user", "variable"), (".", "punctuation"),
     ("ok", "property"), (" ? ", "operator"), ("200", "number"),
     (" : ", "operator"), ("null", "boolean"), (";", "punctuation")],
    [("}", "punctuation")],
    [("class ", "keyword"), ("Greeter ", "type"), ("extends ", "keyword"),
     ("Base", "type"), (" {}", "punctuation")],
]


def palette_svg(theme):
    style = theme["style"]
    syntax = style["syntax"]
    bg, fg = style["editor.background"], style["editor.foreground"]
    chips = swatches(style)
    width, chip_w, pad = 720, 72, 24
    code_top = 24 + 96 + 24
    height = code_top + len(SAMPLE) * 24 + 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="ui-monospace, Menlo, Consolas, monospace">',
           f'<rect width="{width}" height="{height}" rx="12" fill="{bg}"/>']
    for i, (label, color) in enumerate(chips):
        x = pad + i * (chip_w + 4)
        out.append(f'<rect x="{x}" y="{pad}" width="{chip_w}" height="56" rx="8" fill="{color}" '
                   f'stroke="{style["border"]}" stroke-width="1"/>')
        out.append(f'<text x="{x + chip_w / 2}" y="{pad + 74}" text-anchor="middle" '
                   f'font-size="11" fill="{fg}">{label}</text>')
        out.append(f'<text x="{x + chip_w / 2}" y="{pad + 90}" text-anchor="middle" '
                   f'font-size="10" fill="{style["text.muted"]}">{color.upper()}</text>')
    for row, tokens in enumerate(SAMPLE):
        y = code_top + 24 + row * 24
        spans = []
        for text, key in tokens:
            tok = syntax.get(key, {}) if key else {}
            attrs = f'fill="{tok.get("color", fg)}"'
            if tok.get("font_style") == "italic":
                attrs += ' font-style="italic"'
            if tok.get("font_weight", 400) >= 600:
                attrs += ' font-weight="700"'
            spans.append(f'<tspan {attrs}>{escape(text)}</tspan>')
        out.append(f'<text x="{pad}" y="{y}" font-size="15" xml:space="preserve">{"".join(spans)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# Color maps. All keys are the 6-digit hex values used in src/base.json.
# ---------------------------------------------------------------------------

# Dark contrast levels (medium = base values, unchanged).
DARK_LEVELS = {
    "medium": {},
    "hard": {
        "0B130F": "070D0A", "0E1814": "0A120F", "111C18": "0D1512",
        "162620": "121E19", "1A2A22": "16241D", "1D3228": "192B22",
        "23372B": "1E3026",
    },
    "soft": {
        "0B130F": "101A15", "0E1814": "14211B", "111C18": "182720",
        "162620": "1E3027", "1A2A22": "223729", "1D3228": "274034",
        "23372B": "2E4A3A",
    },
}

# Light surfaces per contrast level (dark surface hex -> light surface hex).
LIGHT_SURFACES = {
    "medium": {
        "111C18": "F4F2DE", "0E1814": "ECEAD4", "0B130F": "E3E1C9",
        "162620": "FAF9EA", "1A2A22": "D9D7BE", "1D3228": "DEDCC3",
        "23372B": "CFCDB2",
    },
    "hard": {
        "111C18": "FBF9E8", "0E1814": "F3F1DC", "0B130F": "EAE8D1",
        "162620": "FFFEF4", "1A2A22": "DFDDC4", "1D3228": "E4E2CA",
        "23372B": "D5D3B8",
    },
    "soft": {
        "111C18": "ECEAD3", "0E1814": "E4E2CA", "0B130F": "DBD9C0",
        "162620": "F2F0DB", "1A2A22": "D0CEB4", "1D3228": "D6D4BA",
        "23372B": "C6C4A8",
    },
}

# Light text and muted tones (shared by both palettes).
LIGHT_TEXT = {
    "C1C497": "2C3F35", "C9CBA9": "2C3F35", "F6F5DD": "14221B",
    "8A9A7E": "5C6E60", "53685B": "8E9F8F", "3D5447": "A3AE9B",
    "6F8F80": "5E8573", "5F7A69": "7F9886", "617A6D": "7F9886",
    "74907E": "6B8873", "74907F": "6B8873", "7C9A88": "6F8A79",
    "8AA595": "6F8A79", "A4A68C": "8E9F8F",
}

# Light accents per palette (dark accent -> darker accent that reads on cream).
LIGHT_ACCENTS = {
    "Osaka Jade Vivid": {
        "2DD5B7": "0B9A83", "FF5345": "D8372B", "E5C736": "A8820A",
        "D2689C": "B8467E", "63B07A": "2F8A4F", "549E6A": "3E8A58",
        "E67D64": "C45A36", "8CD3CB": "2E7F8C", "75BBB3": "3A8C86",
        "9EEBB3": "3F9A5A", "DB9F9C": "B5605D", "DEB266": "B07A1F",
        "D7C995": "8A7420", "ACD4CF": "3F8A8A", "509475": "3F8368",
        "1E8F7A": "0B7563", "366450": "7FA896", "3A6B4A": "6FA583",
        "8C4568": "C58AA6", "9A8624": "C2AB5C", "A8362D": "DE7E76",
    },
    "Osaka Jade Pastel": {
        "8FD9C8": "3AA895", "E8908A": "D9605A", "E3D095": "B79A3F",
        "D69CBA": "BE6F9C", "92C4A0": "5CA074", "86B898": "6AA382",
        "E0A28E": "CC7B5C", "A7D6CF": "4F9AA3", "95C4BD": "5AA39B",
        "B3E0C1": "5FAE78", "E0B3B0": "C27E7A", "DCC08E": "B8913F",
        "D9CFA6": "9C8A3E", "B9D9D4": "5E9EA0", "7FAE98": "5F9C82",
        "B5D49A": "7BA14A", "5F9E92": "3E8A7C", "557C6B": "86AF9C",
        "5C8A6C": "7FB08F", "9A6A82": "CFA0B8", "A5975F": "CDBF80",
        "A86A66": "E0A09A",
    },
}

# Terminal neutrals that need to be set directly in light mode.
LIGHT_TERMINAL = {
    "terminal.ansi.black": "#2C3F35", "terminal.ansi.bright_black": "#5C6E60",
    "terminal.ansi.dim_black": "#1C2A22", "terminal.ansi.white": "#8E9F8F",
    "terminal.ansi.bright_white": "#6F8575", "terminal.ansi.dim_white": "#B5B49A",
}

HEX = re.compile(r"#([0-9A-Fa-f]{6})([0-9A-Fa-f]{2})?(?![0-9A-Fa-f])")


def remap(style, mapping):
    """Replace 6-digit hex colors (keeping any alpha suffix) using mapping."""
    text = json.dumps(style)
    text = HEX.sub(lambda m: "#" + mapping.get(m.group(1).upper(), m.group(1))
                   + (m.group(2) or ""), text)
    return json.loads(text)


def variant(style, palette, appearance, level):
    """Return the style for an appearance and contrast level."""
    if appearance == "dark":
        return remap(style, DARK_LEVELS[level])
    mapping = {**LIGHT_SURFACES[level], **LIGHT_TEXT, **LIGHT_ACCENTS[palette]}
    out = remap(style, mapping)
    out.update(LIGHT_TERMINAL)
    return out


STYLES = {"regular": lambda s: s, "material": material, "blur": blur}


def main():
    base = json.loads((ROOT / "src" / "base.json").read_text())
    themes_dir = ROOT / "themes"
    themes_dir.mkdir(exist_ok=True)
    for old in themes_dir.glob("*.json"):
        old.unlink()
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)

    names = []
    for label, build in STYLES.items():
        out = {"$schema": base["$schema"], "name": f"{base['name']} ({label})",
               "author": base["author"], "themes": []}
        for theme in base["themes"]:
            palette = theme["name"]
            for appearance in ("dark", "light"):
                for level in ("hard", "medium", "soft"):
                    style = variant(build(theme["style"]), palette, appearance, level)
                    name = f"{palette} {appearance.title()} {level.title()} ({label})"
                    out["themes"].append(
                        {"name": name, "appearance": appearance, "style": style})
                    names.append(name)
        (themes_dir / f"osaka-jade-{label}.json").write_text(
            json.dumps(out, indent=2, ensure_ascii=False) + "\n")

    for theme in base["themes"]:
        for appearance in ("dark", "light"):
            style = variant(theme["style"], theme["name"], appearance, "medium")
            slug = theme["name"].lower().replace("osaka jade ", "")
            (assets / f"palette-{slug}-{appearance}.svg").write_text(
                palette_svg({"style": style}))
    print(len(names), "themes in", len(STYLES), "files")


if __name__ == "__main__":
    main()
