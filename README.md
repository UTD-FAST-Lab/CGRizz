# CGRizz: agentic root-cause reasoning for unsound call graphs

Static call-graph tools such as WALA, Soot and OPAL can't soundly model every dynamic
Java feature: reflection, dynamic proxies, `Unsafe`, native callbacks, class loading,
and more. When they miss an edge, they rarely say where or why. CGRizz finds those
missed edges, explains them, and turns each explanation into a warning built into the tool.

- **Training.** CGRizz compares a program's static call graph with its dynamic one. Each
  edge that runs at runtime but is missing statically is a *boundary*. For each boundary,
  Claude agents propose a root cause. CGRizz accepts it only when three independent checks
  agree: a minimal test case that reproduces the miss, runtime instrumentation that sees the
  pattern in the real program, and a `[UNSOUNDNESS]` warning injected into the tool's own
  source that fires on the test case. Every other boundary that the instrumentation also
  matches is *grouped* under that root cause, so one reasoned boundary can explain many.
- **Deployment.** The accepted warnings, merged into one build of the tool, flag likely
  unsoundness on new programs without running them.

> 📹 **Video walkthrough (1 min):** [docs/cgrizz-video.mp4](docs/cgrizz-video.mp4)

**Paper:** *Agentic Root Cause Reasoning and Localization of Unsoundness in Static Call
Graph Analysis.* Mohammad Rafieian, Michael Hicks, Shiyi Wei. [arXiv:2611.29745](https://arxiv.org/abs/2611.29745)

```bibtex
@misc{rafieian2026cgrizz,
  title         = {Agentic Root Cause Reasoning and Localization of Unsoundness in Static Call Graph Analysis},
  author        = {Rafieian, Mohammad and Hicks, Michael and Wei, Shiyi},
  year          = {2026},
  eprint        = {2611.29745},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE}
}
```

---

## Contents

1. [How CGRizz works](#how-cgrizz-works)
2. [Requirements](#requirements)
3. [Using CGRizz on your own programs and tools](#using-cgrizz-on-your-own-programs-and-tools)
4. [Replicating the paper](#replicating-the-paper)
5. [Repository layout](#repository-layout)

---

## How CGRizz works

![CGRizz overview: data generation, report generation, test-case generation, instrumentation and validation, tool warning and trace check, grouping and filtering](docs/overview.jpeg)

| Panel | What it does | Agent |
|---|---|---|
| 1 Data generation | JCG builds the static (SCG) and dynamic (DCG) call graphs; edges only in the DCG, filtered to application code, form the boundary queue | – |
| 2 Report generation | Reason about why the tool missed the edge → `unsoundness_report.json` | Reporting agent (`fn-edge-analyzer`) |
| 3 Test-case generation | Two minimal Maven projects: one reproduces the miss, one lacks the root cause | Test-case agent (`test-case-generator`) |
| 4 Instrumentation & validation | ASM Java agent (oracle) for the root-cause pattern; it must fire on the target program and the test case (pattern check), and the tool must really miss the edge on the test case (boundary check) → witness | Instrumentation agent (`instrumentation`) |
| 5 Tool warning & trace check | Inject one `[UNSOUNDNESS]` log at the failure point in the tool's source, rebuild, rerun; the log must name the expected method (trace check). Outputs the warning-instrumented tool (G1) and the validated report with test cases (G2) | Warning agent (`root-cause-annotator`) |
| 6 Grouping & filtering | Run the oracle on the remaining boundaries and remove the ones it matches from the queue | – |

Failed checks feed back into earlier stages (`MAX_LOOPS`, `ANNOTATION_MAX_RETRIES` in
[CGRizz/config.py](CGRizz/config.py)). Boundaries are processed in config order. After each
success, its oracle runs on every remaining boundary and prunes the ones it matches
(`pruning_report.json`). The agents are defined in [CGRizz/.claude/agents/](CGRizz/.claude/agents/).

Each boundary gets a result directory:

```
<output-dir>/<program>/<TOOL>/<ALGO>/b<i>_<Caller.method>__<Callee.method>/
├── unsoundness_report.json   root cause: pattern_class, evidence, toolLimitation, code location
├── test_case/{reproducing,non_reproducing}/   Maven projects (+ oracle.json, instrumentation/)
├── annotated_sa_tool/        the tool's source with the injected [UNSOUNDNESS] warning
├── oracle_target.json        oracle run on the real program
├── pruning_report.json       boundaries grouped under this one
├── pipeline_result.json      success, reason, artifacts, feedback  (authoritative status)
└── pipeline.log
```

## Requirements

- Linux (x86-64), Docker (24+), Git, Python ≥ 3.10
- Java 8 and Maven on the host: the agents build and run the test cases (we used Temurin 8u342 and Maven 3.6.3)
- [Claude Code](https://claude.com/claude-code) authenticated on the host (`claude` CLI, or
  `ANTHROPIC_API_KEY`). Models are set in [CGRizz/config.py](CGRizz/config.py).
- Disk: about 2.4 GB for the three SA tools (`tools/`), 2.6 GB to download NJR-1, and up to
  about 1.3 GB per *successful* boundary (each one keeps an annotated, built copy of the tool)
- Memory: JCG runs with `-Xmx400G` as in the paper; lower it with `--memory`

```bash
pip install -r requirements.txt
python replicate.py check
```

All commands below go through [replicate.py](replicate.py) (`python replicate.py <command> -h`).

## Using CGRizz on your own programs and tools

### 1. Put your programs in place

One directory per program under `data/benchmarks/<name>/`:

```
data/benchmarks/mybench/MyApp/
├── myapp.jar          the program (plus any dependency jars, mounted as /repo)
├── jcg.conf           JCG project file, see below
└── src/               Java sources (optional, but the agents reason much better with them)
```

```json
{
  "name": "MyApp",
  "target": "/repo/myapp.jar",
  "java": 8,
  "main": "com.example.Main",
  "jvm_args": ["-Djava.library.path=/repo/"],
  "cp": [{"path": "/repo/myapp.jar"}, {"path": "/repo/dependency.jar"}]
}
```

The dynamic call graph is recorded by running `main`, so the program must run
to completion on its own (a test driver works well, see xcorpus's `EntryPoint_builtinTest`).

### 2. Generate call graphs and boundaries

```bash
python replicate.py callgraphs --bench mybench                # WALA 0-CFA, OPAL 0-CFA, Soot SPARK
python replicate.py callgraphs --bench mybench --tool Soot --program MyApp
```

This builds the JCG image ([CGRizz/jcg/Dockerfile](CGRizz/jcg/Dockerfile), pinned to a commit
of [our JCG fork](https://github.com/mohPYdev/JCG)), then writes for each program:

```
dyncg/<p>/Dynamic/Dynamic/cg.json          dynamic call graph
staticcg/<p>/<TOOL>/<ALGO>/cg.json         static call graph
boundary/<TOOL>/<ALGO>/boundaries.json     dynamic edges the static call graph misses
```

Failures are recorded in `data/benchmarks/<name>/missed_projects.txt` and skipped on later
runs (`--retry-failed` retries them). Each entry in `boundaries.json` has the `caller`, the
`missedCallee`, the call site (`line`, `pc`), what the tool resolved there
(`staticCalleesAtSite`), the call chains from `main` (`tracesLeadingToBoundary`), and its
`impact` (methods reachable only through the edge).

### 3. Make a config and set up the workspace

```bash
python replicate.py configs --bench mybench --sort      # -> configs/generated/pipeline_config_mybench_<TOOL>_<ALGO>.json
python replicate.py setup --config configs/generated/pipeline_config_mybench_WALA_0-CFA.json
```

`setup` clones WALA, Soot and OPAL into `tools/` at the pinned commits. It copies each
program (jars and `src/`) into `programs/<bench>/<p>/` and its boundaries into
`input_data/<bench>/<p>/<TOOL>/<ALGO>/`. Config paths are relative to `CGRizz/`:

```json
{ "analyses": [ {
    "program_name":     "MyApp",
    "target_program":   "../programs/mybench/MyApp",
    "sa_tool_name":     "WALA",
    "sa_algorithm":     "0-CFA",
    "sa_tool":          "../tools/wala",
    "boundaries_file":  "../input_data/mybench/MyApp/WALA/0-CFA/boundaries.json",
    "main_class":       "com.example.Main",
    "program_jar_path": "../programs/mybench/MyApp/jars"
} ] }
```

Programs are processed in config order. A boundary that is grouped is never reasoned about
itself, so the order decides which boundary represents each group. `--sort` puts programs
with the fewest boundaries first.

### 4. Run CGRizz

```bash
python replicate.py run --config configs/generated/pipeline_config_mybench_WALA_0-CFA.json --output-dir results/mybench_wala
```

This runs `pipeline_orchestrator.py parallel-all` in `CGRizz/`. Other modes:

```bash
cd CGRizz
# one analysis entry (all its boundaries, with grouping)
python pipeline_orchestrator.py parallel-edges --config <cfg> --program-name MyApp \
       --tool-name WALA --algorithm 0-CFA --output-dir ../results/x
# one boundary, no grouping (debugging)
python pipeline_orchestrator.py single --program-name MyApp --target-program ../programs/mybench/MyApp \
       --main-class com.example.Main --sa-tool-name WALA --sa-algorithm 0-CFA --sa-tool ../tools/wala \
       --boundaries ../input_data/mybench/MyApp/WALA/0-CFA/boundaries.json --boundary-index 0 \
       --program_jar_path ../programs/mybench/MyApp/jars --output-dir ../results/x
```

Rerunning on the same `--output-dir` resumes: boundaries already analyzed or grouped are
skipped. `--prev-results <dir>...` pre-groups a new queue with the oracles of an earlier run
(`--report-prededup` uses its `pruning_report.json` files instead of rerunning oracles).

### 5. Build a warning-instrumented tool

The `annotated_sa_tool/` of every successful boundary carries one probe. Merging them gives
the deployment-phase tool used for RQ3. [scripts/rebuttal/warning_tool_evaluation/](scripts/rebuttal/warning_tool_evaluation/)
has the merge scripts we used (`build_check/extract.py`, `merge.py`), with the list of hunks
kept and dropped. It also has the scripts that run the merged tool on new programs
(`run_full_warning_<tool>.sh`).

### Adding another static analysis tool

CGRizz drives the SA tools through JCG adapters in Docker:

1. **JCG adapter.** Add the tool to the JCG fork: an adapter that outputs `cg.json` for the
   project in `jcg.conf`. For the annotation stage, also add a version of the adapter that
   builds the tool from a mounted source tree. The `instrumentation` branch does this for
   `/WALA`, `/OPAL` and `/SOOT`; see [CGRizz/jcg/TC_entrypoint.sh](CGRizz/jcg/TC_entrypoint.sh).
2. **Docker images.** Install the tool in [CGRizz/jcg/Dockerfile](CGRizz/jcg/Dockerfile)
   (call graphs and test-case analysis) and [CGRizz/jcg/TC.Dockerfile](CGRizz/jcg/TC.Dockerfile)
   (annotated builds), and add its build step to `TC_entrypoint.sh` under `SA_FRAMEWORK`.
3. **Interfaces.** Mount the annotated source in
   [CGRizz/jcg/annotation_interface.py](CGRizz/jcg/annotation_interface.py) (`static_callgraph`,
   one branch per framework) and add `<TOOL>_ORG_PATH`.
4. **Source and configs.** Put the pristine source in `tools/<tool>/`, add it to `SA_TOOLS` and
   `TOOL_ALGOS` in [replication/settings.py](replication/settings.py), and use its adapter
   name as `sa_tool_name` in configs.
5. **Agents.** The agents are tool-agnostic: [root-cause-annotator](CGRizz/.claude/agents/root-cause-annotator.md)
   finds the injection point in whatever source tree it gets. A paragraph on the new tool's
   layout and logging conventions can help it.

## Replicating the paper

Paper setup: WALA 0-CFA, OPAL 0-CFA and Soot SPARK, on CATS (all programs), 25 NJR-1
programs and xcorpus (javacc, nekohtml, fitjava reported), plus 8 hold-out NJR programs for
RQ3. The exact configs are in [configs/paper/](configs/paper/):

| Config | Programs | Used for |
|---|---|---|
| `pipeline_config_cats_<TOOL>_<ALGO>.json` | 89–91 CATS programs | RQ1 (training) |
| `pipeline_config_njr_<TOOL>_<ALGO>_sorted.json` | 25 NJR programs | RQ1 (training) |
| `pipeline_config_xcorpus_<TOOL>_<ALGO>_sorted.json` | 10–21 xcorpus programs; the first 3 are reported | RQ1 (training) |
| `pipeline_config_njr_<TOOL>_<ALGO>_8_holdout.json` | 8 unseen NJR programs | RQ3 (generalization) |

Use these files as they are. Their program order, which decides group representatives,
came from an earlier exploratory run and can't be regenerated from the boundaries alone.

There are three levels, from cheapest to most complete.

### Level A: rebuild the tables from our results (minutes, no API cost)

```bash
python replicate.py download --results --only results_   # Zenodo -> data/paper_results/
python replicate.py tables                      # all paper scripts
python replicate.py tables --only RQ1_table.py
```

| Script | Produces |
|---|---|
| [RQ1_table.py](scripts/paper/RQ1_table.py) | RQ1: reasoned / grouped / failed boundaries per benchmark and tool (1,459 boundaries; 151 reasoned, 1,227 grouped, 81 failed) |
| [RQ1_chart.py](scripts/paper/RQ1_chart.py) | RQ1 chart: group sizes per reasoned boundary |
| [RQ1_feedback.py](scripts/paper/RQ1_feedback.py), [RQ1_feedback_extended.py](scripts/paper/RQ1_feedback_extended.py), [RQ1_feedback_report_loops.py](scripts/paper/RQ1_feedback_report_loops.py) | RQ1: which checks gave feedback, and how often the outer loop revised a report |
| [runtime_analysis.py](scripts/paper/runtime_analysis.py) | RQ1 cost: wall-clock time per boundary |
| [RQ3.py](scripts/paper/RQ3.py) | RQ3: generalization of root-cause groups: 5-fold cross-validation over programs, and CATS → real-world coverage |

Our results also include every boundary's report, test cases, oracle and annotation.
Annotated tool copies are stored as diffs against the pinned tool. To get the
directories back (about 1.3 GB each):

```bash
python replicate.py setup --tools-only           # pristine WALA/Soot/OPAL in tools/
python replicate.py restore-tools                # every <dir>.<tool>.diff -> <dir>/
```

The material for RQ2 (tool developer support) and RQ4 (refactoring) is in
[scripts/artifact/](scripts/artifact/): the bug reports sent to the WALA, Soot and OPAL
maintainers, the manual analysis of groups, and the RQ4 case studies. The evaluations added
in the rebuttal (grouping correctness, feedback stability, warning coverage on the hold-out
programs) are in [scripts/rebuttal/](scripts/rebuttal/README.md).

### Level B: rerun CGRizz on our inputs

```bash
python replicate.py download --inputs           # programs/ + input_data/ exactly as we used them
python replicate.py setup --build-images        # pinned tools/, Docker images
python replicate.py run --config configs/paper/pipeline_config_cats_WALA_0-CFA.json \
                         --output-dir results/results_wala_cats
python replicate.py tables --results results
```

The `tables` scripts read `<results>/results_<tool>_<bench>/`, so use exactly one output
directory per tool and benchmark with those names.

Representatives from one benchmark also group boundaries of another, and the paper's numbers
include this. For each tool we ran the benchmarks in this order, passing the earlier results
with `--prev-results` (arguments after `--` go to `pipeline_orchestrator.py`; paths are
relative to `CGRizz/`):

```bash
T=wala; A=WALA_0-CFA                 # likewise soot/Soot_SPARK, opal/OPAL_0-CFA
python replicate.py run --config configs/paper/pipeline_config_cats_$A.json \
       --output-dir results/results_${T}_cats
python replicate.py run --config configs/paper/pipeline_config_njr_${A}_sorted.json \
       --output-dir results/results_${T}_njr -- --prev-results ../results/results_${T}_cats
python replicate.py run --config configs/paper/pipeline_config_xcorpus_${A}_sorted.json \
       --output-dir results/results_${T}_xcorpus -- --prev-results ../results/results_${T}_cats ../results/results_${T}_njr
```

Before each run, every oracle in `--prev-results` is run on the new boundaries, and
matches are grouped under that earlier representative (for Soot, CATS representatives
grouped 170 NJR boundaries this way). One exception: OPAL's NJR run started before its CATS
run, so leave out `--prev-results` for OPAL on NJR.

Expect variation: agents are not deterministic, so individual boundaries may succeed, fail
or be grouped differently, though the totals should be close to ours. The paper's runs used
the models in [CGRizz/config.py](CGRizz/config.py). A successful boundary took 35 minutes
on average (median 29; 103 hours in total for the 176 successful boundaries, see
`runtime_analysis.py`), and failed boundaries run through every retry. CATS with WALA
(18 boundaries in the RQ1 table, 15 reasoned) is the cheapest pair to start with.

For RQ3, run each tool on its `_8_holdout` config, merge the warnings of the training runs,
and run the merged tool on the hold-out programs. See
[scripts/rebuttal/warning_tool_evaluation](scripts/rebuttal/README.md#rq3-warning-tool-on-the-hold-out-programs).

### Level C: regenerate the inputs from the benchmarks

```bash
python replicate.py download                    # CATS + xcorpus (git), NJR-1 (Zenodo, 2.6 GB)
python replicate.py callgraphs --bench cats     # likewise njr, xcorpus (hours to days; Docker)
python replicate.py setup                       # copies programs/boundaries for configs/paper/*
```

Benchmarks: [CATS](https://github.com/UTD-FAST-Lab/CATS-Microbenchmark) (repackaged from
[Judge, ISSTA'19](https://doi.org/10.1145/3293882.3330555)),
[NJR-1](https://zenodo.org/records/8015477), and xcorpus (UTD-FAST-Lab/xcorpus_recall_benchmark).
Commits and checksums are pinned in [replication/settings.py](replication/settings.py).

We generated the boundaries between April and October 2026, while our JCG fork was still
changing, and the version matters: later commits changed how `CompareCGs` matches call sites.
By default, `callgraphs` builds the commit that produced each (benchmark, tool) set in the
paper (`JCG_PAPER_COMMITS` in [replication/settings.py](replication/settings.py), one Docker
image per commit). Regenerating CATS `CFNE1` for WALA this way reproduces the archived
`boundaries.json` byte for byte; with the branch head it gives 142 of the 150 boundaries.
Dynamic call graphs come from running the program, so programs with nondeterministic
behaviour (threads, time, I/O) can differ in a few edges. Level B uses the exact inputs.

### For the authors: publishing the Zenodo record

`download --inputs` and `download --results` fetch the files of one Zenodo record
(`ZENODO_RECORD` in [replication/settings.py](replication/settings.py)). To build its files:

```bash
OUT=/path/to/zenodo_upload; RES=/path/to/agentic_cg_unsoundness_icse27
# inputs: from a fresh `setup` (not a workspace the agents have written into)
python replicate.py setup && python replicate.py package inputs --out $OUT/cgrizz_inputs.tar.gz
# results: one archive per directory; tool copies are stored as diffs against tools/
for d in results_{wala,opal,soot}_{cats,njr,xcorpus} rebuttal failure_analysis failed_regrouping; do
  python replicate.py package results --src $RES --include $d --out $OUT/$d.tar.gz
done
```

Upload the files to the record (a new version of an existing record gets a new record id),
then set `ZENODO_RECORD`. The full `results_<tool>_<bench>/` directories are needed: the
curated `paper_results/` subset gives a different RQ1 table.

## Repository layout

```
CGRizz/                     the pipeline
  pipeline_orchestrator.py  entry point: single / parallel-edges / parallel-all, resume, grouping
  config.py                 models, retry limits, output file names
  pipeline/                 state, stages, agents, oracle runs, pre-filters (sampler.py)
  .claude/agents/           the four agents (Markdown with frontmatter)
  jcg/                      Dockerfiles and interfaces that run the SA tools through JCG
replicate.py                download / callgraphs / configs / setup / run / tables
replication/                its implementation (benchmarks.py: per-benchmark layouts)
configs/paper/              exact configs of the paper; configs/all_programs/: every program
scripts/paper/              the paper's tables and charts
scripts/rebuttal/           grouping, feedback and hold-out warning evaluations
scripts/artifact/           bug reports, manual analysis, RQ4 case studies
scripts/helpers/            one-off analysis helpers used while writing the paper
docs/                       overview figure and video
# created by replicate.py (git-ignored)
data/benchmarks/            downloaded benchmarks
data/paper_results/         downloaded results
tools/ programs/ input_data/   workspace CGRizz reads
```
