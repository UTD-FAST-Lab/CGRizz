# Outer-loop rerun: report revision analysis

The 29 originally outer-loop-revised cases (from `scripts/paper/RQ1_feedback_report_loops.json`) were rerun individually in `single` mode (`run_rebuttal.py`, `runs_outer_loop.json`, `manifest_outer_loop.csv`).

## Rerun outcome

| Tool | Reruns | Succeeded | Failed |
|---|---:|---:|---:|
| WALA | 6 | 4 | 2 |
| OPAL | 8 | 4 | 4 |
| Soot | 15 | 10 | 5 |
| **Total** | **29** | **18** | **11** |

## Report revisions among the 18 successful reruns

When the outer loop revises a report, the revised version is saved as `unsoundness_report.loop0.<failed_check>.json`, next to the final `unsoundness_report.json`.

| Revision in the rerun | Cases |
|---|---:|
| None (first report succeeded) | 13 |
| `loop0.not_reproduced` | 4 (OPAL b366, OPAL b504, Soot b34, Soot b29) |
| `loop0.oracle_failure` | 1 (WALA b317) |
| trace | 0 |

The failed check doesn't always match the original run. b366, b34 and b29 were revised after an oracle failure originally, but after a reproduction failure in this rerun.

## `loop0` report vs. final report

In all 5 cases the `edgeId`, `caller`, `callerLine` and `target` fields are the same in both reports.

### 1. WALA b317, `Spawner.processOtherPluginLoadedAnnotation` → `ArrayList.iterator` (oracle failure)
- **Root cause:** unchanged. `natives.xml` has no model for the `Unsafe` reference accessors (`getObjectVolatile`/`putObjectVolatile`/`compareAndSwapObject`) that `ConcurrentHashMap` uses, so the value stored with `put` never reaches `get` and the receiver's points-to set is empty. `rootCause` stays `missing_model`.
- **Test case:** rewritten. In loop0, `put` and `get` were both in `main`. The final version puts the store and the read in separate helper methods, as in the real program. The expected edge moves from `main → ArrayList.iterator` to `process → ArrayList.iterator`.
- **Evidence:** the final report adds an experiment showing `ConcurrentHashMap` loses the edge while `HashMap` keeps it, plus the confirmed probe location (`SSAPropagationCallGraphBuilder.java:1756`).
- `pattern_class`: `virtual_dispatch_empty_receiver_via_unmodeled_concurrenthashmap` → `virtual_dispatch_empty_receiver_value_severed_by_unmodeled_concurrenthashmap_unsafe_accessors`.

### 2. OPAL b366, `LocalCache$Segment.copyEntry` → `StrongValueReference.copyFor` (not reproduced)
- **Root cause:** replaced.
  - Loop0 blamed a long, imprecise propagation chain (`Strength.referenceValue` → interface-typed field store/load → virtual return), with `rootCause` = `precision_tradeoff`.
  - The final report blames OPAL's `Unsafe` model (`UnsafePointsToAnalysis` / `handleGetField`/`handlePutField`), which skips array bases because of the `tpe.isObjectType` guard. `AtomicReferenceArray` stores its entries in an `Object[]`, so they are never propagated. `rootCause` = `missing_model`.
- **Evidence:** the final report traces the entry back through `Segment.expand` → `AtomicReferenceArray.get` → `Unsafe.getObjectVolatile`.
- **Test case:** rewritten, from an interface-field chain to a container read and written through `Unsafe` on an `Object[]`.
- `pattern_class`: `virtual_dispatch_interface_points_to_underapproximation` → `unsafe_array_element_heap_flow_not_modeled`.

### 3. OPAL b504, `FrameworkMethod.isShadowedBy` → `String.equals` (not reproduced)
- **Root cause:** a factual error was corrected; `rootCause` stays `missing_model`.
  - Loop0 claimed `Method.getName()` is a native method with no model.
  - The final report says it isn't native: it returns the field `Method.name`, and OPAL's synthesized reflective `Method` object (from `getDeclaredMethods`/`getMethod`) never gets that field filled in.
- **Test case:** loop0 took the string from "some native method" with no reflection, which didn't reproduce the miss. The final version gets the `Method` by reflection, then calls `getName()` and then `equals`.
- `pattern_class`: `virtual_dispatch_empty_receiver_pointsto_from_native_return` → `virtual_dispatch_empty_receiver_from_unmodeled_reflective_field`.

### 4. Soot b34 (cats CFNE1), `Demo.main` → `Class.newInstance` (not reproduced)
- **Root cause:** unchanged. `DefaultReflectionModel.classNewInstance` only iterates the empty `Scene.dynamicClasses()` set. `pattern_class` and `rootCause` are also unchanged.
- **What was wrong:** loop0's test case asserted the edge `main → Target.<init>`, but the dynamic call graph attributes that call to `NativeConstructorAccessorImpl.newInstance0`, not to `main`. The final version asserts `main → Class.newInstance` and says explicitly why.
- **Evidence:** the final report adds the confirmed probe location (`OnFlyCallGraphBuilder.java:1094`).

### 5. Soot b29, `HttpPostClient.mapWithParms` → `HashMap$EntryIterator.next` (not reproduced)
- **Root cause:** replaced.
  - Loop0 blamed context-insensitive points-to imprecision (`precision_tradeoff`).
  - The final report blames `FastHierarchy.getSignaturePolymorphicMethod`, which returns only one method per signature. It keeps the covariant `next():Map$Entry` and drops the synthetic bridge `next():Object` that the JVM actually calls. `rootCause` = `unsound_approximation`.
- **Evidence:** the deciding clue was in the boundary data: `staticCalleesAtSite` already contains `next():Map$Entry`, so the receiver type was not missing.
- **Test case:** rewritten, from a `HashMap` passed through a `Map` parameter to a user interface `I<T>` with a covariant override.
- `pattern_class`: `virtual_dispatch_pointer_analysis_imprecision` → `covariant_return_bridge_method_dispatch`.

## Summary

| What changed | Cases |
|---|---|
| Root cause replaced (mechanism and `rootCause` label) | OPAL b366, Soot b29 |
| Root cause corrected (wrong fact fixed, same category) | OPAL b504 |
| Root cause unchanged; only the test case or expected edge fixed | WALA b317, Soot b34 |
| Test case rewritten | all 5 |

The revision fixed the explanation in 3 of the 5 cases. In the other 2 it only fixed the test case, which had not reproduced the miss (b34) or had not matched the program's put/get structure (b317).

## Rerun vs. original June run: same root cause?

Each of the 18 successful reruns' final `unsoundness_report.json` was compared with the original report in `results_<tool>_<bench>` (`original_run_dir` in the manifest), by the mechanism described in `toolLimitation.reason` and the tool-code evidence.

| Verdict | Count | Cases |
|---|---:|---|
| Same root cause | 15 | WALA: b2, b133, b317, b489 · OPAL: b366, b71 · Soot: b88, b34, b3, b137, b29, b187 (MiniDns), b7, b216, b187 (nekohtml) |
| Same gap, explained differently | 1 | OPAL b504 |
| Different root cause | 2 | OPAL b10, Soot b33 |

Agreement: 16/18 (89%) counting same-realm as same; 15/18 (83%) strict.

### Same gap, explained differently: OPAL b504, `FrameworkMethod.isShadowedBy` → `String.equals`
Both reports say OPAL gives no String type to the value returned by `Method.getName()`, so the receiver of `equals` is empty.
- June says `getName()` is a native method with no model.
- The rerun says it isn't native: it returns the field `Method.name`, and OPAL's synthesized reflective `Method` object never fills that field in.

The rerun's account is the more accurate one. It is the fix the rerun's own revision loop made (see above).

### Different root cause
- **OPAL b10, `LocalCache$Segment.copyEntry` → `StrongEntry.getKey`.**
  - June: `AtomicReferenceArray.get` is treated as a library method with no body that returns a synthetic `Object`, and the following `checkcast` to `ReferenceEntry` filters that `Object` out.
  - Rerun: OPAL's `Unsafe` model skips array bases (the `tpe.isObjectType` guard in `handleGetField`/`handlePutField`), so entries stored through `Unsafe.putObjectVolatile` into the `Object[]` are lost.
  - The rerun's explanation is the same one the June run gave first for this case, before its outer loop replaced it. It also matches the root cause June found for the sibling case b366.
  - Both explanations passed every check, each confirmed at `CallGraphAnalysis.scala` (June at line 184, the rerun at line 189). So in this case the checks could not tell the two explanations apart.
- **Soot b33, `ClassPathManager$1.run` → `ClassWorld.newRealm`.**
  - June: the receiver's points-to set is lost when it is stored and read back through javac's synthetic accessor methods and the enclosing instance's field (`precision_tradeoff`).
  - Rerun: `OnFlyCallGraphBuilder.findReceivers` registers the `doPrivileged` → `run()` edge as `Kind.GENERIC_FAKE` instead of `PRIVILEGED`. `GENERIC_FAKE` is not in `Kind.passesParameters()`, so `PAG.addCallTarget` skips the `arg0` → `this` assignment, and `run()`'s `this` and `this$0` are empty (`unsound_approximation`).
  - This is the same mechanism both runs found for Soot b187 (MiniDns), and it gives a concrete reason why the field read comes back empty.

### Labels vs. substance
- `pattern_class` is free text and doesn't match exactly in any of the 18 pairs, even where the root cause is the same. Only the mechanism is comparable.
- The `rootCause` category changed in 4 cases even though the mechanism stayed the same in 3 of them, so `rootCause` isn't reliable as a match criterion.

| Case | June | Rerun | Mechanism |
|---|---|---|---|
| WALA b489 | `missing_model` | `design_decision` | same |
| Soot b187 (MiniDns) | `missing_model` | `unsound_approximation` | same |
| Soot b7 | `design_decision` | `missing_model` | same |
| Soot b33 | `precision_tradeoff` | `unsound_approximation` | different |
