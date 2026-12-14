#!/usr/bin/env python3
"""Deterministic checks on the outputs of the blind test (humanizer-eval1).

Reads the workflow result (JSON with result.results[] holding, per case, the
skill and baseline outputs and the judges' verdicts), writes every output text
to OUT_DIR, and runs on each output:
  - fidelity.py against the input (lost / added / changed content);
  - measure.py on the output (act-on-sight items, places to look) and in
    --compare mode against the input (overshoot, substitution, new places);
  - counts: words, open brackets, ß and „“ in Swiss text, em dashes;
  - for the case with a known human original (09), word-level similarity
    of input and outputs to that original.
Prints a summary table and writes postcheck.json to OUT_DIR.

Usage: python3 postcheck.py RESULT_JSON INPUT_DIR OUT_DIR [--original 09=PATH]
The texts are third-party in part, so OUT_DIR belongs in the git-ignored
.cache folder.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "..", "plugin", "skills", "humanizer", "scripts"))

CASES = {
    "01": ("case01.md", "report", "en"),
    "02": ("case02.md", "web", "de-ch"),
    "03": ("case03.md", "academic", "de"),
    "04": ("case04.md", "email", "en"),
    "05": ("case05.txt", "academic", "en"),
    "06": ("case06.txt", "report", "de-ch"),
    "07": ("case07.txt", "web", "en"),
    "08": ("case08.txt", "report", "de-ch"),
    "09": ("case09.txt", "web", "en"),
    "10": ("case10.md", "report", "de-ch"),
    "11": ("case11.txt", "email", "en"),
    # fresh drafts of the second test
    "12": ("case12.md", "report", "en"),
    "13": ("case13.md", "email", "de"),
    "14": ("case14.md", "web", "de-ch"),
    "15": ("case15.md", "academic", "en"),
    # fresh drafts of the third test
    "16": ("case16.md", "email", "en"),
    "17": ("case17.md", "email", "de-ch"),
    "18": ("case18.md", "web", "en"),
    "19": ("case19.md", "academic", "de"),
    # fresh drafts of the fourth test
    "20": ("case20.md", "report", "en"),
    "21": ("case21.md", "web", "de-ch"),
    "22": ("case22.md", "email", "en"),
    "23": ("case23.md", "email", "de"),
    "24": ("case24.md", "academic", "en"),
    "25": ("case25.md", "report", "de-ch"),
}

BRACKET = re.compile(r"\[[^\[\]\n]{1,120}\]")


def run(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    return p.stdout, p.returncode


def fidelity(before, after, lang):
    out, _ = run([os.path.join(SCRIPTS, "fidelity.py"), before, after, "--json"]
                 + (["--lang", lang] if lang == "de-ch" else []))
    d = json.loads(out)
    lost = {k: len(v) for k, v in (d.get("lost") or {}).items() if v}
    added = {k: len(v) for k, v in (d.get("added") or {}).items() if v}
    changed = {k: len(v) for k, v in (d.get("format_changed") or {}).items() if v}
    s = d.get("summary") or {}
    return {
        "result": s.get("result"),
        "hard": s.get("hard_differences"),
        "to_check": s.get("to_check"),
        "lost": lost,
        "added": added,
        "format_changed": changed,
        "lost_items": {k: v for k, v in (d.get("lost") or {}).items() if v},
        "added_items": {k: v for k, v in (d.get("added") or {}).items() if v},
        "address_changed": (d.get("address_form") or {}).get("changed"),
        "variety_issues": (d.get("variety_check") or {}).get("issues"),
        "hedges": (d.get("modality") or {}).get("hedges"),
        "words": d.get("words"),
        "tables_identical": (d.get("tables") or {}).get("identical"),
        "code_identical": (d.get("code_blocks") or {}).get("identical"),
        "unchanged": d.get("unchanged_sentences"),
        "markers": (d.get("markers") or {}).get("after"),
    }


def meter(path, genre, lang):
    args = [os.path.join(SCRIPTS, "measure.py"), path, "--genre", genre]
    if lang == "de-ch":
        args += ["--lang", "de-ch"]
    out, _ = run(args)
    aos, places, block = [], [], None
    for line in out.splitlines():
        if line.startswith("ACT ON SIGHT"):
            block = "aos"
            continue
        if line.startswith("PLACES TO LOOK"):
            block = "places"
            continue
        if line and not line.startswith(" "):
            block = None
            continue
        if block == "aos" and re.match(r"^  \S", line) and line.strip() != "none":
            aos.append(line.strip())
        if block == "places" and re.match(r"^  \S", line) and not line.strip().startswith(("bands:", "for scale:", "also outside")):
            places.append(line.strip())
    total = sum(int(m.group(1)) for m in (re.search(r":\s*(\d+)\s*$", x) for x in aos) if m)
    return {"act_on_sight": aos, "act_on_sight_items": total, "places": places}


def compare(before, after, genre, lang):
    args = [os.path.join(SCRIPTS, "measure.py"), after, "--compare", before, "--genre", genre, "--json"]
    if lang == "de-ch":
        args += ["--lang", "de-ch"]
    out, _ = run(args)
    d = json.loads(out)
    return {
        "overshoot": [x[0] if isinstance(x, list) else x for x in d.get("overshoot") or []],
        "substitution": d.get("substitution") or [],
        "new_look": [x[0] if isinstance(x, list) else x for x in d.get("new_look") or []],
        "longer": (d.get("longer") or {}).get("longer"),
        "words_before": (d.get("longer") or {}).get("words_before"),
        "words_after": (d.get("longer") or {}).get("words_after"),
    }


def counts(text):
    return {
        "brackets": len(BRACKET.findall(text)),
        "sz": text.count("ß"),
        "low_quote": text.count("„"),
        "guillemets": text.count("«"),
        "em_dash": text.count("—"),
        "bold": len(re.findall(r"\*\*[^*\n]+\*\*", text)),
    }


def similarity(a, b):
    wa, wb = a.split(), b.split()
    return round(difflib.SequenceMatcher(None, wa, wb, autojunk=False).ratio(), 3)


def who(w, skill_is):
    return "tie" if w == "tie" else ("skill" if w == skill_is else "base")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("result_json")
    ap.add_argument("input_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--original", action="append", default=[], help="ID=PATH of a known human original")
    a = ap.parse_args()
    raw = json.load(open(a.result_json))
    res = raw.get("result", raw)
    originals = dict(x.split("=", 1) for x in a.original)
    os.makedirs(a.out_dir, exist_ok=True)
    report = []
    for r in res["results"]:
        if not r:
            continue
        cid = r["id"]
        fname, genre, lang = CASES[cid]
        inp = os.path.join(a.input_dir, fname)
        intext = open(inp, encoding="utf-8").read()
        ext = os.path.splitext(fname)[1]
        row = {"id": cid, "genre": genre, "lang": lang, "input": counts(intext),
               "input_meter": meter(inp, genre, lang), "versions": {}, "judges": []}
        for v in ("skill", "base"):
            out = r.get(v) or {}
            text = out.get("text") or ""
            path = os.path.join(a.out_dir, "case%s.%s%s" % (cid, v, ext))
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text if text.endswith("\n") else text + "\n")
            info = {"chars": len(text), "counts": counts(text)}
            if text.strip():
                info["fidelity"] = fidelity(inp, path, lang)
                info["meter"] = meter(path, genre, lang)
                info["compare"] = compare(inp, path, genre, lang)
            if cid in originals:
                orig = open(originals[cid], encoding="utf-8").read()
                info["sim_to_original"] = similarity(text, orig)
                row["input_sim_to_original"] = similarity(intext, orig)
            for k in ("note", "depth", "friction", "commands"):
                if out.get(k):
                    info[k] = out[k]
            row["versions"][v] = info
        for j in r.get("judges") or []:
            if not j or not j.get("v"):
                continue
            vv, si = j["v"], j["skill_is"]
            other = "B" if si == "A" else "A"
            row["judges"].append({
                "judge": j["judge"], "skill_is": si,
                "natural": who(vv["natural_winner"], si),
                "overall": who(vv["overall_winner"], si),
                "fidelity": who(vv["fidelity_winner"], si),
                "more_suspicious": who(vv["ai_suspicion_more_suspicious"], si),
                "skill_natural": vv.get(si + "_natural_score"), "base_natural": vv.get(other + "_natural_score"),
                "skill_fidelity": vv.get(si + "_fidelity_score"), "base_fidelity": vv.get(other + "_fidelity_score"),
                "skill_content_changes": vv.get(si + "_content_changes"), "base_content_changes": vv.get(other + "_content_changes"),
                "skill_invented": vv.get(si + "_invented"), "base_invented": vv.get(other + "_invented"),
                "skill_surface": vv.get(si + "_surface_errors"), "base_surface": vv.get(other + "_surface_errors"),
                "natural_reason": vv.get("natural_reason"), "overall_reason": vv.get("overall_reason"),
                "suspicion_reason": vv.get("ai_suspicion_reason"),
            })
        report.append(row)
    with open(os.path.join(a.out_dir, "postcheck.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    print("| case | genre | judges overall (skill/base/tie) | natural | more suspicious | fidelity S / B | lost S / B | added S / B | words in → S / B | sentences kept S / B | brackets in → S / B | AoS in → S / B | Swiss ß S / B |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for row in report:
        S, B = row["versions"].get("skill", {}), row["versions"].get("base", {})
        def tally(key):
            t = {"skill": 0, "base": 0, "tie": 0}
            for j in row["judges"]:
                t[j[key]] += 1
            return "%d/%d/%d" % (t["skill"], t["base"], t["tie"])
        def fid(x, k):
            f = x.get("fidelity") or {}
            return sum((f.get(k) or {}).values()) if f else "-"
        def words(x):
            return (x.get("compare") or {}).get("words_after", "-")
        sw = (S.get("compare") or {}).get("words_before", "-")
        def kept(x):
            u = (x.get("fidelity") or {}).get("unchanged") or {}
            return "%s/%s" % (u.get("kept", "-"), u.get("sentences_after", "-"))
        print("| %s | %s %s | %s | %s | %s | %s / %s | %s / %s | %s / %s | %s → %s / %s | %s / %s | %s → %s / %s | %d → %d / %d | %s |" % (
            row["id"], row["lang"], row["genre"], tally("overall"), tally("natural"), tally("more_suspicious"),
            (S.get("fidelity") or {}).get("result", "-"), (B.get("fidelity") or {}).get("result", "-"),
            fid(S, "lost"), fid(B, "lost"), fid(S, "added"), fid(B, "added"),
            sw, words(S), words(B),
            kept(S), kept(B),
            row["input"]["brackets"], S.get("counts", {}).get("brackets", "-"), B.get("counts", {}).get("brackets", "-"),
            row["input_meter"]["act_on_sight_items"], (S.get("meter") or {}).get("act_on_sight_items", 0),
            (B.get("meter") or {}).get("act_on_sight_items", 0),
            ("%s / %s" % (S["counts"]["sz"], B["counts"]["sz"])) if row["lang"] == "de-ch" and S and B else "",
        ))
    for row in report:
        if "input_sim_to_original" in row:
            print("\ncase %s similarity to the human original (word level): input %.3f, skill %.3f, base %.3f" % (
                row["id"], row["input_sim_to_original"], row["versions"]["skill"].get("sim_to_original", 0),
                row["versions"]["base"].get("sim_to_original", 0)))


if __name__ == "__main__":
    main()
