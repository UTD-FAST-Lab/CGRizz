# OPAL #9: `b217_AlgorithmicTradeTest.testEvaluateTradeSameVolume__PrintStream.print`

- member program: `url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8` (njr, cross-program)
- representative: `b69_TestMain.main__PrintStream.println` (group of 97, stratum `b69_TestMain.main__PrintStream.println`)
- draft verdict: strict **same**, realm **same**
- note: System.out empty; JDK bootstrap setOut0 not propagated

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

- edge: `test.implementations.order.AlgorithmicTradeTest.testEvaluateTradeSameVolume()` → `java.io.PrintStream.print(String)`
- pattern_class: `virtual_dispatch_empty_points_to_set`
- full report: [unsoundness_report.json](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b217_AlgorithmicTradeTest.testEvaluateTradeSameVolume__PrintStream.print/unsoundness_report.json) · run dir: [b217_AlgorithmicTradeTest.testEvaluateTradeSameVolume__Print](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b217_AlgorithmicTradeTest.testEvaluateTradeSameVolume__PrintStream.print)

**toolLimitation.reason**

Under the type-based points-to configuration used for 0-CFA (TypeBasedPointsToCallGraphKey), the virtual call on receiver System.out is resolved solely by iterating the points-to set of that receiver; there is no CHA/declared-type fallback. System.out is a native-initialized static field whose points-to set is only populated via the configured setOut0 model, which requires the JRE chain System.registerNatives -> initializeSystemClass -> newPrintStream -> setOut0 to be analyzed and the allocated PrintStream to flow into setOut0's parameter 1. That modeled flow does not populate the System.out field in this run, so the receiver's points-to set is empty and foreachType never iterates any type, producing zero call-graph targets for print. Confirmed by annotation at CallGraphAnalysis.scala:181 (handleVirtualCall): the instrumentation inside the if (resolvedTypeCount == 0) branch fired for this call site, proving the foreachType loop at line 157 iterated an empty points-to set and emitted no target, with no CHA/declared-type fallback.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:181",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:569",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1229"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => val tgtR = project.instanceCall(...); handleCall(...) } // body never runs when the receiver (System.out) points-to set is empty; no declared-type/CHA fallback"
}
```

**evidence**

- programs/njr/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/src/test/implementations/order/AlgorithmicTradeTest.java:51 — System.out.print("Testing with same volume......")
- bytecode testEvaluateTradeSameVolume PC 0: getstatic java/lang/System.out:Ljava/io/PrintStream; — receiver is the static field System.out
- bytecode testEvaluateTradeSameVolume PC 5: invokevirtual java/io/PrintStream.print:(Ljava/lang/String;)V — virtual call whose receiver type comes from the points-to set of System.out
- All 3 boundaries in this run are System.out.print/println misses (b46, b157, b217), confirming a systematic empty points-to set for System.out rather than a method-specific issue
- JDK8 java.lang.System.initializeSystemClass bytecode: newPrintStream(FileOutputStream,String) -> setOut0(PrintStream) is the only writer of System.out (it is a native field written via the setOut0 model)
