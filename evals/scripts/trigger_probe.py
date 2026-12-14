#!/usr/bin/env python3
"""Trigger test for the humanizer skill description.

Puts the skill's description into a temporary project command, runs each query
through `claude -p` (two turns at most), and records which skill, if any, Claude
invoked and what its first tool call was. Unlike the skill-creator harness this
reads the complete assistant messages instead of partial stream events, which
under-counted triggers in our runs.

Usage: python3 trigger_probe.py EVAL_SET.json SKILL.md OUT.json [--model M] [--workers N]
"""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

def run(q, workdir, model, name):
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    cmd = ["claude", "-p", q["query"], "--output-format", "stream-json", "--verbose", "--max-turns", "2"]
    if model:
        cmd += ["--model", model]
    try:
        out = subprocess.run(cmd, cwd=workdir, env=env, capture_output=True, timeout=300).stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return {**q, "error": "timeout"}
    tools, skills, error = [], [], None
    for line in out.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    tools.append(c["name"])
                    if c["name"] == "Skill":
                        skills.append(c["input"].get("skill", ""))
        if e.get("type") == "result" and e.get("is_error"):
            error = e.get("result") or e.get("subtype")
    triggered = any(name in s for s in skills)
    return {**q, "triggered": triggered, "skills": skills, "first_tool": tools[0] if tools else None, "error": error,
            "pass": triggered == q["should_trigger"]}

def main():
    eval_set, skill_md, out_path = sys.argv[1:4]
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else None
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    desc = re.search(r"^description: (.*)$", open(skill_md, encoding="utf-8").read(), re.M).group(1)
    name = "humanizer-under-test"
    workdir = tempfile.mkdtemp(prefix="trigger-")
    os.makedirs(os.path.join(workdir, ".claude", "commands"))
    with open(os.path.join(workdir, ".claude", "commands", name + ".md"), "w", encoding="utf-8") as fh:
        fh.write("---\ndescription: |\n  " + desc + "\n---\n\n# humanizer\n\nThis skill handles: " + desc + "\n")
    qs = json.load(open(eval_set, encoding="utf-8"))
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda q: run(q, workdir, model, name), qs))
    json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for r in res if r.get("pass"))
    print(f"{ok}/{len(res)} passed")
    for r in res:
        print(("PASS" if r.get("pass") else "FAIL"), "T" if r["should_trigger"] else "N", r.get("skills"), r.get("first_tool"), r.get("error") or "", "|", r["query"][:70].replace("\n", " "))

if __name__ == "__main__":
    main()
