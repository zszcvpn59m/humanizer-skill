#!/usr/bin/env python3
"""Build release/humanizer.zip for upload to claude.ai (Customize, Skills).

The zip holds one top-level folder, humanizer/, with SKILL.md, the reference
files and the scripts. Tests and Python caches are left out. Entries are
sorted and carry a fixed timestamp, so an unchanged skill gives a
byte-identical zip.

Usage: python3 projects/humanizer/build_zip.py [--out PATH]
"""
import argparse
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "plugin", "skills", "humanizer")
DEFAULT_OUT = os.path.join(HERE, "release", "humanizer.zip")
FIXED_TIME = (2026, 11, 30, 0, 0, 0)
SKIP_DIRS = {"tests", "__pycache__"}
SKIP_SUFFIXES = (".pyc", ".pyo")


def files_to_pack():
    for root, dirs, files in os.walk(SKILL):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if name.startswith(".") or name.endswith(SKIP_SUFFIXES):
                continue
            yield os.path.join(root, name)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    if not os.path.isfile(os.path.join(SKILL, "SKILL.md")):
        sys.exit("SKILL.md not found in " + SKILL)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    count = 0
    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files_to_pack():
            arc = "humanizer/" + os.path.relpath(path, SKILL).replace(os.sep, "/")
            info = zipfile.ZipInfo(arc, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(path, "rb") as fh:
                zf.writestr(info, fh.read())
            count += 1
    print("wrote %s (%d files, %d bytes)" % (args.out, count, os.path.getsize(args.out)))


if __name__ == "__main__":
    main()
