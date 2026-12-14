#!/usr/bin/env python3
"""Generate the second blind-test workflow from blind-test-v2.template.js.

The baseline rewrites of the first test (cases 01-11) are embedded byte for
byte, so the second test compares the revised skill with the same baseline.
Several of those texts derive from third-party corpus texts, so the generated
script belongs outside the repository (default: the .cache folder).

Usage: python3 make_eval2.py FIRST_RESULT_JSON PREP_RESULT_JSON [PREP_RESULT_JSON ...] [--out PATH]
Each PREP_RESULT_JSON is the result of a preparation run (fresh drafts and
their baseline rewrites: 12-15 for the second test, 16-19 for the third).
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "..", "..", ".cache", "eval2", "humanizer-eval2.js")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("first_result")
    ap.add_argument("prep_results", nargs="+")
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args()
    raw = json.load(open(a.first_result, encoding="utf-8"))
    res = raw.get("result", raw)
    base = {r["id"]: r["base"]["text"] for r in res["results"] if r and r.get("base")}
    for path in a.prep_results:
        prep = json.load(open(path, encoding="utf-8"))
        prep = prep.get("result", prep)
        for r in prep:
            if r and r.get("base") and r["base"].get("text"):
                base[r["id"]] = r["base"]["text"]
    tpl = open(os.path.join(HERE, "blind-test-v2.template.js"), encoding="utf-8").read()
    assert tpl.count("__BASE_JSON__") == 1
    out = tpl.replace("__BASE_JSON__", json.dumps(base, ensure_ascii=False, indent=1))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(out)
    print("wrote %s (%d baseline texts)" % (os.path.abspath(a.out), len(base)))


if __name__ == "__main__":
    main()
