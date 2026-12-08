# Experiments

Setup, data and scripts for the experiments of *Agentic Root Cause Reasoning and Localization
of Unsoundness in Static Call Graph Analysis* ([arXiv:2611.29745](https://arxiv.org/abs/2611.29745)).
For CGRizz itself, see the [main README](../README.md).

Commands below run from this directory. The driver is [replicate.py](replicate.py)
(`python replicate.py <command> -h`):

| Command | What it does |
|---|---|
| `download` | fetch the benchmarks (CATS, NJR-1, xcorpus), or with `--results` our results from Zenodo |
| `callgraphs` | static and dynamic call graphs and boundaries with JCG (Docker) |
| `configs` | pipeline configs from the boundaries |
| `setup` | fill `tools/`, `programs/` and `input_data/` next to `CGRizz/` for a set of configs |
| `run` | run CGRizz on a config |
| `tables` | rebuild the paper's tables and charts from a results directory |
| `check` | check prerequisites |

```bash
pip install -r requirements.txt     # CGRizz's requirements plus numpy, scikit-learn, matplotlib
python replicate.py check
```

The [main README](../README.md#requirements) lists the system requirements. To skip installing
them, use the container in [docker/](docker/README.md): `experiments/docker/run.sh` gives a
shell in the repository root with Java 8, Maven, Python and the Docker CLI; `cd experiments`
and every command below works in it. Besides those,
`callgraphs` runs JCG with a 400 GB heap as in our runs; lower it with `--memory`.

`callgraphs`, `configs` and `setup` also work on programs of your own: put each one in
`data/benchmarks/<name>/<P>/` with its jars, a `jcg.conf` and `src/`, then pass `--bench <name>`.

## Paper setup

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

There are two levels.

## Level A: rebuild the tables from our results (minutes, no API cost)

Our results are on Zenodo (`cgrizz_results.zip`, 405 MB; 1.3 GB unpacked). For every tool and
benchmark they hold each analysed boundary's report, test cases, oracles, logs and grouping
report, plus the three warning-instrumented tools. They don't hold the call graphs or
boundaries; Level B regenerates those.

```bash
python replicate.py download --results          # Zenodo -> experiments/data/paper_results/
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

The tables count the NJR and xcorpus programs the paper reports. The Soot results also
contain 7 other NJR programs and 2 other xcorpus programs (checkstyle, commons-collections):
Soot ran on them too, and their representatives grouped boundaries of the reported
programs, which the tables count as grouped.

`data/paper_results/tools/{wala,opal,soot}/` are the deployment-phase tools of RQ3: the
pinned tool with the `[UNSOUNDNESS]` warnings of every successful representative merged in,
duplicates removed, and compile-checked. `FULL_WARNING_README.md` and
`FULL_WARNING_MANIFEST.json` in each list the merged warnings.

The material for RQ2 (tool developer support) and RQ4 (refactoring) is in
[scripts/artifact/](scripts/artifact/): the bug reports sent to the WALA, Soot and OPAL
maintainers, the manual analysis of groups, and the RQ4 case studies. The evaluations added
in the rebuttal (grouping correctness, feedback stability, warning coverage on the hold-out
programs) are in [scripts/rebuttal/](scripts/rebuttal/README.md), with their samples,
verdicts, reviews and coverage tables.

## Level B: regenerate the inputs and rerun CGRizz

**1. Benchmarks, call graphs and boundaries.**

```bash
python replicate.py download                    # CATS + xcorpus (git), NJR-1 (Zenodo, 2.6 GB)
python replicate.py callgraphs --bench cats     # likewise njr, xcorpus (hours to days; Docker)
python replicate.py setup --build-images        # pinned tools/, programs/boundaries for configs/paper/*, Docker images
```

Benchmarks: [CATS](https://github.com/UTD-FAST-Lab/CATS-Microbenchmark) (repackaged from
[Judge, ISSTA'19](https://doi.org/10.1145/3293882.3330555)),
[NJR-1](https://zenodo.org/records/8015477), and
[xcorpus](https://github.com/UTD-FAST-Lab/xcorpus_recall_benchmark).
Commits and checksums are pinned in [replication/settings.py](replication/settings.py).

We generated the boundaries between April and October 2026, while our JCG fork was still
changing, and the version matters: later commits changed how `CompareCGs` matches call sites.
By default, `callgraphs` builds the commit that produced each (benchmark, tool) set in the
paper (`JCG_PAPER_COMMITS` in [replication/settings.py](replication/settings.py), one Docker
image per commit). Regenerating CATS `CFNE1` for WALA this way reproduces our
`boundaries.json` byte for byte; with the branch head it gives 142 of the 150 boundaries.
Dynamic call graphs come from running the program, so programs with nondeterministic
behaviour (threads, time, I/O) can differ in a few edges.

**2. Run CGRizz.**

```bash
python replicate.py run --config configs/paper/pipeline_config_cats_WALA_0-CFA.json \
                         --output-dir results/results_wala_cats
python replicate.py tables --results results
```

The `tables` scripts read `<results>/results_<tool>_<bench>/`, so use exactly one output
directory per tool and benchmark with those names.

Representatives from one benchmark also group boundaries of another, and the paper's numbers
include this. For each tool we ran the benchmarks in this order, passing the earlier results
with `--prev-results` (arguments after `--` go to `pipeline_orchestrator.py`, which runs in
`CGRizz/`, so give absolute paths):

```bash
T=wala; A=WALA_0-CFA; R=$PWD/results  # likewise soot/Soot_SPARK, opal/OPAL_0-CFA
python replicate.py run --config configs/paper/pipeline_config_cats_$A.json \
       --output-dir $R/results_${T}_cats
python replicate.py run --config configs/paper/pipeline_config_njr_${A}_sorted.json \
       --output-dir $R/results_${T}_njr -- --prev-results $R/results_${T}_cats
python replicate.py run --config configs/paper/pipeline_config_xcorpus_${A}_sorted.json \
       --output-dir $R/results_${T}_xcorpus -- --prev-results $R/results_${T}_cats $R/results_${T}_njr
```

Before each run, every oracle in `--prev-results` is run on the new boundaries, and
matches are grouped under that earlier representative (for Soot, CATS representatives
grouped 170 NJR boundaries this way). One exception: OPAL's NJR run started before its CATS
run, so leave out `--prev-results` for OPAL on NJR.

Expect variation: agents are not deterministic, so individual boundaries may succeed, fail
or be grouped differently, though the totals should be close to ours. The paper's runs used
the models in [CGRizz/config.py](../CGRizz/config.py). A successful boundary took 35 minutes
on average (median 29; 103 hours in total for the 176 successful boundaries, see
`runtime_analysis.py`), and failed boundaries run through every retry. CATS with WALA
(18 boundaries in the RQ1 table, 15 reasoned) is the cheapest pair to start with.

For RQ3, run each tool on its `_8_holdout` config, merge the warnings of the training runs,
and run the merged tool on the hold-out programs. See
[scripts/rebuttal/warning_tool_evaluation](scripts/rebuttal/README.md#rq3-warning-tool-on-the-hold-out-programs).

## Layout

```
replicate.py            the driver
docker/                 container with the host-side requirements (Java, Maven, Python, Docker CLI)
replication/            its implementation (settings.py: pinned versions; benchmarks.py: benchmark layouts)
configs/paper/          exact configs of the paper; configs/all_programs/: every program
scripts/paper/          the paper's tables and charts
scripts/rebuttal/       grouping, feedback and hold-out warning evaluations
scripts/artifact/       bug reports, manual analysis, RQ4 case studies
scripts/helpers/        one-off analysis helpers used while writing the paper
# created by replicate.py (git-ignored)
data/benchmarks/        downloaded benchmarks
data/paper_results/     downloaded results
configs/generated/      configs written by `replicate.py configs`
```
