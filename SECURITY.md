# Security Policy

## Reporting a vulnerability

Open a private security advisory at
`https://github.com/ADEEP13/avni/security/advisories/new`, or email
`hello@adeep.com` with subject line `[avni security]`.

Do not open a public issue for parser crashes, unbounded resource use,
or memory safety bugs.

## Scope

AVNI is a data format. The parser is the attack surface. Conforming
parsers MUST enforce the limits in §10 of the spec:

- dimensions validated before pixel-buffer allocation
- palette key membership checked before lookup
- patch bounds validated with overflow-safe arithmetic
- `W × H ≤ 2³¹ − 1`
- `N ≤ 91` for palette size
- all integers within `[0, 2³¹ − 1]`

The reference implementation (`reference/avni.py`) is the current
conformance reference. It is not hardened for hostile input beyond
what §10 requires. Do not run it against untrusted files in
production without a sandbox.

## What is out of scope

- Malicious `.avni` files that render to a valid image but exploit
  the *renderer's* dependencies (e.g. a PIL bug). Report those to the
  dependency, not here.
- Resource exhaustion beyond §10 limits. The spec allows large
  images up to the implementation-defined cap; that is a policy
  choice, not a vulnerability.
- The format does not claim authenticity or integrity in v0.1.3.
  Do not file a "tampering" report against §10.

## Response

Initial acknowledgement within 72 hours. Coordinated disclosure
default of 90 days unless a fix lands sooner.
