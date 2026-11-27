#!/usr/bin/env python3
"""AVNI conformance test runner.

Modes:
  python run_tests.py              verify all vectors
  python run_tests.py --generate   create/overwrite .rgba.sha256 files
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "reference"))

from avni import AvniError, parse, rgba_sha256  # noqa: E402


def main(argv):
    generate = "--generate" in argv
    manifest = json.loads((HERE / "manifest.json").read_text())
    passed = failed = 0

    for v in manifest["vectors"]:
        path = HERE / "vectors" / v["file"]
        try:
            text = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            print(f"MISSING {v['file']}")
            failed += 1
            continue

        if v["kind"] == "valid":
            try:
                doc = parse(text)
                actual = rgba_sha256(doc)
            except AvniError as e:
                print(f"FAIL {v['file']}: expected valid, got {e}")
                failed += 1
                continue

            sha_path = HERE / "vectors" / v["sha256_file"]
            if generate:
                sha_path.write_text(actual + "\n")
                print(f"GEN  {v['sha256_file']} = {actual}")
                passed += 1
                continue

            if not sha_path.exists():
                print(f"FAIL {v['file']}: missing {v['sha256_file']} (run --generate)")
                failed += 1
                continue
            expected = sha_path.read_text().strip()
            if actual == expected:
                print(f"PASS {v['file']}")
                passed += 1
            else:
                print(f"FAIL {v['file']}: {actual} != {expected}")
                failed += 1

        else:  # invalid
            try:
                parse(text)
            except AvniError as e:
                if e.line == v["line"] and e.cls == v["class"]:
                    print(f"PASS {v['file']} ({e.line}:{e.cls})")
                    passed += 1
                else:
                    print(f"FAIL {v['file']}: expected {v['line']}:{v['class']}, "
                          f"got {e.line}:{e.cls} ({e.msg})")
                    failed += 1
            else:
                print(f"FAIL {v['file']}: expected {v['line']}:{v['class']}, "
                      f"no error raised")
                failed += 1

    print(f"\n{passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
