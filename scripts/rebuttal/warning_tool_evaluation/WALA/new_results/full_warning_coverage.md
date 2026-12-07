# Full-warning WALA coverage of the new hold-out root causes (2026-10-28)

Hold-out workflow (fresh WALA parallel-all over the 8 programs in
scripts/artifact/configs/selected_programs): 43 boundaries -> 9 run, 8 successful representatives
+ 34 grouped, 1 failed (b191).
Full-warning tool: warning_tool_evaluation/WALA/full_warning_wala_tool (38 WALA reps, 2 duplicates
removed), run on the real programs; logs in full_warning_wala/<program>/log.txt
(script: full_warning_wala/run_full_warning_wala.sh, same setup as the old hold-out).

| Level | Covered |
|---|---|
| Warning at the missed-edge call site | 8/8 |
| Same mechanism incl. generic empty-receiver probes | 5/8 (b256, b244, b18, b33, b8) |
| Same mechanism from a specific probe | 2/8 (b33, b8); 3/8 counting b244 by label (dynamic_proxy) |

Grouped boundaries follow their representatives: the 5 covered root causes account for 36/43
boundaries (b256 17, b18 15, b33 2, b244 1, b8 1); the 3 racko_ai representatives (Arrays.copyOf /
Array.newInstance) account for 6; the failed b191 for 1.
Not covered: b120, b137, b182 -- one new mechanism (array contents lost through the unmodeled
Array.newInstance in Arrays.copyOf); no probe targets it.

Caveats:
- Site-level coverage is trivially 8/8: native_call_missing_model fires on every non-static
  dispatch site (38k times in racko_ai alone) and implicit_jvm_exception_constructor_not_modeled
  on every NPE-capable PEI. Do not report it as evidence.
- dynamic_proxy, missing_model and virtual_dispatch_empty_points_to_via_unmodeled_native fire on
  every dispatch with an empty receiver, so b256 / b18 (and b244's trigger) are generic matches.
- The b256 (16) and b18 (14) groups are over-broad (e.g. String.equals, FastMutableIssue getters,
  $Proxy0.method1 grouped under the NetworkInterface native case), so the 36/43 figure is inflated.
- b191 failed in the pipeline; a specific probe (risiko b354, invokestatic -> Throwable.initCause)
  fires at its site, but it has no validated root cause and is excluded from the counts.

Per-root-cause details: full_warning_coverage.csv



unique root causes coverage: 5/6 = 83%
