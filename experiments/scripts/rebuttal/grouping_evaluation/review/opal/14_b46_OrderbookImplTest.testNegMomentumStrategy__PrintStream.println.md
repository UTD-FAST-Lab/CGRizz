# OPAL #14: `b46_OrderbookImplTest.testNegMomentumStrategy__PrintStream.println`

- member program: `url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8` (njr, cross-program)
- representative: `b69_TestMain.main__PrintStream.println` (group of 97, stratum `b69_TestMain.main__PrintStream.println`)
- draft verdict: strict **different**, realm **different** Same
- note: TACAI dead-code elimination drops post-loop println site (unsure)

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

- edge: `test.implementations.OrderbookImplTest.testNegMomentumStrategy()` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `dead_code_elimination_in_ai_tac`
- full report: [unsoundness_report.json](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b46_OrderbookImplTest.testNegMomentumStrategy__PrintStream.println/unsoundness_report.json) · run dir: [b46_OrderbookImplTest.testNegMomentumStrategy__PrintStream.p](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b46_OrderbookImplTest.testNegMomentumStrategy__PrintStream.println)

**toolLimitation.reason**

OPAL builds its call graph by iterating the statements of the AI-refined three-address code (TACAI), not the raw bytecode. The TAC is produced from a base abstract-interpretation result, and TACAI performs dead-code elimination: any program counter whose AI operands array entry is null (i.e. the abstract interpreter never recorded it as executed) is dropped from tac.stmts. Because the final println at PC 127 is only reachable on the normal fall-through exit of the for-each loop, if the base AI does not record PC 127 as executed, that VirtualFunctionCall statement is absent from the TAC. CallGraphAnalysis.processMethod then never sees the call site, so no callee (not even a CHA/declared-type fallback) is ever emitted — yielding an empty staticCalleesAtSite and a silently missed edge. Confirmed by instrumentation at OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:422, inside handleVirtualCall (the virtual-call processing site reached from the tac.stmts.foreach loop in processMethod): the probe fired for the earlier PrintStream call but never for the post-loop println at PC 127, proving that call site is dropped before it ever reaches handleVirtualCall.

**toolLimitation.rootCause**

unsound_approximation

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:422",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:218",
  "OPAL/tac/src/main/scala/org/opalj/tac/TACAI.scala:139",
  "OPAL/tac/src/main/scala/org/opalj/tac/TACAI.scala:161",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/L0TACAIAnalysis.scala:83"
 ],
 "codeSnippet": "// CallGraphAnalysis.processMethod iterates only AI-surviving statements:\n val tac = state.tac\n tac.stmts.foreach { case VirtualFunctionCallStatement(call) => handleVirtualCall(...) ... case _ => /*nothing to do*/ }\n// TACAI.scala decides a PC is dead when the AI operands are null:\n def wasExecuted(pc: Int) = operandsArray(pc) != null   // PC 127 pruned if false -> call site never emitted"
}
```

**evidence**

- src/test/implementations/OrderbookImplTest.java:129 — final `System.out.println("Test Passed")` that is only reached after the for-each loop over the runStrategy result completes; this is the call site reported at bytecode PC 127.
- jar:test/implementations/OrderbookImplTest.testNegMomentumStrategy — PC 122: getstatic System.out; PC 125: ldc "Test Passed"; PC 127: invokevirtual java/io/PrintStream.println:(Ljava/lang/String;)V — the missed edge, a plain monomorphic invokevirtual on the concrete PrintStream receiver (not reflection, not polymorphic dispatch).
- jar:test/implementations/OrderbookImplTest.testNegMomentumStrategy — PC 5: invokevirtual java/io/PrintStream.print (the method's first PrintStream call) IS resolved, showing OPAL handles the PrintStream receiver fine; only the post-loop call site at PC 127 is omitted.
- src/test/runner/OrderbookTestRunner.java:15 — testNegMomentumStrategy is invoked from run(), which is reached from TestRunner.main, so the caller method itself is reachable in both static and dynamic CGs (consistent with the trace main -> OrderbookTestRunner.run -> testNegMomentumStrategy).
- Boundary metadata: staticCalleesAtSite is EMPTY at PC 127 — OPAL resolved no callee at all at this site, indicating the statement was never processed rather than mis-resolved to a wrong target.
