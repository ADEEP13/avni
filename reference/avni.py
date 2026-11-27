#!/usr/bin/env python3
"""avni.py — AVNI v0.1.3 reference implementation.

Usage:
    python avni.py validate FILE
    python avni.py bake FILE
    python avni.py render FILE OUT.png
    python avni.py encode IN.png OUT.avni
    python avni.py rgba FILE              # print sha256 of RGBA buffer
"""
import hashlib
import re
import sys
from pathlib import Path

MAGIC = "avni/1"
KNOWN_DIRECTIVES = {
    "name", "description", "author", "license",
    "size", "palette", "grid", "patch",
}
METADATA = {"name", "description", "author", "license"}
MAX_DIM = 2**31 - 1
MAX_PALETTE = 91


class AvniError(Exception):
    def __init__(self, line, cls, msg):
        self.line, self.cls, self.msg = line, cls, msg
        super().__init__(f"line {line}: {cls}: {msg}")


def valid_color(s):
    if s == "-":
        return True
    if len(s) not in (7, 9) or s[0] != "#":
        return False
    for ch in s[1:]:
        if ch not in "0123456789abcdefABCDEF":
            return False
    return True


def parse_color(s):
    if s == "-":
        return (0, 0, 0, 0)
    s = s.lstrip("#")
    if len(s) == 6:
        s += "ff"
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4, 6))


def normalize_color(s):
    if s == "-":
        return "#00000000"
    s = s.lstrip("#").lower()
    if len(s) == 6:
        s += "ff"
    return "#" + s


def _split_lines(text):
    if text.endswith("\n"):
        text = text[:-1]
    if text == "":
        return []
    return text.split("\n")


def _strip_cr(line):
    return line[:-1] if line.endswith("\r") else line


def _is_blank(s):
    return s.strip(" \t") == ""


def _is_comment(s):
    return s.strip(" \t").startswith("//")


def _first_token(line):
    stripped = line.strip(" \t")
    if not stripped:
        return ""
    return stripped.split()[0]


def _check_row(line, line_no, width):
    for ch in line:
        if ord(ch) > 0x7e or (ord(ch) < 0x20 and ch not in " \t"):
            raise AvniError(line_no, "syntax", "non-ASCII character in row")
    stripped = line.strip(" \t")
    for ch in stripped:
        if ch in " \t":
            raise AvniError(line_no, "syntax", "whitespace inside row")
    for ch in stripped:
        if ch in "#/-":
            raise AvniError(line_no, "syntax", f"forbidden key character '{ch}'")
    if len(stripped) != width:
        raise AvniError(
            line_no, "bounds",
            f"row has {len(stripped)} cells, expected {width}",
        )
    return stripped


def parse(text):
    if text.startswith("\ufeff"):
        raise AvniError(1, "syntax", "BOM not allowed")
    lines = [_strip_cr(l) for l in _split_lines(text)]
    n = len(lines)

    if n == 0 or lines[0] != MAGIC:
        raise AvniError(1, "version", f"expected '{MAGIC}'")

    doc = {
        "name": None, "description": None, "author": None, "license": None,
        "width": None, "height": None,
        "palette": {}, "grid": [], "patches": [],
    }
    metadata_seen = {k: False for k in METADATA}
    stage = "metadata"
    i = 1

    def line_no():
        return i + 1

    while i < n:
        raw = lines[i]
        if _is_blank(raw) or _is_comment(raw):
            i += 1
            continue
        tok = _first_token(raw)
        kw = tok.lower()
        stripped = raw.strip(" \t")

        # ---- METADATA ----
        if stage == "metadata":
            if kw in METADATA:
                if metadata_seen[kw]:
                    raise AvniError(line_no(), "structure",
                                    f"duplicate '{kw}' directive")
                rest = stripped[len(tok):]
                if not rest or rest[0] not in " \t":
                    raise AvniError(line_no(), "syntax",
                                    f"expected whitespace after '{kw}'")
                value = rest.strip(" \t")
                if not value:
                    raise AvniError(line_no(), "syntax",
                                    f"empty value for '{kw}'")
                for ch in value:
                    if (ord(ch) < 0x20 and ch != "\t") or ord(ch) == 0x7f:
                        raise AvniError(line_no(), "syntax",
                                        "control character in metadata")
                doc[kw] = value
                metadata_seen[kw] = True
                i += 1
                continue
            if kw == "size":
                stage = "size"
                continue
            if kw in KNOWN_DIRECTIVES:
                raise AvniError(line_no(), "structure",
                                f"expected 'size', got '{kw}'")
            raise AvniError(line_no(), "syntax", f"unknown directive '{tok}'")

        # ---- SIZE ----
        if stage == "size":
            if kw != "size":
                if kw in KNOWN_DIRECTIVES:
                    raise AvniError(line_no(), "structure", "missing 'size'")
                raise AvniError(line_no(), "syntax", f"unknown directive '{tok}'")
            rest = stripped[len(tok):]
            if not rest or rest[0] not in " \t":
                raise AvniError(line_no(), "syntax",
                                "expected whitespace after 'size'")
            args = rest.strip(" \t")
            m = re.match(r"^(\d+)x(\d+)$", args)
            if not m:
                raise AvniError(line_no(), "syntax", f"invalid size '{args}'")
            for s in (m.group(1), m.group(2)):
                if len(s) > 1 and s[0] == "0":
                    raise AvniError(line_no(), "syntax",
                                    "integer with leading zero")
            W, H = int(m.group(1)), int(m.group(2))
            if W < 1 or H < 1:
                raise AvniError(line_no(), "bounds", "dimension must be >= 1")
            if W * H > MAX_DIM:
                raise AvniError(line_no(), "bounds", "dimensions exceed limit")
            doc["width"], doc["height"] = W, H
            stage = "palette"
            i += 1
            continue

        # ---- PALETTE ----
        if stage == "palette":
            if kw != "palette":
                if kw in KNOWN_DIRECTIVES:
                    raise AvniError(line_no(), "structure", "missing 'palette'")
                raise AvniError(line_no(), "syntax", f"unknown directive '{tok}'")
            rest = stripped[len(tok):]
            if not rest or rest[0] not in " \t":
                raise AvniError(line_no(), "syntax",
                                "expected whitespace after 'palette'")
            args = rest.strip(" \t")
            if not re.match(r"^\d+$", args):
                raise AvniError(line_no(), "syntax",
                                f"invalid palette size '{args}'")
            if len(args) > 1 and args[0] == "0":
                raise AvniError(line_no(), "syntax",
                                "integer with leading zero")
            N = int(args)
            if not (1 <= N <= MAX_PALETTE):
                raise AvniError(line_no(), "bounds",
                                f"palette size must be 1..{MAX_PALETTE}")
            i += 1
            for _ in range(N):
                if i >= n:
                    raise AvniError(i + 1, "structure",
                                    "unexpected end of file")
                eline = lines[i]
                eline_no = i + 1
                if _is_blank(eline) or _is_comment(eline):
                    raise AvniError(eline_no, "syntax", "expected palette entry")
                etok = _first_token(eline)
                if etok.lower() in KNOWN_DIRECTIVES:
                    raise AvniError(eline_no, "structure",
                                    f"expected palette entry, got '{etok}'")
                estripped = eline.strip(" \t")
                m = re.match(r"^(\S+)([ \t]+)(\S+)$", estripped)
                if not m:
                    raise AvniError(eline_no, "syntax", "malformed palette entry")
                key, sep, color = m.group(1), m.group(2), m.group(3)
                if len(key) != 1:
                    raise AvniError(eline_no, "syntax",
                                    "palette key must be a single character")
                if key in " \t#/-" or ord(key) < 0x20 or ord(key) > 0x7e:
                    raise AvniError(eline_no, "syntax", f"invalid key '{key}'")
                if not valid_color(color):
                    raise AvniError(eline_no, "syntax", f"invalid color '{color}'")
                if key in doc["palette"]:
                    raise AvniError(eline_no, "palette",
                                    f"duplicate key '{key}'")
                doc["palette"][key] = color
                i += 1
            stage = "grid"
            continue

        # ---- GRID ----
        if stage == "grid":
            if kw != "grid":
                if kw in KNOWN_DIRECTIVES:
                    raise AvniError(line_no(), "structure", "missing 'grid'")
                raise AvniError(line_no(), "syntax", f"unknown directive '{tok}'")
            i += 1
            for r in range(doc["height"]):
                if i >= n:
                    raise AvniError(i + 1, "structure",
                                    "unexpected end of file")
                rline = lines[i]
                rline_no = i + 1
                row = _check_row(rline, rline_no, doc["width"])
                for ch in row:
                    if ch not in doc["palette"]:
                        raise AvniError(rline_no, "palette",
                                        f"unknown key '{ch}'")
                doc["grid"].append(row)
                i += 1
            stage = "patches"
            continue

        # ---- PATCHES ----
        if stage == "patches":
            if kw != "patch":
                if kw in KNOWN_DIRECTIVES:
                    raise AvniError(line_no(), "structure",
                                    f"'{kw}' after patch")
                raise AvniError(line_no(), "syntax", f"unknown directive '{tok}'")
            rest = stripped[len(tok):]
            if not rest or rest[0] not in " \t":
                raise AvniError(line_no(), "syntax",
                                "expected whitespace after 'patch'")
            args = rest.strip(" \t")
            m = re.match(r"^(\d+)\s+(\d+)\s+(\d+)\s+(\d+)$", args)
            if not m:
                raise AvniError(line_no(), "syntax",
                                f"invalid patch header '{args}'")
            parts = [m.group(j) for j in (1, 2, 3, 4)]
            for s in parts:
                if len(s) > 1 and s[0] == "0":
                    raise AvniError(line_no(), "syntax",
                                    "integer with leading zero")
            X, Y, W, H = (int(s) for s in parts)
            if W < 1 or H < 1:
                raise AvniError(line_no(), "bounds",
                                "patch dimension must be >= 1")
            if X + W > doc["width"] or Y + H > doc["height"]:
                raise AvniError(
                    line_no(), "bounds",
                    f"patch extent ({X},{Y},{W},{H}) exceeds canvas "
                    f"{doc['width']}x{doc['height']}",
                )
            rows = []
            i += 1
            for r in range(H):
                if i >= n:
                    raise AvniError(i + 1, "structure",
                                    "unexpected end of file")
                rline = lines[i]
                rline_no = i + 1
                row = _check_row(rline, rline_no, W)
                for ch in row:
                    if ch not in doc["palette"]:
                        raise AvniError(rline_no, "palette",
                                        f"unknown key '{ch}'")
                rows.append(row)
                i += 1
            doc["patches"].append(
                {"x": X, "y": Y, "w": W, "h": H, "rows": rows}
            )
            continue

    if stage == "metadata":
        raise AvniError(n + 1, "structure", "missing 'size'")
    if stage == "palette":
        raise AvniError(n + 1, "structure", "missing 'palette'")
    if stage == "grid":
        raise AvniError(n + 1, "structure", "missing 'grid'")
    return doc


def bake(doc):
    grid = [list(row) for row in doc["grid"]]
    for p in doc["patches"]:
        for dy, prow in enumerate(p["rows"]):
            for dx, ch in enumerate(prow):
                grid[p["y"] + dy][p["x"] + dx] = ch
    return ["".join(r) for r in grid]


def serialize(doc):
    baked = bake(doc)
    used = {ch for row in baked for ch in row}
    palette = {k: v for k, v in doc["palette"].items() if k in used}
    out = [MAGIC]
    for field in ("name", "description", "author", "license"):
        if doc[field] is not None:
            out.append(f"{field} {doc[field]}")
    out.append(f"size {doc['width']}x{doc['height']}")
    out.append(f"palette {len(palette)}")
    for k in sorted(palette):
        out.append(f"{k} {normalize_color(palette[k])}")
    out.append("grid")
    out.extend(baked)
    return "\n".join(out) + "\n"


def render_rgba(doc):
    baked = bake(doc)
    buf = bytearray()
    for row in baked:
        for ch in row:
            buf.extend(parse_color(doc["palette"][ch]))
    return bytes(buf)


def rgba_sha256(doc):
    return hashlib.sha256(render_rgba(doc)).hexdigest()


def render_png(doc, path):
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Pillow required: pip install Pillow")
    rgba = render_rgba(doc)
    img = Image.frombytes("RGBA", (doc["width"], doc["height"]), rgba)
    img.save(path)


def encode_png(png_path, out_path, max_colors=91, max_side=512):
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Pillow required: pip install Pillow")
    img = Image.open(png_path).convert("RGBA")
    W, H = img.size
    if W > max_side or H > max_side:
        raise SystemExit(f"refuse: {W}x{H} exceeds max {max_side}x{max_side}")
    colors = img.getcolors(max_colors + 1)
    if colors is None:
        raise SystemExit(f"refuse: more than {max_colors} unique colors")
    keys = ".rgybmcw0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    keys = "".join(c for c in keys if c not in "#/-")
    keymap, palette, rows = {}, {}, []
    px = img.load()
    for y in range(H):
        row = []
        for x in range(W):
            rgba = px[x, y]
            hexs = "#%02x%02x%02x%02x" % rgba
            if hexs not in keymap:
                if len(keymap) >= len(keys):
                    raise SystemExit("refuse: palette overflow")
                k = keys[len(keymap)]
                keymap[hexs] = k
                palette[k] = hexs
            row.append(keymap[hexs])
        rows.append("".join(row))
    doc = {
        "name": Path(png_path).stem, "description": None,
        "author": None, "license": None,
        "width": W, "height": H,
        "palette": palette, "grid": rows, "patches": [],
    }
    Path(out_path).write_text(serialize(doc))


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd, args = argv[1], argv[2:]
    try:
        if cmd == "validate" and len(args) == 1:
            parse(Path(args[0]).read_text(encoding="utf-8"))
            print("ok")
            return 0
        if cmd == "bake" and len(args) == 1:
            doc = parse(Path(args[0]).read_text(encoding="utf-8"))
            sys.stdout.write(serialize(doc))
            return 0
        if cmd == "render" and len(args) == 2:
            doc = parse(Path(args[0]).read_text(encoding="utf-8"))
            render_png(doc, args[1])
            return 0
        if cmd == "encode" and len(args) == 2:
            encode_png(args[0], args[1])
            return 0
        if cmd == "rgba" and len(args) == 1:
            doc = parse(Path(args[0]).read_text(encoding="utf-8"))
            print(rgba_sha256(doc))
            return 0
    except AvniError as e:
        print(e, file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f"file not found: {e.filename}", file=sys.stderr)
        return 1
    print(__doc__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
