#!/usr/bin/env python3
"""CGRizz replication driver.

  download     fetch benchmarks (CATS, NJR-1, xcorpus), or the archived paper inputs/results
  callgraphs   static + dynamic call graphs and boundaries with JCG (Docker)
  configs      pipeline configs from the boundaries
  setup        fill tools/, programs/, input_data/ for a set of configs
  run          run CGRizz on a config
  tables       regenerate the paper's tables and charts from a results directory
  check        check prerequisites

Run `python replicate.py <command> -h` for options. See README.md for the full walkthrough.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from replication import settings

PAPER_SCRIPTS = [  # (script, what it produces)
    ("RQ1_table.py", "RQ1 table: reasoned / grouped / failed boundaries per benchmark and tool"),
    ("RQ1_chart.py", "RQ1 chart (scripts/paper/RQ1_chart.png)"),
    ("RQ1_feedback.py", "RQ1 feedback-loop statistics"),
    ("RQ1_feedback_extended.py", "RQ1 feedback order of successful boundaries"),
    ("RQ1_feedback_report_loops.py", "RQ1 report revisions by the outer loop"),
    ("RQ3.py", "RQ3 generalization of root-cause groups: 5-fold CV over programs, cats -> real-world coverage"),
    ("runtime_analysis.py", "wall-clock time per boundary"),
]


def _programs(args):
    if args.programs_file:
        return [l.strip() for l in Path(args.programs_file).read_text().splitlines() if l.strip()]
    return args.program or None


def cmd_download(args):
    from replication import download
    if args.inputs:
        download.inputs()
    if args.results:
        download.results(args.only)
    if args.inputs or args.results:
        if not args.bench:
            return
    for b in args.bench or list(download.BENCHMARK_FETCHERS):
        download.BENCHMARK_FETCHERS[b]()


def cmd_callgraphs(args):
    from replication import benchmarks, callgraphs
    bench = benchmarks.get(args.bench)
    if not bench.available():
        sys.exit(f"{bench.programs_root()} not found: run `replicate.py download --bench {args.bench}` first")
    tools = [t for t in settings.TOOL_ALGOS if not args.tool or t[0] in args.tool]
    # one JCG image per commit; by default each (benchmark, tool) uses the commit the paper used
    commit_of = {t: args.jcg_commit or settings.jcg_commit(bench.name, t) for t, _, _ in tools}
    runners = {}
    for c in dict.fromkeys(commit_of.values()):
        image = f"{settings.JCG_BOUNDARY_IMAGE}_{c[:7]}"
        if not args.no_build:
            callgraphs.build_image(c, image)
        runners[c] = callgraphs.Runner(bench, image=image, memory=args.memory, retry_failed=args.retry_failed)
    for t, _, _ in tools:
        print(f"{t}: JCG {commit_of[t][:7]}")
    first = runners[commit_of[tools[0][0]]]   # the dynamic CG is shared by all tools
    for r in runners.values():
        r.missed = first.missed                # one record of failures across images
    programs = _programs(args) or bench.programs()
    ok = fail = 0
    for i, p in enumerate(programs, 1):
        print(f"\n[{i}/{len(programs)}] {p}", flush=True)
        if args.type == "dynamic":
            res = [first.dynamic(p)]
        elif args.type == "static":
            res = [runners[commit_of[t]].static(p, t, a) for t, a, _ in tools]
        else:
            res = [runners[commit_of[t]].boundary(p, t, a) for t, a, _ in tools]
        ok += sum(res)
        fail += len(res) - sum(res)
    print(f"\ndone: {ok} ok, {fail} failed (see {first.missed_file})")


def cmd_configs(args):
    from replication import benchmarks, configs
    bench = benchmarks.get(args.bench)
    configs.generate(bench, programs=_programs(args), tools=args.tool, sort=args.sort,
                     suffix=args.suffix, out_dir=args.out, analysable_only=args.analysable_only)


def cmd_setup(args):
    from replication import workspace
    workspace.setup_tools()
    if args.build_images:
        workspace.build_images()
    if args.tools_only:
        return
    config_files = args.config or sorted(settings.PAPER_CONFIGS.glob("*.json"))
    ok = workspace.install_programs(config_files, overwrite=args.overwrite)
    print(f"\nworkspace ready for {len(config_files)} config(s)" if ok else "\nworkspace incomplete")
    if not ok:
        sys.exit(1)


def cmd_run(args):
    config = Path(args.config).resolve()
    out = Path(args.output_dir).resolve()
    cmd = [sys.executable, "pipeline_orchestrator.py", args.mode, "--config", str(config), "--output-dir", str(out)]
    if args.mode == "parallel-edges":
        cmd += ["--program-name", args.program_name, "--tool-name", args.tool_name, "--algorithm", args.algorithm]
    cmd += args.extra
    print("$", " ".join(cmd), f"(in {settings.CGRIZZ})")
    sys.exit(subprocess.run(cmd, cwd=settings.CGRIZZ).returncode)


def cmd_tables(args):
    results = Path(args.results or settings.RESULTS).resolve()
    if not any(results.glob("results_*_*")):
        sys.exit(f"no results_<tool>_<bench>/ directories in {results}: "
                 f"run `replicate.py download --results` or pass --results <dir>")
    env = dict(os.environ, CGRIZZ_RESULTS=str(results))
    scripts = [s for s in PAPER_SCRIPTS if not args.only or s[0] in args.only]
    rc = 0
    for script, what in scripts:
        print(f"\n{'=' * 80}\n{script}: {what}\n{'=' * 80}", flush=True)
        rc |= subprocess.run([sys.executable, script], cwd=settings.REPO / "scripts" / "paper", env=env).returncode
    sys.exit(rc)


def cmd_package(args):
    from replication import archive
    if args.what == "inputs":
        config_files = args.config or sorted(settings.PAPER_CONFIGS.glob("*.json"))
        archive.package_inputs(config_files, Path(args.out))
    else:
        archive.package_results(Path(args.src), Path(args.out), args.include)


def cmd_restore_tools(args):
    from replication import archive
    archive.restore_tools(Path(args.root or settings.RESULTS))


def cmd_check(args):
    from replication import workspace
    sys.exit(0 if workspace.check_prerequisites() else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    tools = [t[0] for t in settings.TOOL_ALGOS]

    def program_args(p):
        p.add_argument("--program", action="append", help="only this program (repeatable)")
        p.add_argument("--programs-file", help="only the programs listed in this file, one per line")

    p = sub.add_parser("download", help="fetch benchmarks / archived inputs / archived results")
    p.add_argument("--bench", action="append", choices=["cats", "njr", "xcorpus"],
                   help="benchmark to fetch (repeatable; default: all)")
    p.add_argument("--inputs", action="store_true", help="archived paper inputs (programs/, input_data/) from Zenodo")
    p.add_argument("--results", action="store_true", help="archived paper results from Zenodo (into data/paper_results)")
    p.add_argument("--only", action="append", metavar="PREFIX",
                   help="with --results: only archives whose name starts with this, e.g. results_ (repeatable)")
    p.set_defaults(func=cmd_download)

    p = sub.add_parser("callgraphs", help="generate call graphs and boundaries with JCG")
    p.add_argument("--bench", required=True, metavar="BENCH",
                   help="cats, njr, xcorpus, or <name> for your own programs in data/benchmarks/<name>/")
    p.add_argument("--tool", action="append", choices=tools, help="SA tool (repeatable; default: all three)")
    p.add_argument("--type", choices=["dynamic", "static", "boundary"], default="boundary",
                   help="boundary (default) also produces the dynamic and static call graphs it needs")
    program_args(p)
    p.add_argument("--retry-failed", action="store_true", help="retry programs recorded in missed_projects.txt")
    p.add_argument("--memory", default=settings.JVM_MEMORY, help=f"JVM -Xmx in the container (default {settings.JVM_MEMORY})")
    p.add_argument("--jcg-commit", help="JCG fork commit for every tool (default: the commit the paper used for "
                                        "this benchmark and tool, see replication/settings.py; branch head for new benchmarks)")
    p.add_argument("--no-build", action="store_true", help="reuse an already built image")
    p.set_defaults(func=cmd_callgraphs)

    p = sub.add_parser("configs", help="write pipeline configs for a benchmark")
    p.add_argument("--bench", required=True, metavar="BENCH",
                   help="cats, njr, xcorpus, or <name> for your own programs in data/benchmarks/<name>/")
    p.add_argument("--tool", action="append", choices=tools)
    program_args(p)
    p.add_argument("--sort", action="store_true", help="order programs by analysable boundaries, fewest first")
    p.add_argument("--analysable-only", action="store_true",
                   help="drop programs whose boundaries are all removed by the pipeline's pre-filters")
    p.add_argument("--suffix", default="", help="appended to the file name, e.g. _sorted")
    p.add_argument("--out", help=f"output directory (default {settings.GENERATED_CONFIGS.relative_to(settings.REPO)})")
    p.set_defaults(func=cmd_configs)

    p = sub.add_parser("setup", help="clone SA tools and copy programs/boundaries for configs into the workspace")
    p.add_argument("--config", action="append", help="config file (repeatable; default: configs/paper/*.json)")
    p.add_argument("--tools-only", action="store_true", help="only clone tools/")
    p.add_argument("--build-images", action="store_true", help="also pre-build CGRizz's two Docker images")
    p.add_argument("--overwrite", action="store_true", help="replace programs/boundaries already in the workspace")
    p.set_defaults(func=cmd_setup)

    p = sub.add_parser("run", help="run CGRizz (pipeline_orchestrator.py) on a config")
    p.add_argument("--config", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--mode", choices=["parallel-all", "parallel-edges"], default="parallel-all")
    p.add_argument("--program-name")
    p.add_argument("--tool-name")
    p.add_argument("--algorithm")
    p.add_argument("extra", nargs=argparse.REMAINDER, help="passed to pipeline_orchestrator.py after --")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("tables", help="regenerate the paper's tables/charts")
    p.add_argument("--results", help="results root with results_<tool>_<bench>/ (default data/paper_results)")
    p.add_argument("--only", action="append", choices=[s[0] for s in PAPER_SCRIPTS])
    p.set_defaults(func=cmd_tables)

    p = sub.add_parser("package", help="(authors) build the Zenodo archives")
    p.add_argument("what", choices=["inputs", "results"])
    p.add_argument("--out", required=True, help="output .tar.gz")
    p.add_argument("--config", action="append", help="inputs: configs to include (default: configs/paper/*.json)")
    p.add_argument("--src", help="results: results root to read")
    p.add_argument("--include", nargs="+", help="results: sub-directories of --src to include")
    p.set_defaults(func=cmd_package)

    p = sub.add_parser("restore-tools", help="turn <dir>.<tool>.diff files in a results root back into tool copies")
    p.add_argument("--root", help="default: data/paper_results")
    p.set_defaults(func=cmd_restore_tools)

    p = sub.add_parser("check", help="check prerequisites")
    p.set_defaults(func=cmd_check)

    args = ap.parse_args()
    if getattr(args, "extra", None) and args.extra[0] == "--":
        args.extra = args.extra[1:]
    args.func(args)


if __name__ == "__main__":
    main()
