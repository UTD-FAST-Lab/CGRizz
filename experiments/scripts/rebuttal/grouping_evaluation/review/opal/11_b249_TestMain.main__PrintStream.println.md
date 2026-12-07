# OPAL #11: `b249_TestMain.main__PrintStream.println`

- member program: `urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8` (njr, same program as representative)
- representative: `b69_TestMain.main__PrintStream.println` (group of 97, stratum `b69_TestMain.main__PrintStream.println`)
- draft verdict: strict **same**, realm **same**
- note: System.out empty; initializeSystemClass bootstrap never reachable

## Representative

- edge: `com.strategy.util.TestMain.main(java.lang.String[])` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_on_empty_points_to_receiver`
- full report: [unsoundness_report.json](../../../../results_opal_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b69_TestMain.main__PrintStream.println/unsoundness_report.json) · run dir: [b69_TestMain.main__PrintStream.println](../../../../results_opal_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b69_TestMain.main__PrintStream.println)

**toolLimitation.reason**

In TypeBasedPointsToCallGraphKey (0-CFA), the virtual call's targets are derived solely from the points-to (type) set of the receiver. The receiver here is java.lang.System.out, read via GetStatic; its points-to set is populated only through the configured native model for System.setOut0 (reference.conf), which forwards the points-to set of setOut0's parameter into the field. That parameter receives a concrete PrintStream only if the JDK bootstrap chain inside System.initializeSystemClass (FileDescriptor.out -> FileOutputStream/BufferedOutputStream -> new PrintStream(...)) is analyzed and reachable in the points-to propagation. In the application-scoped NJR setup the JDK allocation chain feeding System.out is not delivered into the field's points-to set, so the set stays empty (NoTypes). doHandleVirtualCall then iterates typeIterator.foreachType over an empty type set, the handleType callback that would register PrintStream.println as a callee never fires, and the edge is dropped. There is no CHA/declared-type fallback for the concrete receiver type in the points-to-based call graph. CONFIRMED via instrumentation: the inserted probe in CallGraphAnalysis.scala (doHandleVirtualCall) fired for this call site, logging '[UNSOUNDNESS] virtual_dispatch_on_empty_points_to_receiver | caller=com.strategy.util.TestMain.main(...)', confirming that foreachType resolved no target type (resolvedAnyTarget=false, cbsTargets empty) and the println callee edge was never registered.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:187",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:704",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:203",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1229"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, ...)\n typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... handleCall(...) } // empty receiver points-to set => body never runs => println callee never added"
}
```

**evidence**

- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/src/com/strategy/util/TestMain.java:53 — System.out.println("computing path from " + pos1 + " to " + pos2)
- extracted_jar/com/strategy/util/TestMain.class PC 13/119 — getstatic Field java/lang/System.out:Ljava/io/PrintStream; loads the receiver
- extracted_jar/com/strategy/util/TestMain.class PC 151 — invokevirtual Method java/io/PrintStream.println:(Ljava/lang/String;)V (the missed virtual call); receiver is the static field System.out whose declared type is the non-precise PrintStream
- The receiver of the call is the JDK static field java.lang.System.out, whose concrete PrintStream value is established by the JVM during bootstrap (System.initializeSystemClass -> setOut0), not by any putstatic in the analyzed application code.

## Group member

- edge: `com.strategy.util.TestMain.main(java.lang.String[])` → `java.io.PrintStream.println(double)`
- pattern_class: `virtual_dispatch_unseeded_jdk_receiver`
- full report: [unsoundness_report.json](../../opal/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b249_TestMain.main__PrintStream.println/unsoundness_report.json) · run dir: [b249_TestMain.main__PrintStream.println](../../opal/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b249_TestMain.main__PrintStream.println)

**toolLimitation.reason**

The receiver of the call at PC 176 is the JDK static field java.lang.System.out, which is assigned natively by the JVM during startup via System.initializeSystemClass -> setOut0. OPAL models setOut0 as a configured method that writes its PrintStream parameter into the System.out field (reference.conf setOut0 pointsTo entry), but under the default ApplicationWithoutJREEntryPointsFinder only application main methods are entry points; initializeSystemClass/setOut0 is never made reachable and the configured write never fires. Consequently the points-to set of the System.out field read stays empty, and when the type iterator resolves the invokevirtual it calls foreachType over zero receiver types, adding no dispatch edge to any println overload. The analysis thus silently omits PrintStream.println(double) at this site. Annotation and trace confirmed this manifests in OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala at line 180: the typeIterator.foreachType dispatch loop (lines 157-174) executes zero iterations for the empty System.out receiver points-to set, leaving resolvedAnyReceiverType false (observed at the instrumentation point at line 180) so no println edge is added.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:180",
  "OPAL/br/src/main/scala/org/opalj/br/analyses/cg/EntryPointFinder.scala:64",
  "OPAL/br/src/main/scala/org/opalj/br/analyses/cg/EntryPointFinder.scala:30",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:470",
  "OPAL/tac/src/main/resources/reference.conf:1229"
 ],
 "codeSnippet": "typesProperty.types.iterator.filter { tpe => isPossibleType(use, tpe) || additionalTypes.contains(tpe) }.foreach(handleType) // empty receiver PTS for System.out => zero handleType calls => no println edge"
}
```

**evidence**

- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/src/com/strategy/util/TestMain.java:56 — System.out.println(path.pathCount()) selects the println(double) overload
- extracted_jar/com/strategy/util/TestMain.class PC 168 — getstatic java/lang/System.out:Ljava/io/PrintStream; reads the receiver for the missed call
- extracted_jar/com/strategy/util/TestMain.class PC 173 — invokevirtual net/sf/javabdd/BDD.pathCount:()D produces the double argument
- extracted_jar/com/strategy/util/TestMain.class PC 176 — invokevirtual java/io/PrintStream.println:(D)V is the exact missed call instruction, a non-interface virtual dispatch on the System.out receiver
