# Full-warning WALA (rebuilt 2026-09-25)

Base: `AgenticCGEval/tools/wala` (the pristine WALA the pipeline copies for every annotation).
On top of it, the root-cause annotations of all 38 successful WALA representatives
(`results_wala_{cats,njr,xcorpus}`, paper subsets) were applied as hunks against the base,
in original line order. Only 7 files under `com.ibm.wala.core/src/main/java` differ from the base.

Duplicates removed (same insertion point, equivalent trigger, same root-cause family):
- SSAPropagationCallGraphBuilder @406: Telsis b179 (NPE at invoke PEI) dropped; prototype3 b489
  (any implicit NPE, a superset) kept.
- SSAPropagationCallGraphBuilder @1854: core9 b317 dropped; Unsafe4 b12 kept (identical
  `else if (rhsIndex == 0 && isDispatch)` branch -- the second copy would be unreachable).

`FULL_WARNING_MANIFEST.json` lists every hunk: representative, file, base line, warning labels,
kept / duplicate_of. Compile-checked in `jcg_image_annotation` (`:com.ibm.wala.core:compileJava`,
0 errors); all warning labels present in the bytecode.

Replaces the broken merge in `paper_results/tools/wala` (31 compile errors), which was left untouched.
