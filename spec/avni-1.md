# AVNI Image Format — Specification v0.1.3

- **Version:** avni/1
- **File extension:** `.avni`
- **Media type:** `application/vnd.avni` (registration pending)
- **Encoding:** UTF-8, 8-bit clean, no BOM
- **Status:** draft, pending IANA registration

## 1. Scope

AVNI is a text-native image format for small, flat, low-color images:
icons, sprites, diagrams, UI mockups, and test fixtures. It is not a
replacement for raster formats and does not target photographs,
gradients, animation, or large canvases.

The format is data-only. It contains no executable code.

## 2. Identification

A valid AVNI document:

- starts with the ASCII bytes `avni/1` on the first line
- uses LF or CRLF line endings
- is encoded as valid UTF-8 with no BOM

Any parser MUST reject a document whose first line is not exactly
`avni/1` (after stripping one trailing CR).

The final line MAY omit its line ending. Parsers MUST accept a document
whose last line has no newline. Canonical form always ends with exactly
one newline (§7).

## 3. Terminology

- **key** — a single ASCII printable character (U+0020..U+007E) used in
  palette and grid. MUST NOT be whitespace, `#`, `/`, or `-`.
  Non-ASCII characters are never valid keys.
- **color** — `#RRGGBB`, `#RRGGBBAA`, or `-` (transparent).
- **baked grid** — the grid produced after applying all `patch`
  directives in document order. Rendering is defined in terms of the
  baked grid only.
- **line number** — 1-based, counting from the first line of the file.
  A final line without a line ending still counts as a line.
- **directive** — one of the directive keywords defined in §4 and §5:
  `name`, `description`, `author`, `license`, `size`, `palette`,
  `grid`, `patch`.
- **known directive** — a directive as defined above. Reserved names
  (§9) and any other word are *not* known directives.
- **ASCII case folding** — keyword matching folds only A–Z to a–z.
  No Unicode case folding is performed.

Note: the reserved directive name `line` (in §9) does not collide with
the `line N:` prefix used in error messages, because directives are
line-leading tokens and error messages are not part of document syntax.

## 4. Syntax (EBNF)

    document        = magic, { ( directive | comment | blank ) } ;
    magic           = "avni/1", newline ;

    directive       = metadata-dir | size-dir | palette-dir
                    | grid-dir | patch-dir ;

    metadata-dir    = name-dir | description-dir
                    | author-dir | license-dir ;

    name-dir        = "name",        ws1, text1, ws, newline ;
    description-dir = "description", ws1, text1, ws, newline ;
    author-dir      = "author",      ws1, text1, ws, newline ;
    license-dir     = "license",     ws1, text1, ws, newline ;

    size-dir        = "size",    ws1, int, "x", int, ws, newline ;

    palette-dir     = "palette", ws1, int, ws, newline,
                      { palette-entry } ;
    palette-entry   = ws, key, ws1, color, ws, newline ;

    grid-dir        = "grid", ws, newline, { grid-row } ;
    grid-row        = ws, key, { key }, ws, newline ;

    patch-dir       = "patch", ws1, int, ws1, int, ws1, int, ws1, int,
                      ws, newline, { patch-row } ;
    patch-row       = ws, key, { key }, ws, newline ;

    comment         = ws, "//", text, newline ;
    blank           = ws, newline ;

    key             = ascii-printable - (ws | "#" | "/" | "-") ;
    color           = "#", hex, hex, hex, hex, hex, hex, [ hex, hex ]
                    | "-" ;
    hex             = "0".."9" | "a".."f" | "A".."F" ;
    int             = "0" | ( "1".."9", { "0".."9" } ) ;
    text            = { any-char - newline } ;
    text1           = ( any-char - newline - ws ), { any-char - newline } ;
    ws              = { " " | "\t" } ;
    ws1             = ( " " | "\t" ), { " " | "\t" } ;
    newline         = "\n" | "\r\n" ;
    ascii-printable = %x20-7E ;

**The prose rules in §5 are normative wherever the grammar is looser.**
In particular, the grammar cannot express count-based termination
(`palette N`, `H` rows) or the required directive order; §5.1 governs.
The final `newline` of the document MAY be omitted (§2).

Comment and blank lines MAY appear between directives and are ignored
by parsers. They MUST NOT appear inside `palette`, `grid`, or `patch`
blocks. Inside those blocks, every line is data.

Directive keywords are case-insensitive on input (ASCII folding only;
`GRID` = `grid`). Canonical form is always lowercase. The `x` in
`size WxH` MUST be lowercase. Palette keys are case-sensitive (`r` and
`R` are distinct keys).

## 5. Directives

### 5.1 Order, multiplicity, and termination

Directives MUST appear in this order:

1. `avni/1` magic — line 1, exactly once
2. metadata (`name`, `description`, `author`, `license`) — 0 or 1 each,
   any order among themselves, all before `size`
3. `size` — exactly once
4. `palette` — exactly once
5. `grid` — exactly once
6. `patch` — 0 or more, each after `grid`, in document order

**Termination:** `palette` terminates after exactly N entries
(declared by `palette N`). `grid` terminates after exactly H rows.
`patch` terminates after exactly its own H rows. No block is
terminated by keyword detection. The line after a completed block MUST
be a comment, a blank line, a directive permitted at that point, or
EOF where §5.5/§5.6 allow it.

**Unexpected tokens at a directive position.** When the parser expects
a directive and the line's first token is not acceptable there:

1. If the token is a *known directive* (ASCII-case-insensitively) that
   is out of order or duplicated, the error is
   `structure` (e.g. `duplicate 'size' directive`,
   `expected 'size', got 'palette'`).
2. Otherwise (reserved names, extra rows, any other word), the error is
   `syntax: unknown directive '<tok>'`, where `<tok>` is the token as
   written in the input.

**`patch` before `grid`.** A `patch` directive occurring before the
`grid` directive has been parsed is a `structure` error.

**Missing directives and truncation.** If EOF is reached while a
required directive is missing, or mid-block (palette with fewer than N
entries, grid or patch with fewer than H rows), the error is
`structure: unexpected end of file`, reported at line N = (last line
number) + 1. A missing required directive may use the message
`missing '<directive>'` with the same line and class.

### 5.2 `name`, `description`, `author`, `license`

Freeform single-line text, at least one non-whitespace character.
`text1` may contain `//`; only a line that *begins* with `//` (after
optional whitespace) is a comment. So `name foo // bar` has the value
`foo // bar`.

The value MUST NOT contain C0 control characters other than TAB, nor
DEL (U+007F). In particular, a CR not forming part of the line-ending
CRLF is a `syntax` error. (Comments are not subject to this rule.)

Canonical form trims leading and trailing whitespace from the value;
internal text (including any `//`) is preserved.

### 5.3 `size WxH`

`W` and `H` are integers with no leading zeros (`syntax` error on a
leading zero). `W ≥ 1` and `H ≥ 1`; zero is a `bounds` error
(`dimension must be ≥ 1`). `W × H` MUST NOT exceed 2³¹ − 1
(`bounds: dimensions exceed limit`).

### 5.4 `palette N`

`N` is an integer, no leading zeros, `1 ≤ N ≤ 91` (`bounds` error
outside this range, including `palette 0`). 91 is the number of usable
keys: ASCII printable minus whitespace, `#`, `/`, and `-`.

Followed by exactly `N` palette entries, one per line. Each entry is
`<key> ws1 <color>`. Check order within an entry: key validity
(`syntax`), separator (`syntax`), color literal (`syntax`), then
duplicate key (`palette`, reported at the duplicate's line). A blank or
comment line where an entry is expected is a `syntax` error. A *known
directive* where an entry is expected is a `structure` error.

If EOF is reached before `N` entries have been read, the error is
`structure: unexpected end of file` at line N = (last line number) + 1.

After `N` entries, the next line MUST be `grid`, a comment, or blank.

Colors are normalized in canonical form to lowercase 8-digit
`#rrggbbaa`: `#e63946` → `#e63946ff`, `#E63946` → `#e63946ff`,
`-` → `#00000000`.

### 5.5 `grid`

Followed by exactly `H` rows. Each row MUST be exactly `W` keys after
stripping leading and trailing whitespace.

**Row check order** (first failing check is the reported error):

1. non-ASCII character → `syntax`
2. internal whitespace → `syntax`
3. forbidden key character (`#`, `/`, `-`) → `syntax`
4. cell count ≠ W (including an empty row) → `bounds`
5. key not in the palette → `palette`

After `H` rows, the next line MUST be `patch`, a comment, a blank line,
or EOF. Any other token follows the rule in §5.1 (`structure` if a known
directive, else `syntax: unknown directive`).

### 5.6 `patch X Y W H`

`X`, `Y`, `W`, `H` are integers, no leading zeros (`syntax`). `W` and
`H` MUST be positive (`≥ 1`). The region MUST be fully inside the
canvas: `0 ≤ X`, `X + W ≤ width`, `0 ≤ Y`, `Y + H ≤ height`.
Arithmetic MUST be overflow-safe. Violations are `bounds` errors.

Followed by exactly `H` rows, each exactly `W` keys, checked in the
same order as §5.5.

Patches are applied in document order, after the base grid is read.
Multiple patches may overlap; later patches win.

**Error line reporting:** extent errors (region out of canvas) report
the line of the `patch` directive. Row errors (wrong width, unknown
key) report the row's own line.

## 6. Baking and rendering

The **baked grid** is the result of applying every `patch` directive in
order to the base grid.

**Pixel layout.** The rendered image is a buffer of `width × height × 4`
bytes. Origin is top-left; X increases rightward, Y downward; storage
is row-major (row 0 first). Each pixel is 4 bytes in the order R, G, B,
A, with straight (non-premultiplied) alpha. Each baked cell is mapped
to its palette color; a 6-digit color has A = `ff`; `-` is
`00 00 00 00`.

Rendering MUST be deterministic: the same baked grid and palette
always produce the same pixel buffer.

## 7. Canonical form

A **canonical** AVNI document is:

- magic on line 1
- metadata in this order, when present:
  `name`, `description`, `author`, `license`
- metadata text trimmed of leading and trailing whitespace
- `size` before `palette` before `grid`
- `palette N` where N is the number of entries remaining **after**
  unused entries are removed
- palette entries sorted by key, ASCII order
- colors in lowercase 8-digit `#rrggbbaa` form
- all `patch` directives applied to the grid (none remain)
- **unused palette entries removed**, where "unused" is computed on the
  *baked* grid (a key that appears only in cells later overwritten by
  patches is unused)
- comments and blank lines removed
- lowercase directive keywords
- LF line endings
- exactly one trailing newline

Canonical form is a **pure function of the baked grid, the palette
(including key names), and the metadata**. Two documents that share
those three inputs MUST produce byte-identical canonical output.

It is **not** a pure function of the rendered image. Two documents
that render to the same pixels may produce different canonical forms
if they use different keys for the same color, or differ in metadata.
This specification does not define key normalization.

Authoring form (with `patch` directives intact) is what is stored in
version control; it encodes the edit history. Both forms render
identically.

## 8. Conformance

A **conforming parser** MUST:

- reject a document whose first line is not exactly `avni/1`
- reject documents that are not valid UTF-8
- reject unknown directives, including all reserved names in §9,
  case-insensitively
- reject non-ASCII characters inside palette keys, grid rows, or
  patch rows
- reject out-of-order, duplicate, or missing directives per §5.1
- validate row counts, row widths, palette key membership, and patch
  bounds before allocating pixel buffers
- validate integers per §5.3 and §5.6 (no leading zeros, overflow-safe,
  within `[0, 2³¹ − 1]`)
- accept a final line with no line ending
- report the first error only (parsers MAY report more, but MUST NOT
  continue past the first)

**Error format.** All errors MUST take the form:

    line N: <class>: <message>

`N` and `<class>` are **normative**: conformance tests compare them
exactly. `<message>` is **advisory**; the messages shown in this
document are recommended, not required.

`<class>` is one of:

| Class | Meaning | Example |
|---|---|---|
| `version` | magic/version mismatch | `line 1: version: expected 'avni/1'` |
| `syntax` | token/parse failure, invalid UTF-8, non-ASCII key, forbidden key character, leading-zero integer, internal row whitespace, control character in metadata, unknown directive | `line 5: syntax: expected color, got 'foo'` |
| `structure` | order, multiplicity, termination, unexpected EOF | `line 7: structure: duplicate 'size' directive` |
| `bounds` | dimension, row width, or patch out of range; size/palette caps | `line 8: bounds: row 0 has 3 cells, expected 8` |
| `palette` | unknown or duplicate key | `line 12: palette: unknown key 'z'` |

Invalid UTF-8 is reported at the line containing the first invalid byte.

A **conforming renderer** MUST accept any valid document, produce the
same pixel buffer for canonical and authoring forms, and not mutate
the source document.

A **conforming serializer** MUST produce canonical form and produce
byte-identical output for byte-identical baked state.

## 9. Reserved directives

The following directive names are reserved. A v0.1.3 parser MUST
reject them with `line N: syntax: unknown directive '<kw>'`,
case-insensitively (so `SET`, `Fill`, `CHECKSUM`, etc. are also
rejected):

    set  fill  swap
    fingerprint  checksum  signature
    cell  layer  tile  include  map  line  rect  frame

They are reserved for future versions. A document whose magic is
`avni/2` (or any version other than `avni/1`) MUST be rejected at
line 1 with `line 1: version: expected 'avni/1'`.

## 10. Security considerations

AVNI is a data-only format. It contains no executable code and defines
no scripting, inclusion, or reference mechanism in v0.1.3.

Parsers MUST:

- validate all declared dimensions, row counts, and row widths *before*
  allocating pixel buffers, to prevent resource exhaustion
- validate that every key used in `grid` and `patch` exists in the
  palette, to prevent out-of-bounds palette lookups
- validate that every `patch` origin and extent falls within the
  canvas, with overflow-safe arithmetic, to prevent out-of-bounds
  grid writes
- reject documents whose declared `size` exceeds an
  implementation-defined maximum (`bounds` error). Implementations
  SHOULD support at least 512×512; they MAY support more.
- reject any integer outside `[0, 2³¹ − 1]` with
  `line N: syntax: integer out of range`
- reject `W × H` greater than `2³¹ − 1` with
  `line N: bounds: dimensions exceed limit`
- reject `palette N` with `N > 91` with
  `line N: bounds: palette size exceeds 91 usable keys`

Renderers MUST NOT interpret palette color strings as anything other
than color literals. No expression evaluation is permitted.

The format does not provide authenticity, integrity, or non-repudiation
guarantees in v0.1.3.

## 11. Test vectors

Line numbers below are 1-based. For negative vectors the expected
result is `line N: <class>`; messages are advisory.

### 11.1 Positive vectors

#### P1 — Solid 2×2

    avni/1
    size 2x2
    palette 1
    r #ff0000
    grid
    rr
    rr

Expected: 2×2 opaque `#ff0000`.

#### P2 — Patch onto empty 3×3

    avni/1
    size 3x3
    palette 2
    . -
    b #0000ff
    grid
    ...
    ...
    ...
    patch 1 1 1 1
    b

Expected baked grid: `...` / `.b.` / `...`

#### P3 — Palette normalization

    avni/1
    size 1x1
    palette 1
    r #E63946
    grid
    r

Expected canonical color: `#e63946ff`.

#### P4 — Overlapping patches, later wins

    avni/1
    size 3x3
    palette 2
    . -
    r #ff0000
    grid
    ...
    ...
    ...
    patch 0 0 2 2
    rr
    rr
    patch 1 1 2 2
    ..
    .r

Expected baked grid: `rr.` / `r..` / `..r`

#### P5 — Canonical round-trip with patches and mixed case

Authoring:

    avni/1
    name heart
    description Red heart
    author Adeep AG
    size 4x3
    palette 3
    . -
    R #E63946
    d #9D0208
    grid
    .RR.
    RddR
    .RR.
    patch 1 1 2 1
    RR

Expected canonical:

    avni/1
    name heart
    description Red heart
    author Adeep AG
    size 4x3
    palette 2
    . #00000000
    R #e63946ff
    grid
    .RR.
    RRRR
    .RR.

#### P6 — Key used only in overwritten cells is removed

Authoring:

    avni/1
    size 2x1
    palette 2
    a #ff0000
    b #0000ff
    grid
    ab
    patch 1 0 1 1
    a

Expected canonical:

    avni/1
    size 2x1
    palette 1
    a #ff0000ff
    grid
    aa

#### P7 — No trailing newline accepted

The document of P1 with the final `\n` after the last `rr` omitted is
valid and renders identically.

### 11.2 Negative vectors

#### N1 — Row too short  →  `line 6: bounds`

    avni/1
    size 3x3
    palette 1
    r #ff0000
    grid
    rr
    rr
    rr

#### N2 — Patch out of bounds  →  `line 8: bounds`

    avni/1
    size 2x2
    palette 1
    r #ff0000
    grid
    rr
    rr
    patch 1 1 2 2
    rr
    rr

#### N3 — Unknown palette key  →  `line 6: palette`

    avni/1
    size 2x2
    palette 1
    r #ff0000
    grid
    rg
    rr

#### N4 — Empty palette  →  `line 3: bounds`

    avni/1
    size 1x1
    palette 0
    grid
    r

#### N5 — Duplicate palette key  →  `line 5: palette`

    avni/1
    size 1x1
    palette 2
    r #ff0000
    r #00ff00
    grid
    r

#### N6 — Palette before size  →  `line 2: structure`

    avni/1
    palette 1
    r #ff0000
    grid
    r
    size 1x1

#### N7 — Duplicate size  →  `line 3: structure`

    avni/1
    size 1x1
    size 1x1
    palette 1
    r #ff0000
    grid
    r

#### N8 — Reserved directive  →  `line 7: syntax`

    avni/1
    size 1x1
    palette 1
    r #ff0000
    grid
    r
    swap r R

#### N9 — Internal whitespace in row  →  `line 6: syntax`

    avni/1
    size 2x2
    palette 1
    r #ff0000
    grid
    r r
    rr

#### N10 — Leading-zero integer  →  `line 2: syntax`

    avni/1
    size 02x2
    palette 1
    r #ff0000
    grid
    rr
    rr

#### N11 — Truncated grid  →  `line 7: structure`

    avni/1
    size 2x2
    palette 1
    r #ff0000
    grid
    rr

#### N12 — Missing palette and grid  →  `line 3: structure`

    avni/1
    size 2x2

#### N13 — Non-ASCII character in a grid row  →  `line 6: syntax`

    avni/1
    size 2x1
    palette 1
    r #ff0000
    grid
    ré

#### N14 — Zero dimension  →  `line 2: bounds`

    avni/1
    size 0x5
    palette 1
    r #ff0000
    grid

#### N15 — Known directive misplaced after grid  →  `line 7: structure`

    avni/1
    size 1x1
    palette 1
    r #ff0000
    grid
    r
    size 1x1

#### N16 — Extra grid row  →  `line 7: syntax`

    avni/1
    size 1x1
    palette 1
    r #ff0000
    grid
    r
    r

#### N17 — Wrong version  →  `line 1: version`

    avni/2
    size 1x1
    palette 1
    r #ff0000
    grid
    r

#### N18 — Palette size over cap  →  `line 3: bounds`

    avni/1
    size 1x1
    palette 92
    r #ff0000
    grid
    r

#### N19 — Metadata after size  →  `line 3: structure`

    avni/1
    size 1x1
    name late
    palette 1
    r #ff0000
    grid
    r

#### N20 — Palette EOF mid-entries  →  `line 6: structure`

    avni/1
    size 1x1
    palette 3
    r #ff0000
    g #00ff00

(EOF after line 5; palette declared 3, has 2.)

## 12. Reference implementation

`reference/avni.py` — MIT. At `https://github.com/ADEEP13/avni/releases/tag/v0.1.3` 

## 13. IANA considerations

See the media type registration for `application/vnd.avni` in
`spec/registration.md`.

## 14. Change log

See `CHANGELOG.md`.
