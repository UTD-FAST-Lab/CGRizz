# OPAL #12: `b33_OrderbookImplTest.testRunRandomStrategy__PrintStream.println`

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

- edge: `test.implementations.OrderbookImplTest.testRunRandomStrategy()` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_points_to_receiver`
- full report: [unsoundness_report.json](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b33_OrderbookImplTest.testRunRandomStrategy__PrintStream.println/unsoundness_report.json) · run dir: [b33_OrderbookImplTest.testRunRandomStrategy__PrintStream.pri](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b33_OrderbookImplTest.testRunRandomStrategy__PrintStream.println)

**toolLimitation.reason**

In TypeBasedPointsToCallGraphKey (0-CFA), a virtual call whose receiver type is not precise (PrintStream is non-final) is resolved purely from the receiver variable's points-to set: CallGraphAnalysis.doHandleVirtualCall calls typeIterator.foreachType over the receiver's TypeBasedPointsToSet and only emits an edge per concrete type it contains. The receiver here is the static field System.out, loaded via getstatic and handled by handleGetStatic, whose points-to set is populated only through the configured write chain System.<clinit> -> registerNatives -> initializeSystemClass -> setOut0 (reference.conf pointsTo entry assigning setOut0's parameter to System.out). In this run that native JDK initialization chain was not driven as reachable, so System.out's points-to set stayed empty; foreachType therefore iterated zero types, project.instanceCall/handleCall were never invoked, and no PrintStream.println edge was added. The non-precise fallback block only marks the call site incomplete / handles unknown-library overridable methods and never adds the concrete JDK target, so (unlike a CHA call graph which would resolve println from the declared receiver type alone) the edge is dropped. Confirmed by annotation: in CallGraphAnalysis.scala (doHandleVirtualCall), the injected probe at the empty-points-to detection block `if (!isPrecise && resolvedTargetTypes == 0 && cbsTargets.isEmpty)` fired for this exact call site (caller=OrderbookImplTest.testRunRandomStrategy, site=PrintStream.println), proving foreachType resolved zero target types (resolvedTargetTypes == 0) and no edge was emitted.

**toolLimitation.rootCause**

precision_tradeoff

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:178",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:705",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:161"
 ],
 "codeSnippet": "typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe => if (isPossibleType(use, tpe) || additionalTypes.contains(tpe)) handleType(tpe) } // empty receiver points-to set => handleType never fires => no println edge"
}
```

**evidence**

- programs/njr/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/src/test/implementations/OrderbookImplTest.java:71 — System.out.println("Test Passed"); the missed call (source line 71; the boundary's reported line 68 is a line-table approximation, PC 153 pins it to this statement)
- bytecode OrderbookImplTest.testRunRandomStrategy PC 148: getstatic #47 java/lang/System.out:Ljava/io/PrintStream; — receiver of the call is the static field System.out
- bytecode OrderbookImplTest.testRunRandomStrategy PC 151: ldc "Test Passed"
- bytecode OrderbookImplTest.testRunRandomStrategy PC 153: invokevirtual #72 java/io/PrintStream.println:(Ljava/lang/String;)V — the missed virtual call site; receiver type PrintStream is not final, so dispatch is resolved via the receiver's points-to set
- caller reachable via trace: TestRunner.main -> OrderbookTestRunner.run -> OrderbookImplTest.testRunRandomStrategy (caller is in both static and dynamic CGs), so the miss is at the call site, not a reachability gap of the caller
