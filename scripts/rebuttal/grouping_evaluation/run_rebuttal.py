#!/usr/bin/env python3
"""
Rebuttal experiment: re-run sampled *grouped* boundaries through the full
pipeline independently, so their root cause can be compared with the group
representative's. Uses `single` mode only -> no oracle dedup, nothing is grouped.

Layout (per tool):
         <tool>/runs.json                                   run list (sample), in this directory
         <tool>/manifest.csv   (member run dir <-> representative dir), in this directory
         $CGRIZZ_RESULTS/rebuttal/grouping_evaluation/<tool>/runs/<program>/<TOOL>/<algo>/<boundary>/  pipeline output
         $CGRIZZ_RESULTS/rebuttal/grouping_evaluation/<tool>/logs/<boundary_id>.log

Resumable: a case whose pipeline_result.json already exists is skipped.

    python run_rebuttal.py --tool soot [--jobs 3] [--runs runs.json]
"""
import argparse, csv, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from paths import CGRIZZ as WORKFLOW, REBUTTAL_OUT, remap  # noqa: E402  (config paths are relative to WORKFLOW)

OUT = REBUTTAL_OUT / "grouping_evaluation"


def run_dir(r):
    a, m = r["analysis"], r["member"]
    base = OUT / r["tool"] / "runs" / a["program_name"] / a["sa_tool_name"] / a["sa_algorithm"]
    hits = sorted(base.glob(f"b{m['boundary_index']}_*")) if base.exists() else []
    return hits[0] if hits else None


def run(r):
    a, m = r["analysis"], r["member"]
    d = run_dir(r)
    if d and (d / "pipeline_result.json").exists():
        return f"skip  {r['tool']} {m['boundary_id']}"
    cmd = [sys.executable, "pipeline_orchestrator.py", "single",
           "--program-name", a["program_name"], "--target-program", a["target_program"],
           "--main-class", a["main_class"], "--sa-tool-name", a["sa_tool_name"],
           "--sa-algorithm", a["sa_algorithm"], "--sa-tool", a["sa_tool"],
           "--boundaries", a["boundaries_file"], "--boundary-index", str(m["boundary_index"]),
           "--program_jar_path", a["program_jar_path"], "--output-dir", str(OUT / r["tool"] / "runs")]
    log = OUT / r["tool"] / "logs" / f"{m['boundary_id'][:120]}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w") as f:
        rc = subprocess.run(cmd, cwd=WORKFLOW, stdout=f, stderr=subprocess.STDOUT).returncode
    d = run_dir(r)
    ok = d and json.loads((d / "pipeline_result.json").read_text()).get("success") if d and (d / "pipeline_result.json").exists() else None
    return f"done  {r['tool']} {m['boundary_id']}  exit={rc} success={ok}"


def write_manifest(runs, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tool", "tier", "group_size", "sample_rank", "member_program", "member_boundary_id", "cross_program",
                    "member_run_dir", "success", "representative_dir", "verdict", "notes"])
        for r in runs:
            d = run_dir(r); res = d / "pipeline_result.json" if d else None
            succ = json.loads(res.read_text()).get("success") if res and res.exists() else ""
            m = r["member"]
            w.writerow([r["tool"], r.get("tier", ""), r.get("group_size", ""), r.get("sample_rank", ""), m["program"], m["boundary_id"], m["cross_program"],
                        d or "", succ, remap(r["representative"]), "", ""])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", required=True, choices=["wala", "opal", "soot"])
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--runs", default="runs.json", help="run list inside <tool>/")
    ap.add_argument("--manifest", default="manifest.csv", help="written inside <tool>/")
    ap.add_argument("--manifest-only", action="store_true", help="only regenerate the manifest")
    args = ap.parse_args()
    tdir = HERE / args.tool
    runs = json.loads((tdir / args.runs).read_text())
    if not args.manifest_only:
        with ThreadPoolExecutor(args.jobs) as ex:
            for msg in ex.map(run, runs):
                print(msg, flush=True)
                write_manifest(runs, tdir / args.manifest)
    write_manifest(runs, tdir / args.manifest)
