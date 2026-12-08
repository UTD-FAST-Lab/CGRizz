# Full-warning Soot (rebuilt 2026-10-28)

Base: `AgenticCGEval/tools/soot` (pristine Soot @037bb026, the copy the pipeline annotates).
On top of it, the root-cause annotations of all 69 successful Soot representatives
(`results_soot_{cats,njr,xcorpus}`, paper subsets: cats 19, njr 46, xcorpus 4) were applied as
hunks against the base, in original line order (inserts at the same anchor stacked in
representative order; identical text at the same anchor -- imports, flag variables -- applied once).
Only 8 files under `src/main/java/soot/jimple` differ from the base.

Not applied (7 hunks):
- MethodPAG.buildNormal @224: jpush b71 and b138 dropped as duplicates of jpush b115 (all three
  rewrite the same `nodeFactory.handleStmt` line and fire on the same trigger, a
  Class.getDeclaredFields() call); b71's import dropped with it; minidns b498's hunk there only
  renames the loop variable (no probe).
- OnFlyCallGraphBuilder @812: appliedxml b89 (annotation accessor returning String) dropped,
  subsumed by Madz b216 (any annotation-interface accessor) at the same dispatch point.
- Two blank-line deletions (CL4 b88, Unsafe4 b111).

`FULL_WARNING_MANIFEST.json` lists every hunk: representative, file, base line, warning labels,
kept / dropped_reason. Compile-checked in `jcg_image_annotation` (`mvn -o clean compile`,
BUILD SUCCESS); all 53 warning labels present in the bytecode; probes only print (loop control
stays inside the probes' own loops; one added `switch` case has no default to shadow).
66/69 representatives keep a labelled probe (b71, b138, b89 are covered by the kept duplicates).

Replaces the broken merge in `paper_results/tools/soot` (3 compile errors in
OnFlyCallGraphBuilder.java from interleaved hunks), which was left untouched; a copy of it is in
`../paper_merge_broken_copy`. Merge inputs/script: `../build_check/`.
