# Osaka Jade for Zed

Two dark Zed themes built on the [Osaka Jade](https://github.com/omacom/omarchy/tree/master/themes/osaka-jade) palette from Omarchy.

## Variants

Two palettes, each in three styles (6 themes in total):

| Palette | Description |
|---|---|
| **Osaka Jade Vivid** | the original, vivid palette |
| **Osaka Jade Pastel** | same background, with softer, pastel accents |

| Style | Description |
|---|---|
| `regular` | panels and chrome are a slightly different shade from the editor |
| `material` | flat: chrome matches the editor, with darker borders |
| `blur` | `material` with a transparent editor and translucent surfaces, for Zed's blurred window background |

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
mkdir -p ~/.config/zed/themes && cp themes/osaka-jade.json ~/.config/zed/themes/
```

Then select e.g. **Osaka Jade Vivid (regular)** via `theme selector: toggle`.

## Palette

| | Osaka Jade Vivid | Osaka Jade Pastel |
|---|---|---|
| bg | `#111c18` | `#111c18` |
| fg | `#C1C497` | `#C9CBA9` |
| accent | `#509475` | `#7FAE98` |
| teal | `#2DD5B7` | `#8FD9C8` |
| red | `#FF5345` | `#E8908A` |
| yellow | `#E5C736` | `#E3D095` |
| magenta | `#D2689C` | `#D69CBA` |

## Development

`src/base.json` is the source of truth for the two palettes. `generate.py` expands it into `themes/osaka-jade.json`. Do not edit the generated file directly.

```sh
python3 generate.py
```

The `blur` styles use Zed's blurred window background, which is supported on macOS and some Linux compositors.
