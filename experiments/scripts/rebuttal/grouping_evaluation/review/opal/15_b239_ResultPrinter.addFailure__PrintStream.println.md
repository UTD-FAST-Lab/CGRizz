# OPAL #15: `b239_ResultPrinter.addFailure__PrintStream.println`

- member program: `url633772aa30_isma3l_Tp2_tgz-pJ8-ar_fiuba_tecnicas_framework_Pruebas_Casos1_MainJ8` (njr, cross-program)
- representative: `b191_ogLog.error__PrintStream.println` (group of 59, stratum `b191_ogLog.error__PrintStream.println`)
- draft verdict: strict **different**, realm **different** Same
- note: caller unreachable: listener stored in JDK List, read via Iterator.next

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

- edge: `ar.fiuba.tecnicas.framework.JTest.ResultPrinter.addFailure(ar.fiuba.tecnicas.framework.JTest.Test, java.lang.String, java.lang.Throwable)` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_unreachable_caller_via_jdk_collection_flow`
- full report: [unsoundness_report.json](../../opal/runs/url633772aa30_isma3l_Tp2_tgz-pJ8-ar_fiuba_tecnicas_framework_Pruebas_Casos1_MainJ8/OPAL/0-CFA/b239_ResultPrinter.addFailure__PrintStream.println/unsoundness_report.json) · run dir: [b239_ResultPrinter.addFailure__PrintStream.println](../../opal/runs/url633772aa30_isma3l_Tp2_tgz-pJ8-ar_fiuba_tecnicas_framework_Pruebas_Casos1_MainJ8/OPAL/0-CFA/b239_ResultPrinter.addFailure__PrintStream.println)

**toolLimitation.reason**

The missed println edge lives inside ResultPrinter.addFailure, which OPAL only analyzes if it marks that method reachable. Reachability depends on resolving the interface call TestListener.addFailure(...) in TestReport.addFailure, whose receiver is the element returned by java.util.Iterator.next() over the testListeners List. The ResultPrinter object reaches that list via java.util.List.add (through TestReport.addListener) and leaves it via ArrayList.iterator()/Iterator.next(). OPAL's type-based (0-CFA) points-to analysis has no points-to model for these JDK collection methods: they have no analyzed body / no formal parameters, so when the caller's analysis processes the call it takes the 'fps == null' branch and merely records state.addIncompletePointsToInfo(pc) without flowing the receiver/argument into the container or returning it from next(). Consequently the Iterator.next() receiver's points-to set never contains ResultPrinter, the interface call TestListener.addFailure is not resolved to ResultPrinter.addFailure, that caller stays unreachable, and its inner invokevirtual to java.io.PrintStream.println is never added to the call graph. The miss is a caller-reachability/container-flow problem, not a println overload-resolution or receiver-type problem (the println receiver is a concrete System.out PrintStream). Annotation and trace checking confirmed this at OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:188: while analyzing the caller (TestReport.addFailure), the interface call's receiver has an empty points-to set, so the `!isPrecise && visitedTargetTypes == 0 && cbsTargets.isEmpty` branch is taken, foreachType visits zero concrete receiver types, and no callee edge is created for ResultPrinter.addFailure (and transitively none for PrintStream.println).

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:188",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:406",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:103",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/TypeBasedAnalysis.scala:29"
 ],
 "codeSnippet": "// AbstractPointsToAnalysis.handleDirectCall: when the target (e.g. a JDK collection method) has no formal parameters/body\n} else {\n    state.addIncompletePointsToInfo(pc)\n} // receiver/args are NOT propagated through the collection, and no return value is modeled"
}
```

**evidence**

- src/ar/fiuba/tecnicas/framework/JTest/ResultPrinter.java:7 — field 'private PrintStream printStream;' declared with concrete JDK type java.io.PrintStream
- src/ar/fiuba/tecnicas/framework/JTest/ResultPrinter.java:9-11 — constructor stores its PrintStream parameter into the printStream field
- src/ar/fiuba/tecnicas/framework/JTest/ResultPrinter.java:37 — printStream.println(...) is invokevirtual java/io/PrintStream.println:(Ljava/lang/String;)V at PC 32 (receiver is the printStream field)
- TestRunner.<init> (bytecode): PC 5 new ResultPrinter; PC 9 getstatic java/lang/System.out:Ljava/io/PrintStream; ; PC 12 invokespecial ResultPrinter.<init>(PrintStream) — the receiver flowing into println is System.out, a concrete java.io.PrintStream
- TestRunner.createTestReport (bytecode): PC 55 getfield resultPrinter (type ResultPrinter); PC 58 invokevirtual TestReport.addListener(TestListener) — the ResultPrinter object is stored into the TestReport.testListeners list
- TestReport.addFailure (bytecode): PC 20 getfield testListeners:Ljava/util/List; ; PC 24 List.iterator; PC 43 Iterator.next; PC 48 checkcast TestListener; PC 61 invokeinterface TestListener.addFailure(Test,String,Throwable) — the caller ResultPrinter.addFailure is only reached if the Iterator.next() receiver points-to set contains the ResultPrinter type
