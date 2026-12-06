# Clean source and attribution

Clean is a flat, dark 16:9 theme by Bypus. It was first made for the USVC fork
in November 2026 and is adapted here as a theme-only package for USCE: it sets
a 1067 by 600 canvas with `ScreenW` and `ScreenH` and needs no engine change.

- Original source: [USVC commit e042006](https://github.com/Bypus/USVC/commit/e042006c5f4f00613acabe301fd186c2ca239de3),
  extended up to [USVC commit 5d3e0bb](https://github.com/Bypus/USVC/commit/5d3e0bbad220316a9df9b657eb0d5a86b70494ca)
  (`game/themes/Clean*` and `tools/theme-clean/generate.py`).
- The theme definition, skins and generator were written with the help of
  Claude Code (AI assistance). No AI image generation was used.

## Textures

Every texture in this folder is drawn from simple shapes by
[`source/generate.py`](source/generate.py): rounded rectangles, capsules,
gradients, a Gaussian blur and seeded noise (Pillow). No photograph, icon,
font glyph or other external image is used as input. Running the script
reproduces the committed files:

```text
python3 Clean/source/generate.py
```

| Files | What they are |
| --- | --- |
| `[bg-main]*.jpg` | Backgrounds of the four skins: dark vertical gradient, two blurred color glows and fine grain. |
| `[main]button*.png`, `[main]mainBar*.png`, `[main]selectbg*.png` | Rounded buttons and select slides, one texture per button size. |
| `[main]songSelection*.png`, `[helper]*.png`, `[interface]*.png`, `[menu]popUpFG.png` | Song selection card, arrows and rows, popup panels and highlights. |
| `[party]roundBG*.png` | Party round screen: round table, round title and description bar. |
| `[special]bar*.png` | Bottom bar. |
| `[sing]*.png` | Notes, lyrics and time bars, score box and rating popup. |
| `[score]*.png` | Score screen bars, column and legend boxes. |

## Inherited assets

Clean inherits Modern (`BaseTheme = Modern`). The layouts and textures that
Clean does not replace, including the Jukebox textures referenced through
`../Modern/` in the skins, remain governed by Modern's existing notices (see
[Modern's asset notices](../Modern/ASSET-NOTICES.md) and the
[artwork records](../ARTWORK-PROVENANCE.md)). The skins keep the Tango icon
credit comment of Modern's skin. Key hints in the bottom bar are drawn by the
game with its own fonts.

## License

The Clean theme definition, skins, generator and generated textures are
available under the terms of the
[GNU General Public License, version 2](LICENSE).
