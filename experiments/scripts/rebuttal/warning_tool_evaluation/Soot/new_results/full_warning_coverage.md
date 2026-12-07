# Full-warning Soot coverage of the new hold-out root causes (2026-10-28)

Hold-out workflow (fresh Soot/SPARK parallel-all over the 8 programs in
scripts/artifact/configs/selected_programs): 99 boundaries -> 16 run, 12 successful
representatives + 83 grouped, 4 failed (mongodb b0, health b33, amon b79, jbox2dtest b74).

Full-warning tool: warning_tool_evaluation/Soot/full_warning_soot_tool.
- The paper merge (paper_results/tools/soot) does not compile: interleaved hunks in
  OnFlyCallGraphBuilder.java. A copy is kept as Soot/paper_merge_broken_copy.
- The tool was rebuilt from the 69 successful paper Soot representatives: 107 hunks, 100 kept,
  7 dropped as duplicate, subsumed or whitespace-only. See FULL_WARNING_MANIFEST.json.
- It compiles (mvn -o clean compile in jcg_image_annotation).

The tool was run on the real programs. Logs are in full_warning_soot/<program>/log.txt and the
script is full_warning_soot/run_full_warning_soot.sh, with the same setup as the WALA run.
All 8 runs finished with exit 0: Soot BUILD SUCCESS, a cg.json was produced, and each took
about 4-5 min.

| Level | Covered |
|---|---|
| Warning at the missed-edge call site | 12/12 (trivial, see caveats) |
| Same mechanism, any probe | 7/12 (b138, b362, b660, b192, b113, b221, b43) |
| Same mechanism from a specific probe | 5/12 (b362, b192, b113, b221, b43); 3/12 strictly (b362, b221, b192) |

Strict count: excludes probes that fire at every cast (b113) or at every java.lang.reflect.*
receiver (b43).

Grouped boundaries follow their representatives.
- The 7 covered root causes account for 73/99 boundaries: b660 33, b138 21, b43 7, b362 6, b192 3,
  b113 2, b221 1.
- Not covered: b401 (16), b35 (3), b121, b154 and b211 (1 each). Failed: 4.

Not covered:
- b401: Unsafe accessors on ConcurrentHashMap. Only the bridge probes fire at its site. On the
  full program SPARK resolves DB.doGetCollection to the covariant DBApiLayer override, so the
  missed edge may in fact be the skipped bridge, which is b362's mechanism. That would make b401
  a possible misdiagnosis for the full program, not a gap in the tool.
- b35: reflective array creation through Arrays.copyOf / Array.newInstance. This is the same gap
  as WALA racko_ai b120/b137/b182.
- b154 and b211: the JVM-provided ClassLoader and the AnySubType(ClassLoader) native object.
  virtual_dispatch_on_jdk_factory_return explicitly skips org.slf4j callers.
- b121: a source-line attribution artifact, not a call-graph unsoundness.

Caveats:
- Site-level coverage is trivially 12/12, so do not report it as evidence:
  - implicit_jvm_exception_instantiation fires on every instance invoke (56k-ish per program).
  - virtual_dispatch_bridge_method_skipped fires on almost every resolved virtual site
    (245k-745k lines per program), because its condition is met even when
    resolved == requested.
- virtual_dispatch_on_jdk_factory_return (b138) fires on any JDK-typed receiver in an app caller.
  It has no factory or points-to check, so it is a label match only.
- missing_model_library_collection_iterator (b660) catches the proximate cause (the receiver
  comes from Enumeration/Iterator), not the unmodelled native NetworkInterface.getAll.
- The large groups are over-broad, so the 73/99 figure is inflated:
  - b660's 32 members include Field.getName, Field.getType, String.equals and Class.getMethods sites across 4
    programs.
  - b138's 20 members include $Proxy0 and Unsafe cases.

Per-root-cause details: full_warning_coverage.csv


9/12: 75%