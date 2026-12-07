#!/usr/bin/env python3
"""
Unattended driver: for each tool in order, run every case in <tool>/runs.json,
then replace each failed rerun with the next unused reserve edge of the same
stratum (appended to runs.json with "replaces": <failed boundary_id>), and
repeat until every failure has a replacement or the stratum's reserves are used up.

A case with no pipeline_result.json after a pass (crash / interrupted) is
retried once before it is treated as failed.

    setsid nohup python driver.py opal soot >> driver.log 2>&1 &     (python with claude-agent-sdk)
"""
import fcntl, json, subprocess, sys, time
from pathlib import Path

from run_rebuttal import HERE, OUT, run_dir

PY = sys.executable   # must have claude_agent_sdk
MAX_ROUNDS = 10


def log(msg):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), msg, flush=True)


def key(r):
    return f"{r['member']['program']}|{r['member']['boundary_id']}"


def status(r):
    d = run_dir(r)
    res = d / "pipeline_result.json" if d else None
    return json.loads(res.read_text()).get("success") if res and res.exists() else None


def run_pass(tool):
    log(f"[{tool}] run pass")
    (OUT / tool).mkdir(parents=True, exist_ok=True)
    with open(OUT / tool / "run.log", "a") as f:
        rc = subprocess.run([PY, "run_rebuttal.py", "--tool", tool, "--jobs", "3"], cwd=HERE,
                            stdout=f, stderr=subprocess.STDOUT).returncode
    log(f"[{tool}] run pass exit={rc}")


def drive(tool):
    runs_path, retried = HERE / tool / "runs.json", set()
    reserve = json.loads((HERE / tool / "reserve.json").read_text())
    for rnd in range(MAX_ROUNDS):
        run_pass(tool)
        runs = json.loads(runs_path.read_text())
        st = {key(r): status(r) for r in runs}
        missing = [r for r in runs if st[key(r)] is None and key(r) not in retried]
        if missing:
            retried.update(key(r) for r in missing)
            log(f"[{tool}] {len(missing)} case(s) without a result, retrying once")
            continue
        replaced = {r["replaces"] for r in runs if r.get("replaces")}
        failed = [r for r in runs if st[key(r)] is not True and key(r) not in replaced]
        used = {key(r) for r in runs}
        added = []
        for f in failed:
            nxt = next((c for c in reserve.get(f["stratum"], []) if key(c) not in used), None)
            if nxt is None:
                log(f"[{tool}] reserves exhausted for stratum {f['stratum'][:60]}; {f['member']['boundary_id']} stays unreplaced")
                continue
            used.add(key(nxt))
            added.append(dict(nxt, replaces=key(f)))
            log(f"[{tool}] replace {f['member']['boundary_id']} -> {nxt['member']['boundary_id']}  ({f['stratum'][:50]})")
        if not added:
            break
        runs_path.write_text(json.dumps(runs + added, indent=1))
    runs = json.loads(runs_path.read_text())
    st = [status(r) for r in runs]
    log(f"[{tool}] finished: {len(runs)} cases, success={st.count(True)} failed={st.count(False)} no_result={st.count(None)}")


if __name__ == "__main__":
    lock = open(HERE / ".driver.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("another driver is already running")
    for tool in sys.argv[1:] or ["opal", "soot"]:
        drive(tool)
    log("all done")
