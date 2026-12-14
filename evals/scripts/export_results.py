#!/usr/bin/env python3
"""Export a blind test's results into the repository without third-party text.

For the cases whose texts the project may publish (its own drafts and the
constructed cases), each case gets a folder with the input, both rewrites,
the skill's note and the judges' verdicts. For every case, summary.json holds
only numbers: the judges' choices and scores and the post-check counts.
Cases built from third-party corpus texts appear in summary.json only.

Usage: python3 export_results.py RESULT_JSON POSTCHECK_JSON INPUT_DIR OUT_DIR
           [--publish 01,02,03,04,10,11]
"""
import argparse
import json
import os
import shutil

CASE_FILES = {
    "01": "case01.md", "02": "case02.md", "03": "case03.md", "04": "case04.md",
    "05": "case05.txt", "06": "case06.txt", "07": "case07.txt", "08": "case08.txt",
    "09": "case09.txt", "10": "case10.md", "11": "case11.txt",
    "12": "case12.md", "13": "case13.md", "14": "case14.md", "15": "case15.md",
    "16": "case16.md", "17": "case17.md", "18": "case18.md", "19": "case19.md",
    "20": "case20.md", "21": "case21.md", "22": "case22.md", "23": "case23.md",
    "24": "case24.md", "25": "case25.md",
}
DEFAULT_PUBLISH = "01,02,03,04,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("result_json")
    ap.add_argument("postcheck_json")
    ap.add_argument("input_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--publish", default=DEFAULT_PUBLISH,
                    help="comma-separated case ids whose texts may be published")
    a = ap.parse_args()
    publish = set(x.strip() for x in a.publish.split(",") if x.strip())
    raw = json.load(open(a.result_json, encoding="utf-8"))
    res = raw.get("result", raw)
    results = res["results"] if isinstance(res, dict) else res
    post = {r["id"]: r for r in json.load(open(a.postcheck_json, encoding="utf-8"))}
    os.makedirs(a.out_dir, exist_ok=True)
    summary = []
    for r in results:
        if not r:
            continue
        cid = r["id"]
        p = post.get(cid, {})
        row = {"id": cid, "genre": p.get("genre"), "lang": p.get("lang"), "judges": [],
               "postcheck": {}}
        for j in p.get("judges", []):
            row["judges"].append({k: j.get(k) for k in (
                "judge", "skill_is", "natural", "overall", "fidelity", "more_suspicious",
                "skill_natural", "base_natural", "skill_fidelity", "base_fidelity")})
            row["judges"][-1]["n_invented_skill"] = len(j.get("skill_invented") or [])
            row["judges"][-1]["n_invented_base"] = len(j.get("base_invented") or [])
        for v in ("skill", "base"):
            info = (p.get("versions") or {}).get(v, {})
            f = info.get("fidelity") or {}
            c = info.get("compare") or {}
            row["postcheck"][v] = {
                "fidelity_result": f.get("result"),
                "lost": sum((f.get("lost") or {}).values()),
                "added": sum((f.get("added") or {}).values()),
                "words_before": c.get("words_before"), "words_after": c.get("words_after"),
                "unchanged_sentences": f.get("unchanged"),
                "markers": f.get("markers"),
                "tables_identical": f.get("tables_identical"),
                "code_identical": f.get("code_identical"),
            }
        summary.append(row)
        if cid not in publish:
            continue
        d = os.path.join(a.out_dir, "case" + cid)
        os.makedirs(d, exist_ok=True)
        fname = CASE_FILES[cid]
        ext = os.path.splitext(fname)[1]
        shutil.copyfile(os.path.join(a.input_dir, fname), os.path.join(d, "input" + ext))
        for v in ("skill", "base"):
            out = r.get(v) or {}
            text = out.get("text") or ""
            with open(os.path.join(d, v + ext), "w", encoding="utf-8") as fh:
                fh.write(text if text.endswith("\n") else text + "\n")
        sk = r.get("skill") or {}
        with open(os.path.join(d, "skill-note.md"), "w", encoding="utf-8") as fh:
            fh.write("Depth: %s\n\nNote to the user:\n\n%s\n" % (sk.get("depth", ""), sk.get("note", "")))
        with open(os.path.join(d, "judges.json"), "w", encoding="utf-8") as fh:
            json.dump(p.get("judges", []), fh, ensure_ascii=False, indent=1)
    with open(os.path.join(a.out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print("exported %d cases (%d with texts) to %s" % (
        len(summary), len([s for s in summary if s["id"] in publish]), a.out_dir))


if __name__ == "__main__":
    main()
