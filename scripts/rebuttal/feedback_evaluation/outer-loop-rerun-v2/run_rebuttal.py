#!/usr/bin/env python3
"""
Rebuttal experiment (v2, a second independent repeat of outer-loop-rerun): re-run, individually, the 29 successful boundaries whose
unsoundness report was revised by the outer loop (oracle / boundary / trace
feedback) in the original run. Uses `single` mode only -> no oracle dedup,
nothing is grouped.

Layout:  $CGRIZZ_RESULTS/rebuttal/feedback_evaluation/outer-loop-rerun-v2/<tool>/<program>/<TOOL>/<algo>/<boundary>/  (pipeline output)
         $CGRIZZ_RESULTS/rebuttal/feedback_evaluation/outer-loop-rerun-v2/logs/<tool>__<boundary_id>.log
         manifest_outer_loop.csv  (rerun dir <-> original run dir), in this directory

Resumable: a case whose pipeline_result.json already exists is skipped.

    python run_rebuttal.py [--jobs 3] [--runs runs.json] [--manifest manifest.csv]
    WALA size-proportional sample: --runs runs_wala_prop.json --manifest manifest_wala_prop.csv
"""
import argparse, csv, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from paths import CGRIZZ as WORKFLOW, REBUTTAL_OUT, remap  # noqa: E402  (config paths are relative to WORKFLOW)

OUT = REBUTTAL_OUT / "feedback_evaluation" / HERE.name


def run_dir(r):
    a, m = r["analysis"], r["member"]
    base = OUT / r["tool"] / a["program_name"] / a["sa_tool_name"] / a["sa_algorithm"]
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
           "--program_jar_path", a["program_jar_path"], "--output-dir", str(OUT / r["tool"])]
    log = OUT / "logs" / f"{r['tool']}__{m['boundary_id'][:120]}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w") as f:
        rc = subprocess.run(cmd, cwd=WORKFLOW, stdout=f, stderr=subprocess.STDOUT).returncode
    d = run_dir(r)
    ok = d and json.loads((d / "pipeline_result.json").read_text()).get("success") if d and (d / "pipeline_result.json").exists() else None
    return f"done  {r['tool']} {m['boundary_id']}  exit={rc} success={ok}"


def write_manifest(runs, name):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tool", "benchmark", "original_revision_trigger", "program",
                    "boundary_id", "rerun_dir", "rerun_success", "original_run_dir", "notes"])
        for r in runs:
            d = run_dir(r); res = d / "pipeline_result.json" if d else None
            succ = json.loads(res.read_text()).get("success") if res and res.exists() else ""
            m = r["member"]
            w.writerow([r["tool"], r["tier"], r.get("sample_rank", ""), m["program"], m["boundary_id"],
                        d or "", succ, remap(r["representative"]), ""])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--runs", default="runs_outer_loop.json", help="run list inside this folder")
    ap.add_argument("--manifest", default="manifest_outer_loop.csv")
    args = ap.parse_args()
    runs = json.loads((HERE / args.runs).read_text())
    with ThreadPoolExecutor(args.jobs) as ex:
        for msg in ex.map(run, runs):
            print(msg, flush=True)
            write_manifest(runs, args.manifest)
    write_manifest(runs, args.manifest)
