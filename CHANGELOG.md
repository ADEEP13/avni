# Changelog

All notable changes to the AVNI specification are documented here.

## v0.1.3 — IANA submission candidate

- **Test vectors:** fix P4 expected grid; inline all negatives N1–N19 with
  line numbers and classes; add P6 (overwritten-key removal), P7 (no
  trailing newline), N20 (palette EOF mid-entries).
- **§5.1:** define precedence between `structure` and `syntax` for
  unexpected tokens; define missing-directive-at-EOF behavior.
- **§5.4:** known directive where a palette entry is expected → `structure`.
- **§5.5, §5.6:** per-line check order for palette entries and grid/patch rows.
- **§5.3:** `size 0x5` is a `bounds` error.
- **§6:** specify coordinate origin, row-major layout, byte order, straight alpha.
- **§7:** recompute `palette N`; "unused" evaluated on the baked grid.
- **§8:** `N` and `<class>` normative; `<message>` advisory.
- **§2, §8:** missing final newline accepted.
- **§3, §4:** keyword folding ASCII-only; `x` in `size` is lowercase only.
- **§5.2:** forbid C0 controls (except TAB) and DEL in metadata.
- **Freeze policy:** v0.1.3 is the freeze point for `avni/1`. Any later
  grammar-breaking change MUST use `avni/2`.

## v0.1.2 — never publicly released

- Test vector fixes.
- Required whitespace separators (`ws1`).
- Canonical-form claim corrected.
- EOF / extra-row / extent-line rules.
- `palette N ≤ 91`.
- UTF-8 and non-ASCII key errors.
- `bounds` class.
- Status set to draft.

## v0.1.1 — never publicly released

- `palette N` (count-based termination).
- Ban `-` as a key.
- Full order / multiplicity / termination rules.
- Standardized error format with five classes.
- Canonical-form clarifications.
- Integer rules.

## v0.1 — never publicly released

- Initial draft.
