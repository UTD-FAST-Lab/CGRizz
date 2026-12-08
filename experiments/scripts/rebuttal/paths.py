"""Shared locations for the rebuttal experiments (RQ3 hold-out, grouping and feedback evaluations).

Code and small inputs (run lists, samples, verdicts, reviews) live in this directory.
Pipeline outputs of the reruns are large and not published; a rerun writes them to:

    $CGRIZZ_RESULTS/rebuttal/<experiment>/...      (default experiments/data/paper_results/rebuttal)

Run lists recorded absolute paths of the original machine (ORIG_ROOT); `remap` points
them at $CGRIZZ_RESULTS instead.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
REPO = EXPERIMENTS.parent
CGRIZZ = REPO / "CGRizz"                 # pipeline configs are relative to this directory
CONFIGS = EXPERIMENTS / "configs" / "all_programs"
PAPER_SCRIPTS = EXPERIMENTS / "scripts" / "paper"
TOOLS = REPO / "tools"
NJR = Path(os.environ.get("CGRIZZ_DATA", EXPERIMENTS / "data")) / "benchmarks" / "njr" / "june2020_dataset"
RESULTS = Path(os.environ.get("CGRIZZ_RESULTS", EXPERIMENTS / "data" / "paper_results"))
REBUTTAL_OUT = RESULTS / "rebuttal"
PYTHON = sys.executable                  # needs claude-agent-sdk to run the pipeline

ORIG_ROOT = "/20TB/mohammad/agentic_cg_unsoundness_icse27"


def remap(p) -> str:
    s = str(p)
    return str(RESULTS) + s[len(ORIG_ROOT):] if s.startswith(ORIG_ROOT) else s
