# Outer-loop rerun v2: report revision analysis

This is a second, independent repeat of `../outer-loop-rerun` (v1). It uses the same 29 originally outer-loop-revised cases, the same runner (`run_rebuttal.py`, `single` mode, `--jobs 3`), the same run list (`runs_outer_loop.json`) and the same pipeline code. Outcomes are in `manifest_outer_loop.csv`.

## Rerun outcome

| Tool | Reruns | v1 succeeded | v2 succeeded | v2 failed |
|---|---:|---:|---:|---:|
| WALA | 6 | 4 | 5 | 1 |
| OPAL | 8 | 4 | 4 | 4 |
| Soot | 15 | 10 | 13 | 2 |
| **Total** | **29** | **18** | **22** | **7** |

v1 vs v2, case by case:

| v1 | v2 | Cases | Count |
|---|---|---|---:|
| succeeded | succeeded | WALA b2, b133 (core9), b317, b489 · OPAL b10, b71, b504 · Soot b88, b34, b3, b137, b29, b187 (MiniDns), b33, b216, b187 (nekohtml) | 16 |
| failed | succeeded | WALA b133 (`Conn.open`) · OPAL b25 · Soot b247, b498, b424, b305 | 6 |
| succeeded | failed | OPAL b366 · Soot b7 | 2 |
| failed | failed | WALA b56 · OPAL b125, b2072, b169 · Soot b324 | 5 |

- 21/29 cases had the same outcome in both runs.
- 24/29 edges succeeded in at least one of the two reruns.

## Report revisions in v2: `loop0` report vs. final report, by the check that triggered the revision

11 of the 29 v2 runs regenerated their report once: 5 of the 22 successes and 6 of the 7 failures. Soot b7 stopped before any check, so it has no revision. The regenerated report is saved as `unsoundness_report.loop0.<failed_check>.json`. Below it is compared with the final `unsoundness_report.json`.

- In all 11 cases the `edgeId`, `caller`, `callerLine` and `target` fields are the same in both reports.
- "Checked edge" is the edge the reproduction check looked for in the test case's `boundaries.json`.

### Overview

| Trigger (loop-0 failure) | Case | What changed in the report | Final outcome |
|---|---|---|---|
| Oracle (refinement exhausted) | WALA b317 | Root cause **replaced** | succeeded |
| Oracle (refinement exhausted) | Soot b3 | Root cause **extended** (a new lead factor) | succeeded |
| Not reproduced | OPAL b25 | Root cause unchanged; test made to execute the call | succeeded |
| Not reproduced | Soot b34 | Root cause unchanged; expected edge fixed | succeeded |
| Not reproduced | OPAL b125 | Root cause unchanged; test adjusted | failed (reproduction) |
| Not reproduced | WALA b56 | Root cause **refined** (same category, different mechanism) | failed (reproduction) |
| Not reproduced | OPAL b366 | Root cause **refined** | failed (reproduction) |
| Not reproduced | Soot b324 | Root cause **refined** | failed (oracle) |
| Not reproduced | Soot b29 | Root cause **replaced** | succeeded |
| Not reproduced | OPAL b2072 | Root cause **replaced** | failed (trace) |
| Not reproduced | OPAL b169 | Root cause **replaced** | failed (oracle) |

| Trigger | Revisions | Root cause unchanged | Refined | Extended / replaced | Succeeded after revision |
|---|---:|---:|---:|---:|---:|
| Oracle failure | 2 | 0 | 0 | 2 | 2 |
| Not reproduced | 9 | 3 | 3 | 3 | 3 |
| Trace | 0 | — | — | — | — |
| **Total** | **11** | **3** | **3** | **5** | **5** |

Notes:
- **The test case was rewritten in all 11 revisions.**
- **An oracle failure always led to a new explanation.** This fits the feedback the agent gets: "The root cause pattern does not correctly capture the actual unsoundness", or no symptoms at all.
- **After a reproduction failure, the agent also usually changed the explanation (6 of 9),** although that check only says the test case didn't show the miss.
  - Of the 3 revisions that kept the root cause and fixed only the test, 2 succeeded.
  - Of the 6 that changed the root cause, 1 succeeded (Soot b29).
- **In 3 of the 9 reproduction failures, the checked edge is not the report's `TestCaseMissingEdge`.** These are b29 (`hasNext` instead of `next`), b56 (`Holder.get` instead of `A.w`) and b125 (`Worker.run` instead of `Thread.start`). In b34 the checked edge matched the report, but the report's edge (`Widget.<init>`) was wrong.

### Trigger: oracle failure (loop 0 used both oracle refinements)

#### WALA b317, `Spawner.processOtherPluginLoadedAnnotation` → `ArrayList.iterator` — succeeded
- **Failed check:** in all 3 oracle runs, the edge "did not appear in the oracle symptoms".
- **Root cause:** replaced; `rootCause` stays `missing_model`.
  - Loop0 blamed reflection: the plugin object is created by `c.newInstance()` on a non-constant `Class`. `ClassNewInstanceContextSelector` models only constant `Class` receivers, so the plugin, its `SpawnResult` and its `PluginMetaInformation` are never allocated.
  - The final report blames the map: WALA's 0-CFA builder (`ZeroXInstanceKeys.NONE`) installs no container model for `Map`/`ConcurrentHashMap`, so the value stored with `put` never reaches `get`. It is confirmed at `SSAPropagationCallGraphBuilder.java:1170`.
- **Test case:** rewritten, from `Factory.spawn(Class c)` with `c.newInstance()` to a plain `map.put` in `store()` and `map.get` in `process()`.
- `pattern_class`: `reflection_unreachable_receiver_empty_points_to` → `container_value_flow_empty_points_to`.

#### Soot b3 (cats Unsafe1), `Demo.main` → `Unsafe.compareAndSwapObject` — succeeded
- **Failed check:** in all 3 oracle runs, the oracle "produced no symptoms" on the real program.
- **Root cause:** extended; `rootCause` stays `missing_model`.
  - Loop0: `Constructor.newInstance` (`DefaultReflectionModel.contructorNewInstance`) adds no allocation, so the `unsafe` receiver's points-to set is empty.
  - The final report leads with a different factor: Soot's default excluded packages (`sun.*`) make `sun.misc.Unsafe` a library class. It keeps the reflective constructor and the unmodeled native intrinsic as additional factors, and it is confirmed at `OnFlyCallGraphBuilder.java:812`/`847`.
- **Test case:** rewritten, from a generic `Service.doWork()` obtained through `Constructor.newInstance` to a native method on an excluded `sun.*` type.
  - The final expected edge is `main → Unsafe.getUnsafe()`, which is not the boundary's callee (`compareAndSwapObject`).
- `pattern_class`: `reflection_acquired_receiver_native_intrinsic` → `native_intrinsic_on_excluded_jdk_internal_receiver`.

### Trigger: not reproduced — root cause unchanged

#### OPAL b25, `JARClasspathLocation.listToplevelClassNamesForURI` → `JarFile.entries` — succeeded
- **Failed check:** "Oracle does not contain any root causes" (logged as not reproduced). The test case never produced a symptom.
- **Root cause:** unchanged. No model exists for the `URL.openConnection` → abstract `JarURLConnection.getJarFile` SPI chain, so the receiver is empty. `pattern_class` and `rootCause` are also unchanged.
- **What changed:** the test case. It now builds a real `.jar` on disk and opens it through `jar:file:` so that `entries()` actually executes at runtime. The final report adds the confirmed probe (`CallGraphAnalysis.scala:190`).

#### Soot b34 (cats CFNE1), `Demo.main` → `Class.newInstance` — succeeded
- **Failed check:** after one oracle refinement, the checked edge `App.main → Widget.<init>()` was not found.
- **Root cause:** unchanged (`DefaultReflectionModel.classNewInstance` iterates only the empty `Scene.dynamicClasses()`).
- **What changed:** the expected edge, from `main → Widget.<init>` to `main → Class.newInstance`. The report now says explicitly that no edge at all is created at the site. It also adds the confirmed probe (`OnFlyCallGraphBuilder.java:1091`).

#### OPAL b125, `Building.startElevator` → `Thread.start` — failed (reproduction)
- **Failed check:** after one oracle refinement (edge not in the symptoms), the checked edge `App.run → App$Worker.run` was not found. That is the start→run edge OPAL does model, not the missing `Thread.start` edge.
- **Root cause:** unchanged. `ThreadStartAnalysis` models only what `start()` triggers (`run`/`exit`/`uncaughtException`) as indirect edges, and never adds the direct `Thread.start()` edge. `pattern_class` and `rootCause` are also unchanged.
- **What changed:** only small additions. The test now passes the current `ThreadGroup` into `new Thread(group, …)` as the program does, and the report cites more `ThreadRelatedCallsAnalysis.scala` lines.
- **Loop 1:** the checked edge `App.run → Thread.start()V` was not found, so the test still didn't show the miss.

### Trigger: not reproduced — root cause refined (same category, different mechanism)

#### WALA b56, `LocalCache$Segment.enqueueNotification` → `StrongValueReference.getWeight` — failed (reproduction)
- **Failed check:** the checked edge `App$Holder.dispatch → App$Holder.get` was not found.
- **Root cause:** refined; `rootCause` stays `precision_tradeoff`.
  - Loop0: 0-CFA's field model loses the `StrongValueReference` key in the round trip through the interface-typed `valueReference` field.
  - The final report: the only allocation of `StrongValueReference` is inside the abstract override `Strength$1.referenceValue`. That override is reached only if the `STRONG` enum constant, routed through `<clinit>`, `CacheBuilder.getValueStrength` and `Objects.firstNonNull`, reaches the `valueStrength` receiver, and under 0-CFA it doesn't.
- **Test case:** rewritten. The setter/getter holder becomes an abstract `Maker` with `StrongMaker.make()` as the only allocator. The report says explicitly that a plain static factory would not reproduce the miss.
- **Loop 1:** the checked edge `Store.setStrong → StrongMaker.make` was not found.
- `pattern_class`: `virtual_dispatch_interface_call_missing_receiver_points_to` → `virtual_dispatch_unresolved_sole_allocator_behind_abstract_override`.

#### OPAL b366, `LocalCache$Segment.copyEntry` → `StrongValueReference.copyFor` — failed (reproduction)
- **Failed check:** the checked edge `Caller.run → StrongValueReference.copyFor` was not found.
- **Root cause:** refined; `rootCause` stays `design_decision` (OPAL's points-to call graph never falls back to CHA).
  - Loop0: the allocation doesn't propagate through Guava's generic field and getter.
  - The final report: the concrete value references are produced only deep inside Guava, by the abstract `Strength.referenceValue` and by `EntryFactory.newEntry` on a factory loaded from a static array. That allocation is never reached, so nothing typed reaches the segment table.
- **Test case:** rewritten, from a generic container getter to a static factory array plus an `AtomicReferenceArray` round trip.
- **Loop 1:** the oracle crashed once and was refined, then the checked edge `App.main → StrongValueReference.get` was not found.
- `pattern_class` is unchanged (`virtual_dispatch_empty_points_to_set`).

#### Soot b324, `BddCacheHavannah$1.onRemoval` → `RemovalNotification.getValue` — failed (oracle)
- **Failed check:** the checked edge `App$ConcreteListener.onEvent → App$Event.getPayload` was not found.
- **Root cause:** refined; `rootCause` stays `precision_tradeoff`.
  - Both reports: `onRemoval` is unreachable because the listener's flow through Guava's builder (`CacheBuilder` → `checkNotNull` → `firstNonNull` → `LocalCache.removalListener`) isn't propagated.
  - The final report adds two points. First, the same chain in plain application code resolves fine, so the miss needs the chain to be in library code (this is why the loop-0 test didn't reproduce). Second, the `RemovalNotification` parameter is allocated on Guava's eviction path, which is not linked either.
- **Test case:** rewritten, from an all-application builder to a small precompiled library jar holding the container and the callback.
- **Loop 1:** the oracle crashed on the real program in all 3 runs, so refinement was used up.
- `pattern_class`: `virtual_dispatch_unreachable_caller_via_library_callback` → `virtual_dispatch_empty_receiver_pts_library_invoked_callback`.

### Trigger: not reproduced — root cause replaced

#### Soot b29, `HttpPostClient.mapWithParms` → `HashMap$EntryIterator.next` — succeeded
- **Failed check:** the checked edge `App.iterate → HashMap$HashIterator.hasNext()` was not found. It is not the boundary's callee.
- **Root cause:** replaced.
  - Loop0: the iterator allocated inside the JDK's `entrySet().iterator()` chain is lost by context-insensitive merging (`precision_tradeoff`).
  - The final report: the receiver type is known. `FastHierarchy.getSignaturePolymorphicMethod` keeps only the covariant `next():Map$Entry` and drops the bridge `next():Object` that the JVM calls (`unsound_approximation`). It is confirmed at `VirtualCalls.java:164`.
- **Test case:** kept the `iterate(Map)` structure and changed the expected callee to the bridge signature `next()Ljava/lang/Object;`.
- `pattern_class`: `virtual_dispatch_library_iterator_chain` → `bridge_method_covariant_return_dispatch`.

#### OPAL b2072, `GanttChart.fireTimeUnitChange` → `BaseUI$1.timeUnitChanged` — failed (trace)
- **Failed check:** the checked edge `Source.fire → App$1.onEvent` was not found.
- **Root cause:** replaced.
  - Loop0 blamed the `Object[]` container abstraction (`precision_tradeoff`): the listener goes through `EventListenerList`'s type-based `Object[]`, and the `BaseUI$1` type is lost there.
  - The final report says it is not a container problem (`missing_model`). OPAL resolves `Class.forName` only for constant names, and Swing's `UIManager.getUI` → `SwingUtilities.loadSystemClass` → `Class.forName` uses a name from `UIDefaults`. So `TimeScaleUI`/`BaseUI` is never instantiated, `installUI` never runs, and `BaseUI$1` is never allocated.
- **Test case:** rewritten, from an `EventListenerList` round trip to a listener registered only inside a delegate created by a reflective `forName`+`newInstance` with a non-constant name.
- **Loop 1:** reproduction and the oracle passed. All 4 annotation attempts then failed the trace check: twice "expected root cause method `App.main` not found in execution trace", twice "no [UNSOUNDNESS] lines".
- `pattern_class`: `container_abstraction_loses_concrete_type` → `reflective_ui_delegate_instantiation_unreachable_listener_allocation`.

#### OPAL b169 (nekohtml), `AbstractSAXParser.endNamespaceMapping` → `NamespaceBinder$NamespaceSupport.getDeclaredPrefixCount` — failed (oracle)
- **Failed check:** the checked edge `L.use → C.m` was not found.
- **Root cause:** replaced.
  - Loop0 (`precision_tradeoff`): some hop of the long chain of XNI handler calls that writes `fNamespaceContext` has an empty receiver, so the field never gets the type.
  - The final report pins down the hop (`missing_model`). The chain goes through the `XercesBridge` singleton, which is created by `Class.forName(className).newInstance()` with `className` a method parameter. OPAL resolves only string constants (`StringUtil.getString`), so no bridge is instantiated, `XMLDocumentHandler_startDocument` is never resolved, and the field stays empty.
- **Test case:** rewritten, from a generic deep handler chain to a `Bridge.make(String name)` that calls `Class.forName(name).newInstance()`, with the literal one call frame away.
- **Loop 1:** in all 3 oracle runs, the oracle "produced no symptoms" on the real program, so refinement was used up.
- `pattern_class`: `virtual_dispatch_field_backed_interface_call_empty_pointsto` → `reflection_classforname_nonconstant_string_breaks_receiver_pointsto`.

## Rerun vs. original June run: same root cause?

Each of the 22 successful v2 reruns' final `unsoundness_report.json` was compared with the original report in `results_<tool>_<bench>`, by the mechanism described in `toolLimitation.reason` and the tool-code evidence. Same-realm cases count as the same root cause.

| Verdict | Count | Cases |
|---|---:|---|
| Same root cause | 18 | WALA: b2, b133 (core9), b489, b133 (`Conn.open`) · OPAL: b25, b71, b504 · Soot: b88, b34, b3, b137, b29, b247, b187 (MiniDns), b498, b424, b216, b187 (nekohtml) |
| Same gap, explained differently | 2 | WALA b317, Soot b305 |
| Different root cause | 2 | OPAL b10, Soot b33 |

Agreement: 20/22 (91%) counting same-gap as same; 18/22 (82%) strict.

Notes on some of the "same" cases:
- **WALA b133 (core9):** v2 gives the same cause as June (the 4-arg `forName0` native isn't modeled) and adds a second one: the class name is not a constant.
- **OPAL b25:** both say that `URL.openConnection`'s return gets no type. June is more specific: the empty-body fallback exists but rejects the abstract `URLConnection`.
- **OPAL b504:** v2 says `Method.getName()` is native and unmodeled, as June did. v1 had corrected this: `getName()` is not native, it returns the unpopulated `Method.name` field.
- **Soot b3:** v2 adds the `sun.*` exclusion as the lead factor but keeps June's mechanism (the reflective constructor gives no allocation).
- **Soot b187 (MiniDns):** v2 names the right area (the `doPrivileged`/`PrivilegedAction.run()` flow isn't propagated) but not the specific `GENERIC_FAKE` kind that June and v1 identified.

### Same gap, explained differently
- **WALA b317, `Spawner.processOtherPluginLoadedAnnotation` → `ArrayList.iterator`.**
  - All three reports agree that the value stored with `ConcurrentHashMap.put` never reaches `get`, so the receiver is empty.
  - June and v1: WALA analyzes the real `ConcurrentHashMap` code, but the native `Unsafe` reference accessors it uses (`getObjectVolatile` etc.) have no model. v1 confirmed this with an experiment: `HashMap` keeps the edge, `ConcurrentHashMap` loses it.
  - v2: 0-CFA installs no container model for `Map`/`ConcurrentHashMap` at all. That would also predict the miss for `HashMap`, which contradicts v1's experiment, so v2's account is the weaker one.
- **Soot b305, `Spawner.processOtherPluginLoadedAnnotation` → `ArrayList.iterator`.**
  - June named two breaks:
    1. `Class.newInstance` (the one it confirmed with annotation);
    2. `ConcurrentHashMap` values moved through unmodeled `Unsafe` intrinsics.
  - v2 blames only the second (`SunMiscUnsafeNative` models only `allocateInstance`), which is June's secondary factor.

### Different root cause
- **OPAL b10, `LocalCache$Segment.copyEntry` → `StrongEntry.getKey`.**
  - June: `AtomicReferenceArray.get` returns a synthetic `Object`, which the following `checkcast` filters out.
  - v2: OPAL has no model for `AtomicReferenceArray`, and its array handling fires only on real bytecode arrays, so the entries never come back out.
  - v2 is in the same realm as v1 (container flow through `AtomicReferenceArray` is lost) but less specific: v1 named the `Unsafe` array-base `isObjectType` guard.
  - This case differs from June in both reruns.
- **Soot b33, `ClassPathManager$1.run` → `ClassWorld.newRealm`.**
  - June: the `doPrivileged` modeling works; the receiver is lost in the round trip through javac's synthetic accessor methods and the enclosing instance's field (`precision_tradeoff`).
  - v2: the `doPrivileged` edge modeling under-populates `run()`'s `this` (`PAG.addCallTarget`'s `PRIVILEGED` branch adds only `arg0 → this`), so `this$0.classWorld` is empty (`missing_model`).
  - v1 also blamed the `doPrivileged` wiring, but said the edge is registered as `GENERIC_FAKE`, not `PRIVILEGED`. So v1 and v2 agree on the area and disagree on the detail.
  - This case also differs from June in both reruns.

### v2 vs. v1 (the 16 cases that succeeded in both)

| Verdict | Count | Cases |
|---|---:|---|
| Same root cause | 11 | WALA b2, b133 (core9), b489 · OPAL b71 · Soot b88, b34, b3, b137, b29, b216, b187 (nekohtml) |
| Same realm, v2 less specific or different detail | 3 | OPAL b10, Soot b187 (MiniDns), Soot b33 |
| Same gap, explained differently | 2 | WALA b317 (`Unsafe` accessors vs. no container model), OPAL b504 (unpopulated `Method.name` field vs. native `getName`) |

Agreement: 14/16 (88%) counting same-realm; 11/16 (69%) strict.

### Labels vs. substance
Changes of the `rootCause` category between June and v2 where the mechanism is the same:

| Case | June | v2 |
|---|---|---|
| WALA b489 | `missing_model` | `design_decision` (same as v1) |

The other change is Soot b33, `precision_tradeoff` → `missing_model`, where the mechanism is also different. As in v1, `pattern_class` is free text and matches exactly in none of the pairs.

## The 7 failures: what check failed last

Every failure except Soot b7 used up the outer-loop budget: one report revision, so two attempts.

| Case | Loop 0 | Loop 1 | Last failed check | v1 last failed check |
|---|---|---|---|---|
| WALA b56 | not reproduced | not reproduced | **reproduction** | reproduction |
| OPAL b366 | not reproduced | oracle crashed once → refined → not reproduced | **reproduction** | (succeeded) |
| OPAL b125 | oracle: edge not in symptoms → refined → not reproduced | not reproduced | **reproduction** | reproduction |
| OPAL b2072 | not reproduced | reproduced, oracle passed, 4 annotation attempts all failed the trace check | **trace** | reproduction |
| OPAL b169 | not reproduced | oracle produced no symptoms, 3 times → exhausted | **oracle** | reproduction |
| Soot b324 | not reproduced | oracle crashed on the real program, 3 times → exhausted | **oracle** | reproduction |
| Soot b7 | test-case generation "failed" | — | **test-case generation (parser bug)** | (succeeded) |

| Last failed check | Count |
|---|---:|
| Reproduction | 3 |
| Oracle | 2 |
| Trace | 1 |
| Test-case generation (parser bug) | 1 |

- **OPAL b2072** is the only failure in either rerun that reached root-cause annotation.
  - Trace attempts 1–2: "expected root cause method `com.example.App.main(java.lang.String[])` not found in execution trace".
  - Trace attempts 3–4: "no lines with pattern [UNSOUNDNESS] found".
  - `pipeline_result.json` reports "annotation attempts: 3", while the log shows attempts 1/4 to 4/4.
- **Soot b7** is not a pipeline-check failure.
  - The test-case agent wrote both test projects and replied with valid JSON (`{"reproducing": "true", "non_reproducing": "true"}`) in a fenced block (SDK transcript `~/.claude/projects/-home-mohammad-projects-AgenticCGEval-agentic-workflow/af10d810-a100-4ac2-8c5a-36bca2d33284.jsonl`).
  - The reply's prose after the JSON contained `{App.java, Absent.java}`. `parse_json_from_response` (`agentic_workflow/pipeline/utils.py:139-145`) parses from the first `{` to the last `}`, so it failed and returned `None`, and the stage logged "Test case generation failed".
  - This is a harness bug, not a CGRizz check failure.
- **Same cases as in v1:** 5 cases failed in both reruns (WALA b56, OPAL b125, b2072, b169, Soot b324). In v1 all 5 failed last at reproduction. In v2 two of them got past reproduction and failed at the oracle (b169, b324), and one got as far as the trace check (b2072).
