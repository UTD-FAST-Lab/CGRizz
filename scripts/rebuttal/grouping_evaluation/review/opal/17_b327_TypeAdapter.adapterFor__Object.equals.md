# OPAL #17: `b327_TypeAdapter.adapterFor__Object.equals`

- member program: `fitjava-1.1` (xcorpus, cross-program)
- representative: `b191_ogLog.error__PrintStream.println` (group of 59, stratum `b191_ogLog.error__PrintStream.println`)
- draft verdict: strict **different**, realm **different**
- note: Field.getType/Method.getReturnType Class not modeled; empty receiver

## Representative

- edge: `org.apache.log4j.helpers.LogLog.error(String, Throwable)` → `java.io.PrintStream.println(String)`
- pattern_class: `virtual_dispatch_on_jdk_static_field`
- full report: [unsoundness_report.json](../../../../results_opal_njr/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/OPAL/0-CFA/b191_ogLog.error__PrintStream.println/unsoundness_report.json) · run dir: [b191_ogLog.error__PrintStream.println](../../../../results_opal_njr/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/OPAL/0-CFA/b191_ogLog.error__PrintStream.println)

**toolLimitation.reason**

OPAL's 0-CFA points-to analysis populates System.err's points-to set by tracking what is passed to the native System.setErr0(PrintStream) method, which is modeled in reference.conf. However, setErr0 only receives a PrintStream allocation when System.initializeSystemClass() runs (called from the modeled registerNatives()). Since OPAL loads JDK classes as interface-only by default (libraryClassFilesAreInterfacesOnly = true), initializeSystemClass's body is stripped and never analyzed, so no PrintStream allocation ever flows into setErr0 and thus into System.err. With an empty points-to set for System.err, the receiver variable at the invokevirtual site has no concrete types, and foreachType produces no candidates, so no call edge to PrintStream.println is generated. Confirmed by annotation: the foreachType iteration at CallGraphAnalysis.scala:157 produces zero types for the System.err receiver, leaving unsoundnessProducedAnyType false, which triggers the [UNSOUNDNESS] detection at CallGraphAnalysis.scala:176-181 (instrumented print at line 179) without ever emitting the call edge to PrintStream.println.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157-181",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:203-213",
  "tools/opal/OPAL/br/src/main/scala/org/opalj/br/analyses/AnalysisApplication.scala:280"
 ],
 "codeSnippet": "// AnalysisApplication.scala:280 \u2014 library methods loaded without bodies by default\nlibraryClassFilesAreInterfacesOnly = !completelyLoadLibraries,\n// CallGraphAnalysis.scala:156 \u2014 no type in points-to set means no call edge\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... }"
}
```

**evidence**

- urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8.jar!org/apache/log4j/helpers/LogLog.class:PC 7 — getstatic java/lang/System.err:Ljava/io/PrintStream; loads the static field as the virtual call receiver
- urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8.jar!org/apache/log4j/helpers/LogLog.class:PC 29 — invokevirtual java/io/PrintStream.println:(Ljava/lang/String;)V dispatches on the System.err receiver
- urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8.jar!org/apache/log4j/helpers/LogLog.class:PC 10 — builds the message string via StringBuffer; PC 29 is the virtual call site whose receiver was loaded from System.err at PC 7

## Group member

- edge: `fit.TypeAdapter.adapterFor(java.lang.Class)` → `java.lang.Object.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_empty_receiver_points_to_from_unmodeled_reflection`
- full report: [unsoundness_report.json](../../opal/runs/fitjava-1.1/OPAL/0-CFA/b327_TypeAdapter.adapterFor__Object.equals/unsoundness_report.json) · run dir: [b327_TypeAdapter.adapterFor__Object.equals](../../opal/runs/fitjava-1.1/OPAL/0-CFA/b327_TypeAdapter.adapterFor__Object.equals)

**toolLimitation.reason**

OPAL's TypeBasedPointsTo (0-CFA) resolves the virtual call at PC 452 by iterating the points-to set of the receiver `type`. That points-to set is empty: `type` is the formal parameter of adapterFor, and the only java.lang.Class values flowing into it come from the reflective getter Field.getType() (and Method.getReturnType()), which OPAL's reflection model does not model. ReflectionAllocationsAnalysis only allocates Class/Method/Constructor points-to objects for a fixed whitelist (Class.forName, getConstructor, getDeclaredConstructor, getMethod, getDeclaredMethod, MethodHandles lookups). Field.getType(), Method.getReturnType(), and Class.getField/getDeclaredField are absent, so no Class instance is ever created for `type`. With an empty receiver points-to set, foreachType has no types to iterate, so the call-graph analysis adds no callee at PC 452 and the edge adapterFor -> Object.equals is never created. Note: even a class constant on the receiver would have dispatched to Object.equals; the loss is specifically because the receiver's points-to set is empty under the unmodeled reflective source. Confirmed via annotation and trace check: the root cause manifests in OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala at line 222, where the assignment of an unmodeled reflective Class getter's result (Field.getType()/Method.getReturnType() returning java.lang.Class) is processed while analyzing adapterFor's caller and no Class allocation is added to the def-site's points-to set, leaving the receiver `type` with an empty points-to set downstream.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:222",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ReflectionAllocationsAnalysis.scala:41"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... handleCall(...) }  // actualTypes (points-to of `type`) is empty -> body never runs -> no edge at PC 452. In TypeIterator.foreachType: typesProperty.forNewestNTypes(typesProperty.numTypes){...} iterates 0 types. ReflectionAllocationsAnalysis whitelists forName/getConstructor/getMethod/... but NOT Field.getType()."
}
```

**evidence**

- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:59 - `type.equals(Boolean.class)` virtual call on a java.lang.Class receiver; compiled to `invokevirtual java/lang/Object.equals` at PC 452 (Class does not override equals, so it dispatches to Object.equals at runtime).
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:39 - `adapterFor(Class type)`; `type` is the formal parameter that is the receiver of every `type.equals(...)` call (PCs 11,29,47,...,452).
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:26 - `on(Fixture, Field)` calls `on(fixture, field.getType())`; the Class passed to adapterFor originates from the reflective getter Field.getType().
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:33 - `on(Fixture, Method)` calls `on(fixture, method.getReturnType())`; another reflective Class source feeding adapterFor.
- fitjava-1.1-sources/source/imp/java/src/fit/FrameworkTest.java:19 - `TypeAdapter.on(f, f.getClass().getField("sampleInt"))`; the Field objects originate from Class.getField(...), whose result then feeds Field.getType() -> the receiver of the missed call.
- disassembly of fit.TypeAdapter.adapterFor (super.jar): PC 452 `invokevirtual #17 // Method java/lang/Object.equals:(Ljava/lang/Object;)Z` with receiver aload_0 (the Class parameter `type`).
