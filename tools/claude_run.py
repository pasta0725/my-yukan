"""Run Claude Code once with no person, on GitHub Actions (2026-12-11, the user's request: Claude does what Codex did).
GitHub の自動作業で使用：tools/codex_run.py（書く・書き足し・点検・画像選び・ショートの事実確認・AI報告の修正・週1回の見直し）、
codex-research.yml（調べ物）、codex-frame-check.yml と short-build.yml（画面の確認）、claude-check.yml（試し）。

usage: python3 tools/claude_run.py --job <key of tools/ai_models.json> --dir <folder> --prompt-file <file>
           [--tools files|shell|web|look] [--schema schema.json] [--images 'sheets/*.png'] [--out answer file]
           [--log log file] [--timeout 600]
  exit 0 = Claude answered (with --schema: the answer is JSON of that shape, written to --out)
  exit 1 = Claude is not set up here, is switched off (engine in ai_models.json), or failed -> the caller uses Codex.
The login is the secret CLAUDE_CODE_OAUTH_TOKEN (the user's Claude plan, made on the user's PC with `claude setup-token`).
Tool sets: files = read and write files in the folder only; shell = files + shell (only for jobs whose input is our own
repository, never for jobs that read fetched web pages); web = files + web search; look = read only.
The log has the lines "model: ..." and "reasoning effort: ..." like Codex's, so the reports keep working.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ["Read", "Write", "Edit", "Glob", "Grep"]
TOOLSETS = {"files": FILES, "shell": FILES + ["Bash"], "web": FILES + ["WebSearch", "WebFetch"], "look": ["Read", "Glob"]}


def pick(job):
    """(model, effort) for this job, or None when Claude should not be used."""
    try:
        t = json.load(open(os.path.join(HERE, "ai_models.json"), encoding="utf-8"))
    except Exception:
        return None
    j = t.get("jobs", {}).get(job)
    if os.environ.get("AI_ENGINE", t.get("engine", "claude")) != "claude" or not j: return None
    if not (os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY")) or not shutil.which("claude"): return None
    return j["model"], j.get("effort", "high")


def find_json(text):
    for m in [text] + re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text or "", re.S) + re.findall(r"(\{.*\})", text or "", re.S):
        try:
            d = json.loads(m)
            if isinstance(d, dict): return d
        except Exception: pass
    return None


def run(d, prompt, model, effort="high", tools="files", timeout=600, schema=None, images=()):
    """-> {"ok", "rc", "text", "data" (with schema), "model", "effort", "log", "secs"}"""
    tl = TOOLSETS[tools]
    notes = []
    if "Bash" not in tl:
        notes.append("You have no shell here. Skip every step that tells you to run a command (for example the python3 JSON check): "
                     "the job checks your files afterwards. Read and write files with your file tools, only inside the current folder.")
    if images:
        notes.append("Before you answer, look at every one of these picture files with the Read tool: " + ", ".join(images))
    if schema:
        notes.append("Your final answer must be the JSON object of the given schema and nothing else.")
    full = prompt + ("\n\n---\nNotes for this run:\n- " + "\n- ".join(notes) if notes else "")
    cmd = ["claude", "-p", "--model", model, "--effort", effort, "--output-format", "json", "--permission-mode", "acceptEdits"]
    if schema: cmd += ["--json-schema", json.dumps(schema, ensure_ascii=False)]
    cmd += ["--tools", ",".join(tl), "--allowedTools", ",".join(tl)]
    env = dict(os.environ, DISABLE_AUTOUPDATER="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    t0, out, err, rc = time.time(), "", "", 1
    try:
        p = subprocess.run(cmd, input=full, capture_output=True, text=True, timeout=timeout, cwd=d, env=env)
        out, err, rc = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        rc = "timeout"
    except FileNotFoundError:
        err = "claude is not installed"
    res = None
    for line in reversed([x for x in out.splitlines() if x.strip().startswith("{")] or [out]):
        try:
            res = json.loads(line); break
        except Exception: pass
    res = res if isinstance(res, dict) else {}
    text = res.get("result") if isinstance(res.get("result"), str) else ""
    used = sorted(res.get("modelUsage") or {}, key=lambda m: (m != model, not m.startswith(model)))
    data = None
    if schema:
        data = res.get("structured_output") if isinstance(res.get("structured_output"), dict) else find_json(text)
    ok = rc == 0 and bool(res) and not res.get("is_error") and (data is not None or not schema)
    log = (f"model: {(used or [model])[0]}\nreasoning effort: {effort}\nengine: claude (asked {model}) rc={rc} turns={res.get('num_turns', '?')}"
           f" is_error={res.get('is_error', '?')}\n{(text or out)[-3000:]}\n{err[-1500:]}\n")
    return {"ok": ok, "rc": rc, "text": text, "data": data, "model": (used or [model])[0], "effort": effort, "log": log, "secs": round(time.time() - t0)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True); ap.add_argument("--dir", required=True); ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--tools", default="files", choices=sorted(TOOLSETS)); ap.add_argument("--schema", default="")
    ap.add_argument("--images", default=""); ap.add_argument("--out", default=""); ap.add_argument("--log", default="")
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    me = pick(a.job)
    if not me:
        print(f"claude_run {a.job}: Claude is not used here (no login, not installed, or engine is not claude)"); sys.exit(1)
    imgs = sorted(os.path.relpath(f, a.dir) for f in glob.glob(os.path.join(a.dir, a.images))) if a.images else []
    r = run(a.dir, open(a.prompt_file, encoding="utf-8").read(), me[0], me[1], a.tools, a.timeout,
            json.load(open(a.schema, encoding="utf-8")) if a.schema else None, imgs)
    if a.log: open(a.log, "w", encoding="utf-8").write(r["log"])
    if a.out and r["ok"]:
        open(a.out, "w", encoding="utf-8").write(json.dumps(r["data"], ensure_ascii=False) if a.schema else r["text"])
    print(f"claude_run {a.job}: model {r['model']} effort {r['effort']} rc={r['rc']} ok={r['ok']} {r['secs']}s")
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ: open(summ, "a", encoding="utf-8").write(f"\nclaude_run {a.job}: model {r['model']} / effort {r['effort']} / exit {r['rc']} / ok {r['ok']} / {r['secs']}s\n")
    sys.exit(0 if r["ok"] else 1)
