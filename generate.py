#!/usr/bin/env python3
"""Builds themes/osaka-jade.json from src/base.json.

src/base.json holds the two palettes (Vivid, Pastel) in the "regular" style.
Each one is expanded into three styles: regular, material and blur.
Also writes SVG palette previews to assets/ for the README.
Do not edit generated files directly; edit src/base.json and re-run.
"""
import copy
import json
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
                   f'stroke="#23372B" stroke-width="1"/>')
        out.append(f'<text x="{x + chip_w / 2}" y="{pad + 74}" text-anchor="middle" '
                   f'font-size="11" fill="{fg}">{label}</text>')
        out.append(f'<text x="{x + chip_w / 2}" y="{pad + 90}" text-anchor="middle" '
                   f'font-size="10" fill="#53685B">{color.upper()}</text>')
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


STYLES = {"regular": lambda s: s, "material": material, "blur": blur}


def main():
    base = json.loads((ROOT / "src" / "base.json").read_text())
    out = {"$schema": base["$schema"], "name": base["name"],
           "author": base["author"], "themes": []}
    for theme in base["themes"]:
        for label, build in STYLES.items():
            out["themes"].append({
                "name": f"{theme['name']} ({label})",
                "appearance": theme["appearance"],
                "style": build(theme["style"]),
            })
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for theme in base["themes"]:
        slug = theme["name"].lower().replace("osaka jade ", "palette-")
        (assets / f"{slug}.svg").write_text(palette_svg(theme))
    target = ROOT / "themes" / "osaka-jade.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("wrote", target, [t["name"] for t in out["themes"]])


if __name__ == "__main__":
    main()
