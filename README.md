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

📹 **Video walkthrough (1 min)**

https://github.com/user-attachments/assets/2d169efb-53e7-44ec-b76c-75bdd297fac7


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
3. [Quick start: one CATS program with WALA](#quick-start-one-cats-program-with-wala)
4. [Running CGRizz](#running-cgrizz): [inputs](#inputs), [boundaries](#generating-boundaries),
   [configuration](#configuration), [orchestrator](#the-orchestrator), [outputs](#outputs), [settings](#settings)
5. [Adding another static analysis tool](#adding-another-static-analysis-tool)
6. [Replicating the paper](#replicating-the-paper)
7. [Repository layout](#repository-layout)
8. [License](#license)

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

Each boundary's results are described in [Outputs](#outputs).

## Requirements

- Linux (x86-64), Docker (24+), Git, Python ≥ 3.10
- Java 8 and Maven on the host. The agents build and run test cases, and the oracles run the
  real program (we used Temurin 8u342 and Maven 3.6.3).
- [Claude Code](https://claude.com/claude-code) authenticated on the host (`claude` CLI, or
  `ANTHROPIC_API_KEY`). The models are set in [CGRizz/config.py](CGRizz/config.py).
- Disk: the tool's source (WALA: about 90 MB), plus up to about 1.3 GB per *successful*
  boundary, which keeps an annotated, built copy of the tool.
- A Dockerfile is provided in the [experiments](experiments/docker) directory. 

```bash
pip install -r CGRizz/requirements.txt
```

## Quick start: one CATS program with WALA

This runs CGRizz on `Unsafe1` from the [CATS microbenchmark](https://github.com/UTD-FAST-Lab/CATS-Microbenchmark):
`Demo.main` stores an object into a field with `sun.misc.Unsafe.compareAndSwapObject` and then
calls a method on it, and WALA 0-CFA misses that call. Commands run from the repository root.

**1. The static analysis tool.** CGRizz edits a copy of the tool's source, so it needs a
checkout of its own:

```bash
git clone https://github.com/wala/WALA.git tools/wala
git -C tools/wala checkout 467c74a8650aa39f14cfebc2dbfcc10a72146c80
```

**2. The program.** CGRizz needs the program's jar, a JCG project file (`jcg.conf`), and its
sources for the agents to read. CATS ships all three:

```bash
git clone https://github.com/UTD-FAST-Lab/CATS-Microbenchmark.git /tmp/cats
P=programs/cats/Unsafe1
mkdir -p $P
cp /tmp/cats/programs/Unsafe1/{Unsafe1.jar,jcg.conf} $P/
cp -r /tmp/cats/benchmarks/Unsafe/Unsafe1/src $P/src
```

**3. Call graphs and boundaries.** Build the JCG image (CGRizz uses the same image for its
test cases; the first build takes a while), record the dynamic call graph, compute WALA's
static call graph, and compare them:

```bash
docker build -t jcg_image_test_case --build-arg UID=$(id -u) --build-arg GID=$(id -g) CGRizz/jcg

P=$PWD/programs/cats/Unsafe1; mkdir -p $P/callgraphs
for A in "Dynamic Dynamic" "WALA 0-CFA"; do set -- $A
  docker run --rm \
    --mount type=bind,source=$P,target=/repo,readonly \
    --mount type=bind,source=$P/jcg.conf,target=/jcg-conf/Unsafe1.conf,readonly \
    --mount type=bind,source=$P/callgraphs,target=/out \
    jcg_image_test_case 30m 8G runMain Evaluation --input /jcg-conf/ --output /out \
    --adapter $1 --algorithm-prefix $2 --project-prefix Unsafe1
done

B=$PWD/input_data/cats/Unsafe1/WALA/0-CFA; mkdir -p $B
docker run --rm \
  --mount type=bind,source=$P/callgraphs/Unsafe1,target=/cg,readonly \
  --mount type=bind,source=$B,target=/output \
  jcg_image_test_case 30m 8G runMain CompareCGs \
  --input1 /cg/WALA/0-CFA/cg.json --input2 /cg/Dynamic/Dynamic/cg.json \
  --mainClass cats.unsafe1.unsafe.Demo --output /output \
  --showPrecisionRecall all --showBoundaries --nonStrict
```

This takes about two minutes and writes `input_data/cats/Unsafe1/WALA/0-CFA/boundaries.json`
with about 150 boundaries. Almost all of them are inside the JDK; CGRizz keeps the one in
application code (see [Inputs](#inputs)). You can ignore `tee: /log.txt: Permission denied`:
the image's entrypoint tries to keep a copy of its output inside the container.

**4. Run CGRizz** with the ready-made config [CGRizz/examples/unsafe1_wala.json](CGRizz/examples/unsafe1_wala.json):

```bash
cd CGRizz
python pipeline_orchestrator.py parallel-all --config examples/unsafe1_wala.json --output-dir ../results/unsafe1
```

The log shows `total boundaries: 1` and then each stage. A successful run takes about half an
hour. The first run also builds the second Docker image (`jcg_image_annotation`, from
[CGRizz/jcg/TC.Dockerfile](CGRizz/jcg/TC.Dockerfile)).

**5. Look at the result** in `results/unsafe1/Unsafe1/WALA/0-CFA/b<i>_Demo.main__UnsafeTarget.targetMethod/`:

```bash
cd ../results/unsafe1/Unsafe1/WALA/0-CFA/b*/
python -m json.tool pipeline_result.json | head      # "success": true
python -m json.tool unsoundness_report.json          # root cause and where it is in WALA
git -C annotated_sa_tool diff                        # the [UNSOUNDNESS] warning CGRizz added
```

In our run, the report traced the miss to WALA having no model for `compareAndSwapObject`,
so the stored object never reaches the field, and the warning went into
`SSAPropagationCallGraphBuilder.visitInvokeInternal`.

## Running CGRizz

### Inputs

For each program and static analysis tool, CGRizz needs:

| Input | What | Used for |
|---|---|---|
| Program jar(s) | the compiled program and its dependencies | running the oracles on the real program (host Java 8) |
| Main class | the entry point that exercises the program | the dynamic call graph and the oracles |
| Sources | `src/` under the program directory (optional, strongly recommended) | the agents' reasoning |
| Tool source | a git checkout of the tool, e.g. `tools/wala` | copied and annotated for every boundary; keep it pristine |
| `boundaries.json` | edges in the dynamic call graph that the static one misses | the queue of boundaries to explain |

`boundaries.json` is the output of JCG's `CompareCGs`:

```json
{ "boundaries": [ {
    "caller":       {"name": "main", "declaringClass": "Lcats/unsafe1/unsafe/Demo;",
                     "returnType": "V", "parameterTypes": ["[Ljava/lang/String;"]},
    "missedCallee": {"name": "targetMethod", "declaringClass": "Lcats/unsafe1/unsafe/UnsafeTarget;",
                     "returnType": "V", "parameterTypes": []},
    "line": 23, "pc": 72,
    "staticCalleesAtSite": [],
    "tracesLeadingToBoundary": [ ... ],
    "impact": {"totalReachable": 4, "notCovered": 2}
} ] }
```

`line` and `pc` locate the call site, `staticCalleesAtSite` lists what the tool resolved
there, `tracesLeadingToBoundary` gives call chains from `main`, and `impact` counts the
methods reachable only through the edge. Before queueing, CGRizz drops boundaries whose caller
is a JDK or library class (`java.`, `javax.`, `sun.`, `jdk.`, `com.sun.`, `org.xml.`,
`org.w3c.`, `org.ietf.`) and those whose callee the JVM calls itself (class initializers,
finalizers, class loading; the list is `JVM_RUNTIME_EXCLUDED_CALLEES` in
[CGRizz/config.py](CGRizz/config.py)).

### Generating boundaries

Any tool that writes this format works. We use [our JCG fork](https://github.com/mohPYdev/JCG),
which [CGRizz/jcg/Dockerfile](CGRizz/jcg/Dockerfile) builds at a pinned commit, with the
commands of [quick start step 3](#quick-start-one-cats-program-with-wala):

- `Evaluation --adapter Dynamic --algorithm-prefix Dynamic` runs `main` with a Java agent and
  writes `<project>/Dynamic/Dynamic/cg.json`. The program must run to completion on its own
  (a test driver works well).
- `Evaluation --adapter <TOOL> --algorithm-prefix <ALGO>` writes `<project>/<TOOL>/<ALGO>/cg.json`.
  The fork has adapters for `WALA`, `OPAL` and `Soot` (we used `0-CFA`, `0-CFA` and `SPARK`).
- `CompareCGs` writes `boundaries.json` from the two call graphs.

`/repo` is the directory with the program's jars, and `jcg.conf` describes the program:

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

The two arguments before `runMain` are the timeout and the JVM heap (`-Xmx`).

### Configuration

A config lists one entry per (program, tool, algorithm). Paths are relative to `CGRizz/`, the
orchestrator's working directory:

```json
{ "analyses": [ {
    "program_name":     "Unsafe1",
    "target_program":   "../programs/cats/Unsafe1",
    "sa_tool_name":     "WALA",
    "sa_algorithm":     "0-CFA",
    "sa_tool":          "../tools/wala",
    "boundaries_file":  "../input_data/cats/Unsafe1/WALA/0-CFA/boundaries.json",
    "main_class":       "cats.unsafe1.unsafe.Demo",
    "program_jar_path": "../programs/cats/Unsafe1/Unsafe1.jar"
} ] }
```

| Field | Meaning |
|---|---|
| `program_name` | name used in output paths and grouping reports |
| `target_program` | program directory; the agents read its `src/` |
| `sa_tool_name`, `sa_algorithm` | the JCG adapter and algorithm (`WALA`/`0-CFA`, `OPAL`/`0-CFA`, `Soot`/`SPARK`) |
| `sa_tool` | the tool's source checkout |
| `boundaries_file` | the program's `boundaries.json` for this tool and algorithm |
| `main_class` | entry point for the oracle runs |
| `program_jar_path` | a jar, or a directory whose `*.jar` files form the classpath |

Entries and their boundaries are processed in order. A boundary that gets grouped is never
reasoned about itself, so the order decides which boundary represents each group.

### The orchestrator

Run [pipeline_orchestrator.py](CGRizz/pipeline_orchestrator.py) from `CGRizz/`, since config
paths are relative to it. The agents come from `CGRizz/.claude/agents/` wherever you run it.

```bash
# every entry of the config, one boundary at a time, with grouping
python pipeline_orchestrator.py parallel-all   --config <cfg> --output-dir <out>
# one entry of the config
python pipeline_orchestrator.py parallel-edges --config <cfg> --output-dir <out> \
       --program-name Unsafe1 --tool-name WALA --algorithm 0-CFA
# one boundary, no filters and no grouping (debugging); --boundary-index is its index in boundaries.json
python pipeline_orchestrator.py single --program-name Unsafe1 --target-program ../programs/cats/Unsafe1 \
       --main-class cats.unsafe1.unsafe.Demo --sa-tool-name WALA --sa-algorithm 0-CFA --sa-tool ../tools/wala \
       --boundaries ../input_data/cats/Unsafe1/WALA/0-CFA/boundaries.json --boundary-index 27 \
       --program_jar_path ../programs/cats/Unsafe1/Unsafe1.jar --output-dir <out>
```

- **Resume.** Rerunning on the same `--output-dir` skips boundaries that already have a
  `pipeline_result.json` or were grouped by a successful one.
- **Grouping across runs.** `--prev-results <dir> ...` runs the oracles of earlier successful
  boundaries on the new queue first and groups what they match. With `--report-prededup` it
  reuses their `pruning_report.json` files instead of rerunning the oracles.

### Outputs

Each boundary that CGRizz reasons about gets a directory:

```
<out>/<program>/<TOOL>/<ALGO>/b<index>_<Caller.method>__<Callee.method>/
├── pipeline_result.json      success, reason, identity, artifacts, feedback history
├── unsoundness_report.json   the root cause (see below)
├── test_case/
│   ├── reproducing/          Maven project in which the tool misses the edge, with oracle.json,
│   │                         instrumentation/ (the oracle, a Java agent), and its call graphs
│   └── non_reproducing/      the same program without the root cause
├── oracle_target.json        oracle run on the real program
├── annotated_sa_tool/        the tool with the [UNSOUNDNESS] warning (git diff shows it), and log.txt
├── pruning_report.json       the boundaries grouped under this one, and the oracle runs behind it
├── oracles/, oracles_prededup/   oracle outputs on the other programs
└── pipeline.log
```

`unsoundness_report.json` holds the edge (`caller`, `callerLine`, `target`), a
`pattern_class` (e.g. `native_call_missing_model`), `evidence` from the program's source, and
`toolLimitation`: why the tool misses the edge, a `rootCause` category, and the files and
lines in the tool where it happens. A boundary is *reasoned* if `pipeline_result.json` has
`"success": true`, *failed* if `false`, and *grouped* if it is listed in a successful
boundary's `pruning_report.json` (it then has no directory of its own).

To deploy the warnings, merge the `annotated_sa_tool/` changes of all successful boundaries
into one copy of the tool and build it; its `[UNSOUNDNESS]` lines flag the root causes on new
programs. [experiments/scripts/rebuttal/warning_tool_evaluation/](experiments/scripts/rebuttal/warning_tool_evaluation/)
has the merge scripts we used for the paper.

### Settings

- [CGRizz/config.py](CGRizz/config.py): models, `MAX_LOOPS` (outer retries after a failed
  reproduction), `ANNOTATION_MAX_RETRIES` (warning and trace-check retries), concurrency, and
  the JVM-runtime callee filter.
- [CGRizz/jcg/analysis_interface.py](CGRizz/jcg/analysis_interface.py) and
  [annotation_interface.py](CGRizz/jcg/annotation_interface.py): timeout and JVM heap of the
  Docker runs on test cases (`STATICCG_TIMEOUT`, `STATICCG_MEMORY`, 400G in our runs; lower
  it on smaller machines).
- [CGRizz/.claude/agents/](CGRizz/.claude/agents/): the four agents' instructions.

## Adding another static analysis tool

CGRizz drives the tools through JCG adapters in Docker:

1. **JCG adapter.** Add the tool to the JCG fork: an adapter that writes `cg.json` for the
   project in `jcg.conf`. For the annotation stage, also add a version of the adapter that
   builds the tool from a mounted source tree. The `instrumentation` branch does this for
   `/WALA`, `/OPAL` and `/SOOT`; see [CGRizz/jcg/TC_entrypoint.sh](CGRizz/jcg/TC_entrypoint.sh).
2. **Docker images.** Install the tool in [CGRizz/jcg/Dockerfile](CGRizz/jcg/Dockerfile)
   (call graphs and test-case analysis) and [CGRizz/jcg/TC.Dockerfile](CGRizz/jcg/TC.Dockerfile)
   (annotated builds), and add its build step to `TC_entrypoint.sh` under `SA_FRAMEWORK`.
3. **Interfaces.** Mount the annotated source in
   [CGRizz/jcg/annotation_interface.py](CGRizz/jcg/annotation_interface.py) (`static_callgraph`,
   one branch per framework) and add `<TOOL>_ORG_PATH`.
4. **Config.** Point `sa_tool` at a checkout of the tool and use its adapter name as
   `sa_tool_name`.
5. **Agents.** The agents are tool-agnostic: [root-cause-annotator](CGRizz/.claude/agents/root-cause-annotator.md)
   finds the injection point in whatever source tree it gets. A paragraph on the new tool's
   layout and logging conventions can help it.

## Replicating the paper

The setup, data and scripts for the paper's experiments are in [experiments/](experiments/),
with their own instructions: **[experiments/README.md](experiments/README.md)**.

## Repository layout

```
CGRizz/                     the tool
  pipeline_orchestrator.py  entry point: single / parallel-edges / parallel-all, resume, grouping
  config.py                 models, retry limits, filters, output file names
  pipeline/                 state, stages, agents, oracle runs, pre-filters (sampler.py)
  .claude/agents/           the four agents (Markdown with frontmatter)
  jcg/                      Dockerfiles and interfaces that run the tools through JCG
  examples/                 the quick-start config
experiments/                the paper's experiments (see experiments/README.md)
docs/                       overview figure and video
```

## License

The code is licensed under the [MIT License](LICENSE). The data (configs, experiment
records, the figure and video, and our results on Zenodo) are licensed under
[CC BY 4.0](LICENSE-DATA). WALA, OPAL and Soot, which CGRizz annotates, keep their own
licenses (EPL-2.0, BSD-2-Clause and LGPL-2.1).
