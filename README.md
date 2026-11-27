# AVNI

**A text-native image format for small, flat, low-color images.**

Named for **V**aishnavi + **A**deep **A**G. Extension: `.avni`.
Media type: `application/vnd.avni` (registration pending).

<p align="center">
  <img src="examples/avni-mark.png" width="128" alt="AVNI mark">
</p>

<p align="center">
  <sub>This image is <a href="examples/avni-mark.avni">examples/avni-mark.avni</a> —
  a text file, 16 lines long, editable in any editor.</sub>
</p>

## What it is

An AVNI file is an image stored as UTF-8 text: a declared size, a palette
of colors keyed by single characters, and a grid of those characters.
Rendering is deterministic. Editing is a text edit. `git diff` shows
exactly which pixels changed.

```
avni/1
name heart
size 8x7
palette 3
. -
r #e63946
d #9d0208
grid
.rr..rr.
rddrrddr
rddddddr
rddddddr
.rddddr.
..rddr..
...rr...
```

## What it isn't

- Not a PNG replacement. Not for photos, gradients, animation, or large canvases.
- Not a vector format. Every cell is a pixel.
- Not executable. Data-only: no expressions, no includes, no scripting.

## Quick start

```
python reference/avni.py render examples/heart.avni heart.png
python reference/avni.py validate examples/heart.avni
python reference/avni.py encode icon.png icon.avni
python reference/avni.py bake examples/heart.avni
```

## Format

- **Spec:** [spec/avni-1.md](spec/avni-1.md) — v0.1.3, IANA submission candidate
- **Grammar:** [spec/grammar.ebnf](spec/grammar.ebnf) — machine-readable
- **Registration:** [spec/registration.md](spec/registration.md) — IANA template
- **Tests:** [tests/](tests/) — 27 vectors with [manifest.json](tests/manifest.json)
- **Reference implementation:** [reference/avni.py](reference/avni.py) — 1 file, MIT

## Design principles

1. **Line-oriented.** One directive per line. Errors reference a line.
2. **Count-terminated blocks.** `size WxH`, `palette N`, then exactly H grid
   rows and exactly H patch rows. No terminators, no keyword-sniffing.
3. **Deterministic.** Same text, same pixels, every time.
4. **Diffable.** Every edit is a text change.
5. **Data-only.** No eval, no imports, no expressions.

## Status

- Format: v0.1.3 draft, frozen for `avni/1`
- IANA registration: pending
- Implementations: 1 (reference)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The highest-value contribution is
a second implementation that passes every vector in `tests/manifest.json`.

## License

Code: [MIT](LICENSE). Specification text: [CC-BY-4.0](LICENSE-SPEC).
