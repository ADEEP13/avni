# IANA Media Type Registration — `application/vnd.avni`

Paste this into https://www.iana.org/form/media-types

---

Type name: application

Subtype name: vnd.avni

Required parameters: N/A

Optional parameters: N/A

Encoding considerations: 8bit (UTF-8 text; no binary encoding required)

Security considerations:

  AVNI is a data-only format containing no executable code. Parsers
  MUST validate that declared grid dimensions match actual row counts
  and widths, that every cell references a key present in the palette,
  and that patch origins and extents fall within document bounds, to
  prevent out-of-bounds writes and resource exhaustion. The format
  defines no inclusion, reference, or scripting mechanism. See §10 of
  the specification for the full normative security requirements.

Interoperability considerations: N/A

Published specification:

  https://github.com/ADEEP13/avni/blob/v0.1.3/spec/avni-1.md

Applications that use this media type:

  AVNI Pixel Grid Format — programmatic image generation libraries,
  region-based image editing tools, and version control systems for
  diffable image assets.

Fragment identifier considerations: N/A

Restrictions on usage: None

Author: Adeep AG <hello@adeep.com>

Change controller: Adeep AG
