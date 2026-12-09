# Osaka Jade for [Zed](https://zed.dev)

Themes for the [Zed](https://zed.dev) editor built on the [Osaka Jade](https://github.com/omacom/omarchy/tree/master/themes/osaka-jade) palette from Omarchy.

## Variants

36 themes: 2 palettes × 2 appearances × 3 contrast levels × 3 styles. Names follow `Osaka Jade <palette> <appearance> <level> (<style>)`, for example **Osaka Jade Vivid Dark Medium (regular)**.

| Option | Values |
|---|---|
| Palette | **Vivid** (original, saturated) · **Pastel** (softer accents) |
| Appearance | `Dark` · `Light` (cream background with dark green text) |
| Contrast | `Hard` (more contrast between surfaces and text) · `Medium` (default) · `Soft` |
| Style | `regular` (panels a different shade from the editor) · `material` (flat, chrome matches the editor, darker borders) · `blur` (`material` with a transparent editor and translucent surfaces, for Zed's blurred window background) |

The themes are split into one file per style: `themes/osaka-jade-regular.json`, `-material.json` and `-blur.json`.

## Syntax style

| Style | Applied to |
|---|---|
| **Bold** | functions, constructors, enums, class definitions, constants, booleans, escapes, headings |
| *Italic* | comments, keywords, types, interfaces, namespaces, parameters, attributes, builtins, special variables (`self`/`this`), labels, links |
| Plain | strings, numbers, properties, operators, punctuation |

## Install

Dev extension: Zed → `zed: install dev extension` → pick this folder.

Or copy only the theme:

```sh
mkdir -p ~/.config/zed/themes && cp themes/*.json ~/.config/zed/themes/
```

Then select e.g. **Osaka Jade Vivid Dark Medium (regular)** via `theme selector: toggle`.

## Palette

### Vivid

![Osaka Jade Vivid dark](assets/palette-vivid-dark.svg)
![Osaka Jade Vivid light](assets/palette-vivid-light.svg)

### Pastel

![Osaka Jade Pastel dark](assets/palette-pastel-dark.svg)
![Osaka Jade Pastel light](assets/palette-pastel-light.svg)

## Development

`src/base.json` is the source of truth for the two palettes. `generate.py` expands it into the files in `themes/` and the palette previews in `assets/`. Do not edit the generated files directly.

```sh
python3 generate.py
```

The `blur` styles use Zed's blurred window background, which is supported on macOS and some Linux compositors.
