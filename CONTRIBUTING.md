# Contributing

## What's most useful

1. **A second implementation.** A parser in JavaScript, Rust, Go, or
   any language other than Python that passes every vector in
   `tests/manifest.json`. Two implementations agreeing proves the
   spec is unambiguous. This is the single highest-value contribution.
2. **Bug reports on the spec.** Ambiguity, contradiction, missing rule.
3. **Test vectors.** Additional positive or negative vectors with a
   short rationale.

## What's not yet accepted

- Grammar changes. `avni/1` is frozen at v0.1.3. Grammar-breaking
  proposals must target `avni/2` and live in `spec/archive/` until
  adopted.
- New directives. All new directive names must come from the reserved
  list in §9 of the spec.

## Before you open a PR

- For spec changes: open an issue first with the exact section number
  and the proposed wording change.
- For code changes: run `python tests/run_tests.py` — all vectors must
  pass.
- For a second implementation: put it in `implementations/<lang>/` with
  a README stating how to run it against `tests/manifest.json`.

## Commit style

- `spec: <change>` for spec changes
- `ref: <change>` for the reference implementation
- `tests: <change>` for test vectors
- `impl/<lang>: <change>` for second implementations
- `docs: <change>` for README/CONTRIBUTING/SECURITY

## License

By contributing you agree that:
- Code contributions are licensed under MIT.
- Specification text contributions are licensed under CC-BY-4.0.
