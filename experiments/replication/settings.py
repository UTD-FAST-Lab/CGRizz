"""Paths, pinned versions and download locations used by replicate.py.

Everything a replicator might need to change lives here or can be overridden
with an environment variable (CGRIZZ_DATA, CGRIZZ_RESULTS, CGRIZZ_ZENODO_RECORD).
"""
import os
from pathlib import Path

EXPERIMENTS = Path(__file__).resolve().parent.parent   # experiments/
REPO = EXPERIMENTS.parent
CGRIZZ = REPO / "CGRizz"                      # the tool; config paths are relative to it

# Workspace CGRizz reads, next to CGRizz/ (configs point here as ../programs, ../input_data, ../tools)
PROGRAMS = REPO / "programs"
INPUT_DATA = REPO / "input_data"
TOOLS = REPO / "tools"

# Downloaded benchmarks and paper results (not under version control)
DATA = Path(os.environ.get("CGRIZZ_DATA", EXPERIMENTS / "data"))
BENCHMARKS = DATA / "benchmarks"
RESULTS = Path(os.environ.get("CGRIZZ_RESULTS", DATA / "paper_results"))

PAPER_CONFIGS = EXPERIMENTS / "configs" / "paper"
GENERATED_CONFIGS = EXPERIMENTS / "configs" / "generated"

# ── Benchmarks ────────────────────────────────────────────────────────────────
CATS_REPO = "https://github.com/UTD-FAST-Lab/CATS-Microbenchmark.git"
CATS_COMMIT = "e73b8052ed6d5e4124bc22e477b374448a6b5a25"

XCORPUS_REPO = "https://github.com/UTD-FAST-Lab/xcorpus_recall_benchmark.git"
XCORPUS_COMMIT = "ca2dc03eec55d26d0f23fccab92c533b9ce01ac2"

NJR_URL = "https://zenodo.org/records/8015477/files/njr-1_dataset.zip?download=1"
NJR_MD5 = "683b6ec448574e32bab268b7f026b7c4"

# ── Static analysis tools CGRizz annotates (pristine sources in tools/) ───────
SA_TOOLS = {
    # dir name: (repo, commit)
    "wala": ("https://github.com/wala/WALA.git", "467c74a8650aa39f14cfebc2dbfcc10a72146c80"),
    "soot": ("https://github.com/soot-oss/soot.git", "037bb026e7b16479925fbc546d0058714d33688f"),
    "opal": ("https://github.com/stg-tud/opal.git", "fa37a36181cdcb3135999e76ffe90e617a434f8e"),
}
# (tool name in configs, algorithm, tools/ dir)
TOOL_ALGOS = [("WALA", "0-CFA", "wala"), ("OPAL", "0-CFA", "opal"), ("Soot", "SPARK", "soot")]

# ── JCG (call graph generation and comparison) ────────────────────────────────
JCG_DOCKERFILE = CGRIZZ / "jcg" / "Dockerfile"
# The paper's boundaries were generated between April and October 2026 while the JCG fork
# (branch feature/boundary) evolved; each (benchmark, tool) used the commit current at the
# time (matched by file dates). `replicate.py callgraphs` uses the same commit by default.
JCG_961776A = "961776af4222117bde59226054d4ce7ffe3794b0"  # Apr 21: exact callees, line+pc
JCG_D3FEEB1 = "d3feeb1c880e4ca307dcc957b567a3b8956edd6e"  # Apr 23: traces near the target
JCG_5E0B674 = "5e0b674977c8413696a96fbdda12fde8debce0c9"  # Jun 15: Soot call-site fix
JCG_71DAAE9 = "71daae9c0710719af06099aedd386bc6f8ecfc29"  # Jul 27: call-site filter fix (head)
JCG_PAPER_COMMITS = {
    ("cats", "WALA"): JCG_961776A, ("cats", "OPAL"): JCG_961776A, ("cats", "Soot"): JCG_5E0B674,
    ("njr", "WALA"): JCG_D3FEEB1, ("njr", "OPAL"): JCG_D3FEEB1, ("njr", "Soot"): JCG_5E0B674,
    ("xcorpus", "WALA"): JCG_D3FEEB1, ("xcorpus", "OPAL"): JCG_D3FEEB1, ("xcorpus", "Soot"): JCG_5E0B674,
}
# Exception: the WALA boundaries of the 8 NJR hold-out programs were regenerated in October
# with JCG_71DAAE9. New benchmarks use the branch head.
JCG_BOUNDARY_COMMIT = JCG_71DAAE9
JCG_BOUNDARY_IMAGE = "cgrizz_jcg_boundaries"


def jcg_commit(bench: str, tool: str) -> str:
    return JCG_PAPER_COMMITS.get((bench, tool), JCG_BOUNDARY_COMMIT)
STATIC_TIMEOUT = "350m"
DYNAMIC_TIMEOUT = "60m"
JVM_MEMORY = "400G"   # -Xmx passed to sbt inside the container, as in the paper runs

# ── Zenodo record with the paper's results (fill in once published) ──────────
# Files in the record (see its README.md):
#   cgrizz_results.zip  paper_results/: per-boundary reports, test cases, oracles and
#                       grouping reports for every tool and benchmark, plus the three
#                       build-checked warning tools (tools/)
#   cgrizz_source.zip   this repository at the paper's version
ZENODO_RECORD = os.environ.get("CGRIZZ_ZENODO_RECORD", "")   # concept record id: the latest version is used
RESULTS_ARCHIVE = "cgrizz_results.zip"
RESULTS_ARCHIVE_ROOT = "paper_results"   # top-level folder inside the zip

ARXIV = "https://arxiv.org/abs/2611.29745"
