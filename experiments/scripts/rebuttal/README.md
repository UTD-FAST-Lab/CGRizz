# Rebuttal experiments

Three evaluations added after the first submission. Code, run lists, samples, verdicts,
reviews and write-ups are here, and they are the record of these experiments. The pipeline
outputs of the reruns are not published (about 200 GB, mostly copies of the annotated
tools). A rerun writes them to `$CGRIZZ_RESULTS/rebuttal/<experiment>/` (default
`data/paper_results/rebuttal/`), where the scripts below read them. [paths.py](paths.py)
holds the shared locations. Run lists recorded absolute paths from our machine
(`/20TB/...`), and `paths.remap` points them at `$CGRIZZ_RESULTS`.

Every rerun calls `../CGRizz/pipeline_orchestrator.py`, so it needs the workspace from
`python replicate.py setup` and a Python with `claude-agent-sdk`.

## Grouping evaluation: do grouped boundaries share their representative's root cause?

[grouping_evaluation/](grouping_evaluation/README.md). A stratified sample of 100 grouped
boundaries (WALA 20, OPAL 36, Soot 44) is rerun individually in `single` mode (no grouping),
and each new root cause is judged against the representative's.

| Step | Command (from `grouping_evaluation/`) | Output |
|---|---|---|
| Population | `python population/build_population.py` | `population/groups.json` (1,227 grouped edges) |
| Sample | `python population/make_sample.py` | `<tool>/runs.json`, `<tool>/reserve.json` (seeded) |
| Reruns | `python driver.py opal soot` (or `python run_rebuttal.py --tool wala`) | `$CGRIZZ_RESULTS/rebuttal/grouping_evaluation/<tool>/runs/` |
| Review pages + estimates | `python population/report.py` | `review/<tool>/*.md`, results block in `README.md` |
| Realm-level results | `python population/realm_results.py` | `review/realm_results.md` |

Verdicts are in `<tool>/verdicts.csv`, and the manual review is in `review/<tool>/*.md`.
`report.py` keeps reviewed pages unless given `--force`, which would discard the
reviewers' notes. With the Zenodo results (`replicate.py download --results`),
`build_population.py`, `make_sample.py` and `realm_results.py` regenerate the committed
files byte for byte. `report.py` also needs the rerun outputs.

## Feedback evaluation: are revised reports stable?

[feedback_evaluation/](feedback_evaluation/). The 29 successful boundaries whose report
was revised by the outer loop (oracle, boundary or trace feedback) are rerun individually,
twice (`outer-loop-rerun`, `outer-loop-rerun-v2`), and compared with the original reports
in `report_revision_analysis.md`.

```bash
cd feedback_evaluation/outer-loop-rerun && python run_rebuttal.py --jobs 3
```

## RQ3: warning tool on the hold-out programs

[warning_tool_evaluation/](warning_tool_evaluation/). Do the warnings learned in training
flag the unsoundness of programs CGRizz has never seen?

1. **Training-phase reasoning on the hold-out programs** (ground truth): run CGRizz on
   `configs/paper/pipeline_config_njr_<TOOL>_<ALGO>_8_holdout.json`.
2. **Merged warning tool.** Apply the `[UNSOUNDNESS]` probes of all successful paper-subset
   representatives (WALA 38, OPAL 44, Soot 69) to the pristine tool. For OPAL,
   `OPAL/build_check/extract.py` collects the hunks into `hunks.json`. For OPAL and Soot,
   `build_check/merge.py <out-dir>` (run inside `build_check/`) applies them, minus the
   duplicates listed in the script and in `extra_drops.json`, and writes
   `FULL_WARNING_MANIFEST.json`. WALA was merged the same way, but only its manifest was kept.
   `<TOOL>/full_warning_<tool>_tool/FULL_WARNING_README.md` explains each merge and its
   compile check. The merged tools, with these two files, are in the Zenodo results under
   `tools/{wala,opal,soot}/`.
3. **Run the merged tool** on the 8 programs: `<TOOL>/new_results/full_warning_<tool>/run_full_warning_<tool>.sh`
   (Docker image `jcg_image_annotation`, built by `replicate.py setup --build-images`).
4. **Coverage.** `<TOOL>/new_results/full_warning_coverage.{md,csv}` match each representative
   from step 1 against the warnings from step 3 (site level, mechanism with generic probes,
   mechanism from a specific probe).
