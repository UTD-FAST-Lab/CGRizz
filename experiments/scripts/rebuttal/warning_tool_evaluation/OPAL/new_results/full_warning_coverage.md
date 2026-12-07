# Full-warning OPAL coverage of the new hold-out root causes (2026-10-28)

Hold-out workflow (fresh OPAL/0-CFA parallel-all over the 8 programs in
scripts/artifact/configs/selected_programs): 200 boundaries -> 16 run, 11 successful
representatives + 184 grouped, 5 failed (RegionViewer b8, b91, b120, b261 [JSON-parser bug];
mongodb b91).
Full-warning tool: warning_tool_evaluation/OPAL/full_warning_opal_tool (rebuilt from the 44
successful paper-subset OPAL reps: 101/104 hunks kept, nekohtml b340 dropped as subsumed by
Unsafe4 b84; see FULL_WARNING_README.md / FULL_WARNING_MANIFEST.json). The paper merge
(paper_results/tools/opal) does not compile (repeated `typeIterator.foreachType {` headers in
CallGraphAnalysis); copy in OPAL/paper_merge_broken_copy. Run on the real programs
(script: full_warning_opal/run_full_warning_opal.sh): all 8 programs built the tool in the
container (sbt publishLocal, no errors), finished with [success] and wrote cg.json;
logs in full_warning_opal/<program>/log.txt.

| Level | Covered |
|---|---|
| Warning at the missed-edge call site | 11/11 |
| Same mechanism incl. generic probes | 8/11 (b187, b136, b174, b64, b77, b45, b603, b28) |
| Same mechanism from a specific probe | 6/11 (b187, b136, b174, b64, b77, b45) |

Grouped boundaries follow their representatives: the 6 specific root causes account for 181/200
boundaries (b136 171, b77 5, b187 2, b174 1, b64 1, b45 1); generic-only b603 (4) and b28 (4)
for 8; not covered 6 (b55 3, b201 2, b22 1); failed 5.
Not covered: b22 (object flow through Method.invoke), b55 (Arrays.copyOf / Array.newInstance --
the same new mechanism as WALA racko_ai and Soot b35), b201 (TAC abstract interpretation drops
PCs it considers dead; no probe concerns TAC construction).

Caveats:
- Site-level coverage is trivially 11/11: jvm_linking_error_implicit_allocation fires on every
  resolved call target (947k lines over the 8 programs) and ~15 empty-receiver probes
  (virtual_dispatch_empty_points_to, reflection_indirect_instantiation, ..._via_unsafe_array,
  ..._via_jdk_collection, etc.) fire together on every empty-receiver call (~120k lines each).
  Do not report it as evidence.
- b603 and b28 match only through those generic probes (b28 by label via dynamic_proxy, which
  fires on any imprecise interface call). b45's label-matching probe (b504) is generic too; it is
  counted specific because of the narrower b271 probe (empty receiver defined directly by a JDK
  call), which also covers b77.
- "Specific" probes are realm-level: b187's fires on every Checkcast, b136's on every
  empty-receiver PrintStream.println, b77/b45's on every empty receiver returned by a JDK call.
  The narrowest are the two risiko probes covering b174/b64 (static call to a class missing from
  the project; 3 lines). For b174 the warning is at the getSingleton() call (pc 8), the missed
  NoClassDefFoundError.<init> edge is recorded at pc 10.
- The b136 group (170 boundaries, mostly unrelated println/String sites) is over-broad, so the
  181/200 boundary figure is heavily inflated; prefer the per-representative counts.

Per-root-cause details: full_warning_coverage.csv


9/11: 81%