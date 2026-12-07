# OPAL #19: `b37_TypeAdapter.adapterFor__Object.equals`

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
- pattern_class: `virtual_dispatch_on_untracked_reflective_receiver`
- full report: [unsoundness_report.json](../../opal/runs/fitjava-1.1/OPAL/0-CFA/b37_TypeAdapter.adapterFor__Object.equals/unsoundness_report.json) · run dir: [b37_TypeAdapter.adapterFor__Object.equals](../../opal/runs/fitjava-1.1/OPAL/0-CFA/b37_TypeAdapter.adapterFor__Object.equals)

**toolLimitation.reason**

OPAL's 0-CFA TypeBasedPointsToCallGraphKey resolves a virtual call's targets strictly from the receiver variable's points-to (type) set. The receiver of equals() at PC 380 is the `type` parameter, a java.lang.Class produced only by java.lang.reflect.Field.getType() and java.lang.reflect.Method.getReturnType(). OPAL models Class.forName/getPrimitiveClass/defineClass as Class allocations in its ConfiguredNativeMethods points-to config (reference.conf), but it does NOT model Field.getType() or Method.getReturnType() as returning a java.lang.Class points-to object. The scheduler set of TypeBasedPointsToCallGraphKey also excludes ReflectionRelatedCallsAnalysis. Consequently no java.lang.Class points-to object is ever created for the `type` parameter, its points-to set is empty, foreachType's forNewestNTypes(numTypes=0) iterates over nothing, project.instanceCall is never consulted, and java.lang.Object.equals is never added as a callee. CONFIRMED by annotation/trace at OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:247, where the instrumented processMethod detects that the enclosing caller emits an untracked reflective java.lang.Class (Field.getType()/Method.getReturnType()) whose empty points-to set causes the virtual Object.equals callee to be omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:247",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/cg/TypeBasedPointsToCallGraphKey.scala:45",
  "OPAL/tac/src/main/resources/reference.conf:266"
 ],
 "codeSnippet": "typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe => if (isPossibleType(use, tpe) ...) handleType(tpe) }  // actualTypes = receiver `type` points-to set; Field.getType()/Method.getReturnType() are absent from the ConfiguredNativeMethods points-to config, so the set is empty (numTypes==0), the body never runs, and Object.equals is omitted."
}
```

**evidence**

- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:57 — `if (type.equals(Double.class)) return new ClassDoubleAdapter();` The virtual call `type.equals(...)` is made ON the `type` parameter (a java.lang.Class). Since Class does not override equals(), javac emits `invokevirtual java/lang/Object.equals` at bytecode PC 380.
- fit/TypeAdapter.class adapterFor PC 377-380 — `getstatic class$java$lang$Double ... 380: invokevirtual #17 // java/lang/Object.equals:(Ljava/lang/Object;)Z`. The equals RECEIVER is `aload_0` (the `type` parameter); `class$java$lang$Double` (Double.class) is only the ARGUMENT. The missed edge depends on the points-to set of the receiver `type`, not of the argument.
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:25-26 — `on(Fixture, Field)` passes `field.getType()` into `on(...)` -> `adapterFor(type)`, so the `type` parameter is the return value of java.lang.reflect.Field.getType().
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:32-33 — `on(Fixture, Method)` passes `method.getReturnType()` into `adapterFor(type)`, so the `type` parameter is the return value of java.lang.reflect.Method.getReturnType(). Both getType() and getReturnType() are reflective/native JDK methods whose returned java.lang.Class object is not modeled as a points-to allocation, so the receiver `type`'s points-to set is empty.
