"""Builds data/*.json from the Claude Code session transcripts of the four test threads.

The transcripts stay private, so the JSON files in data/ are the saved results and the page is
rendered from them (npm run build). This script shows how each number was made, and rebuilds them
for anyone who has the transcripts:

    python3 scripts/build_data.py --projects <Claude Code projects folder> \
        --raven <folder of Raven-1 answers> --replay <headroom replay fair.json>

Prices are Opus 5.5 API rates, applied to each call's token counts by the cache lifetime it used:
input $4/M, cache read $0.20/M, 5-minute cache write $5/M, 1-hour cache write $8/M, output $20/M.
Standard library only.
"""
import argparse
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

# Each thread's transcript folder is named after the worktree it ran in.
SESSIONS = [
    ("First run", "condense", "*t3-0a6617ec*"),
    ("First run", "SafeAgents", "*t3-45aa06c5*"),
    ("Retest", "condense", "*t3-a30282f8*"),
    ("Retest", "SafeAgents", "*t3-cace9761*"),
]
# Where each round starts (UTC). First run: cut by time, idle gaps included. Retest: the moment each request was sent.
FIRST = ["", "2026-12-17T09:43", "2026-12-17T10:10", "2026-12-17T10:38", "2026-12-17T11:10"]
BOUNDS = {
    ("First run", "condense"): FIRST + ["2026-12-17T12:17:30", "9"],
    ("First run", "SafeAgents"): FIRST + ["2026-12-17T12:09", "9"],
    ("Retest", "condense"): ["2026-12-17T14:30:14.301Z", "2026-12-17T14:45:19.298Z", "2026-12-17T14:58:57.238Z",
                             "2026-12-17T15:12:35.200Z", "2026-12-17T15:20:55.899Z", "2026-12-17T15:41:20.327Z", "9"],
    ("Retest", "SafeAgents"): ["2026-12-17T13:20:43.758Z", "2026-12-17T13:32:20.184Z", "2026-12-17T13:42:44.877Z",
                               "2026-12-17T13:54:11.139Z", "2026-12-17T14:00:26.770Z", "2026-12-17T14:15:22.984Z", "9"],
}
ROUND_NAMES = ["Build the cube theme", "Content on the faces, drag, WASD", "Pickaxe, break blocks",
               "A secret in the core", "Globe: more objects, depth", "Bottom-face mini game"]
# A look-up is a Read, Grep or Glob call, or a shell command that only reads.
LOOKUP = re.compile(r"\s*(cd [^;&]+(&&|;)\s*)?(cat|sed -n|head|tail|grep|rg|ls|find|git (show|diff|log|status))\b")
RAVEN_QUESTIONS = {
    "forgot": ("Forgot something learned earlier", "Forgot"),
    "reread": ("Read or ran again something already seen", "Re-read"),
    "redid_work": ("Redid finished work", "Redid work"),
    "loop": ("Looped on a failing command", "Looped"),
    "browser_check": ("Checked in a browser before reporting", "Browser check"),
    "unsupported_claim": ("Report claims something unsupported", "Unsupported claim"),
}


def ctx(u):
    return (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)


def secs(t):
    return int(t[11:13]) * 3600 + int(t[14:16]) * 60 + int(t[17:19])


def read_session(projects, pattern, run, side, compactions):
    files = [f for d in glob.glob(os.path.join(projects, pattern)) for f in glob.glob(d + "/**/*.jsonl", recursive=True)]
    recs, looks = [], []
    for f in files:
        seen = set()
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("subtype") == "compact_boundary":
                m = r.get("compactMetadata") or {}
                compactions.append({"run": run, "side": side, "time": r.get("timestamp"), "trigger": m.get("trigger"),
                                    "before": m.get("preTokens"), "after": m.get("postTokens")})
            m = r.get("message") or {}
            u = m.get("usage")
            if r.get("type") != "assistant" or not u:
                continue
            for b in m.get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("id") not in seen:
                    seen.add(b.get("id"))
                    c = (b.get("input") or {}).get("command", "") if b.get("name") == "Bash" else ""
                    if b.get("name") in ("Read", "Grep", "Glob") or (c and LOOKUP.match(c) and ">" not in c):
                        looks.append(r.get("timestamp", ""))
            if not m.get("id") or m["id"] in seen:  # one API call is logged once per content block
                continue
            seen.add(m["id"])
            recs.append((r.get("timestamp", ""), "/subagents/" not in f, u))
    recs.sort(key=lambda x: x[0])
    return recs, looks


def build_rounds(projects):
    rounds, calls, compactions = [], [], []
    for run, side, pattern in SESSIONS:
        recs, looks = read_session(projects, pattern, run, side, compactions)
        bounds = BOUNDS[(run, side)]
        n_call = 0
        for i in range(6):
            lo, hi = bounds[i], bounds[i + 1]
            rs = [x for x in recs if lo <= x[0] < hi]
            us = [u for _, _, u in rs]
            main = [(t, u) for t, mn, u in rs if mn]
            s = lambda k: sum(u.get(k) or 0 for u in us)
            w5 = sum((u.get("cache_creation") or {}).get("ephemeral_5m_input_tokens", 0) for u in us)
            w1 = sum((u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0) for u in us)
            c_read = s("cache_read_input_tokens") * 0.2 / 1e6
            c_write = (w5 * 5 + w1 * 8) / 1e6
            c_out = s("output_tokens") * 20 / 1e6
            ts = [t for t, _, _ in rs]
            cs = [ctx(u) for _, u in main]
            rounds.append({"run": run, "round": i + 1, "task": ROUND_NAMES[i], "side": side, "calls": len(us),
                           "ctx_avg_k": round(sum(cs) / len(cs) / 1000), "ctx_max_k": round(max(cs) / 1000),
                           "output_k": round(s("output_tokens") / 1000), "cache_read_m": round(s("cache_read_input_tokens") / 1e6, 2),
                           "write_5m_k": round(w5 / 1000), "write_1h_k": round(w1 / 1000),
                           "lookups": sum(1 for t in looks if lo <= t < hi),
                           "minutes": round((secs(max(ts)) - secs(lo if run == "Retest" else min(ts))) / 60),
                           "cost_read": round(c_read, 2), "cost_write": round(c_write, 2), "cost_output": round(c_out, 2),
                           "cost_usd": round(s("input_tokens") * 4 / 1e6 + c_read + c_write + c_out, 2)})
            for t, u in main:
                n_call += 1
                calls.append({"run": run, "side": side, "round": i + 1, "call": n_call, "time": t, "ctx_k": round(ctx(u) / 1000, 1)})
    return rounds, calls, compactions


def readings(path):
    """`/usage` readings, one per line: 5-hour window and weekly percent used."""
    out = []
    for line in open(path).read().splitlines():
        a = re.search(r"Current session: (\d+)%", line)
        b = re.search(r"Current week \(all models\): (\d+)%", line)
        out.append((int(a.group(1)), int(b.group(1))))
    return out


def build_window():
    f1, f2 = readings(os.path.join(DATA, "usage-first-run.txt")), readings(os.path.join(DATA, "usage-retest.txt"))
    win = lambda run, label, side, a, b: {"run": run, "label": label, "side": side, "before": a[0], "after": b[0],
                                          "points": b[0] - a[0], "week_points": b[1] - a[1]}
    return [
        win("First run", "Round 5", "condense", f1[0], f1[1]), win("First run", "Round 5", "SafeAgents", f1[1], f1[2]),
        win("First run", "Round 6", "SafeAgents", f1[3], f1[4]), win("First run", "Round 6", "condense", f1[4], f1[5]),
        win("Retest", "All six rounds", "SafeAgents", f2[1], f2[2]), win("Retest", "All six rounds", "condense", f2[2], f2[3]),
    ]


def build_raven(folder):
    rows = []
    for side, key in (("condense", "condense"), ("SafeAgents", "safeagents")):
        for i in range(1, 7):
            answers = json.load(open(os.path.join(folder, f"{key}-r{i}.json")))["answers"]
            for q, (question, label) in RAVEN_QUESTIONS.items():
                rows.append({"question": question, "label": label, "side": side, "round": i,
                             "score": answers[q]["noul"], "evidence_items": len(answers[q].get("evidence") or [])})
    return rows


def build_replay(path):
    fair = json.load(open(path))
    order = ["0-16k", "16-32k", "32-100k", "100-200k", "200k+", "ALL"]
    rows = [{"bucket": k, "turns": v["n"], "tokens_saved_pct": v["tokens_saved_pct"],
             "cost_change_pct": -v["cost_saved_pct_read0.1x"]} for k, v in fair["buckets"].items()]
    return sorted(rows, key=lambda r: order.index(r["bucket"]))


# condense's own dashboard (`dense info`), read before and after its retest side.
CLAIM = [{"measure": "Cost before compression, by condense's estimate", "usd": 48.80},
         {"measure": "Cost after compression, by condense's estimate", "usd": 18.58},
         {"measure": "Saving condense reports", "usd": 30.22},
         {"measure": "Its 15% fee on that saving, with an API key", "usd": 4.53}]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--projects", default=os.path.expanduser("~/.claude/projects"), help="Claude Code's projects folder")
    p.add_argument("--raven", help="folder of Raven-1 answers, <side>-r<round>.json")
    p.add_argument("--replay", help="headroom replay summary, fair.json")
    a = p.parse_args()
    rounds, calls, compactions = build_rounds(a.projects)
    out = {"rounds": rounds, "calls": calls, "compactions": compactions, "window": build_window(), "claim": CLAIM}
    if a.raven:
        out["raven"] = build_raven(a.raven)
    if a.replay:
        out["replay"] = build_replay(a.replay)
    for name, rows in out.items():
        with open(os.path.join(DATA, name + ".json"), "w") as f:
            json.dump(rows, f, indent=1)
        print(f"data/{name}.json: {len(rows)} rows")


if __name__ == "__main__":
    main()
