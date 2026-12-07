"""Pipeline configs: one entry per (program, tool, algorithm) with a non-empty boundaries file.

Paths in a config are relative to CGRizz/ (the orchestrator's working directory),
pointing at the workspace that `replicate.py setup` fills: ../programs, ../input_data, ../tools.
"""
import json
import sys
from pathlib import Path

from . import settings
from .benchmarks import Benchmark

sys.path.insert(0, str(settings.CGRIZZ))
from pipeline.sampler import filter_jdk_caller_boundaries, filter_jvm_runtime_boundaries  # noqa: E402


def analysable_boundaries(boundaries_file: Path) -> int:
    """Boundaries left after the pipeline's own pre-filters (JVM-runtime callees, JDK callers)."""
    if not boundaries_file.exists() or boundaries_file.stat().st_size == 0:
        return 0
    boundaries = json.loads(boundaries_file.read_text()).get("boundaries", [])
    kept, _ = filter_jvm_runtime_boundaries(boundaries)
    kept, _ = filter_jdk_caller_boundaries(kept)
    return len(kept)


def entry(bench: Benchmark, p: str, tool: str, algo: str, tool_dir: str, jar: str) -> dict:
    return {
        "program_name": p,
        "target_program": f"../programs/{bench.name}/{p}",
        "sa_tool_name": tool,
        "sa_algorithm": algo,
        "sa_tool": f"../tools/{tool_dir}",
        "boundaries_file": f"../input_data/{bench.name}/{p}/{tool}/{algo}/boundaries.json",
        "main_class": bench.main_class(p),
        "program_jar_path": f"../programs/{bench.name}/{p}/{jar}",
    }


JAR_ENTRY = {"cats": "{p}.jar", "njr": "{p}.jar", "xcorpus": "temp"}


def generate(bench: Benchmark, programs=None, tools=None, sort=False, suffix="", out_dir=None,
             analysable_only=False):
    """Write pipeline_config_<bench>_<TOOL>_<ALGO><suffix>.json for each tool.

    programs:        restrict to these (in this order); default: every program of the benchmark.
    sort:            order programs by their total analysable boundaries over `tools`, fewest
                     first (how the 8 hold-out programs were ordered).
    analysable_only: drop programs whose boundaries are all removed by the pipeline's
                     pre-filters (by default only programs without boundaries are dropped,
                     as for the paper configs; the pipeline skips such programs anyway).

    The paper's configs (configs/paper/) are fixed: their order, which decides which boundary
    becomes a group's representative, came from an earlier exploratory run. Use them as-is
    to replicate; use this function for new programs.
    """
    tools = [t for t in settings.TOOL_ALGOS if tools is None or t[0] in tools]
    programs = list(programs) if programs else bench.programs()
    out_dir = Path(out_dir or settings.GENERATED_CONFIGS)
    out_dir.mkdir(parents=True, exist_ok=True)

    counts = {(p, t[0]): analysable_boundaries(bench.boundaries_file(p, t[0], t[1])) for p in programs for t in tools}
    if sort:
        programs = sorted(programs, key=lambda p: sum(counts[(p, t[0])] for t in tools))

    written = []
    for tool, algo, tool_dir in tools:
        def wanted(p):
            f = bench.boundaries_file(p, tool, algo)
            if not (f.exists() and f.stat().st_size > 0):
                return False
            return counts[(p, tool)] > 0 if analysable_only else True
        keep = [p for p in programs if wanted(p)]
        skipped = len(programs) - len(keep)
        jar = JAR_ENTRY.get(bench.name, "jars")  # "jars": see benchmarks.Local
        data = {"analyses": [entry(bench, p, tool, algo, tool_dir, jar.format(p=p)) for p in keep]}
        f = out_dir / f"pipeline_config_{bench.name}_{tool}_{algo}{suffix}.json"
        f.write_text(json.dumps(data, indent=4) + "\n")
        reason = "no analysable boundaries" if analysable_only else "no boundaries file or an empty one"
        print(f"{f.relative_to(settings.REPO) if f.is_relative_to(settings.REPO) else f}: "
              f"{len(keep)} programs ({skipped} skipped: {reason})")
        written.append(f)
    return written


def bench_of(analysis: dict) -> str:
    """Benchmark name from a config entry's target_program (../programs/<bench>/<p>)."""
    return Path(analysis["target_program"]).parts[-2]


def load(config_files) -> list:
    out = []
    for f in config_files:
        out += json.loads(Path(f).read_text())["analyses"]
    return out
