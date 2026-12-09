#!/usr/bin/env python3
"""Builds themes/osaka-jade.json from src/base.json.

src/base.json holds the two palettes (Vivid, Pastel) in the "regular" style.
Each one is expanded into three styles: regular, material and blur.
Do not edit themes/osaka-jade.json directly; edit src/base.json and re-run.
"""
import copy
import json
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
    target = ROOT / "themes" / "osaka-jade.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("wrote", target, [t["name"] for t in out["themes"]])


if __name__ == "__main__":
    main()
