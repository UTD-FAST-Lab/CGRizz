# OPAL #8: `b157_OrderbookImplTest.testNegMeanRevStrategy__PrintStream.println`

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

- edge: `test.implementations.OrderbookImplTest.testNegMeanRevStrategy()` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_on_natively_initialized_jdk_field`
- full report: [unsoundness_report.json](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b157_OrderbookImplTest.testNegMeanRevStrategy__PrintStream.println/unsoundness_report.json) · run dir: [b157_OrderbookImplTest.testNegMeanRevStrategy__PrintStream.p](../../opal/runs/url708d477f92_zSakare_SENG3011_tgz-pJ8-test_runner_TestRunnerJ8/OPAL/0-CFA/b157_OrderbookImplTest.testNegMeanRevStrategy__PrintStream.println)

**toolLimitation.reason**

The missed call is a virtual invoke whose receiver is read from the static field java.lang.System.out (bytecode getstatic at PC 122). In JDK 8 this field is assigned only through the native setOut0 inside initializeSystemClass, not via normal bytecode. OPAL's TypeBasedPointsToCallGraphKey (0-CFA) handles the receiver read with handleGetStatic (PointsToAnalysisBase.scala:203), which copies the points-to set of the System.out field entity into the call-site receiver. That field set is populated only if OPAL's configured native-method model (reference.conf setOut0 -> lhs System.out = rhs parameter(setOut0,index=1)) actually fires, which requires the chain System.<clinit> -> registerNatives -> (configured) initializeSystemClass -> newPrintStream -> setOut0 to all be reachable AND a concrete PrintStream type to propagate into setOut0's parameter. Under the coarse, context-insensitive type-based 0-CFA this propagation into the parameter of the native setter does not succeed, so the System.out field entity's points-to set stays empty. handleGetStatic therefore gives the receiver def-site an empty set, and the TypesBasedPointsToTypeIterator produces zero receiver types for the invokevirtual at PC 127, so no edge to PrintStream.println is created. This root cause was confirmed by annotation at PointsToAnalysisBase.scala:215, inside handleGetStatic's empty-field branch (guarded by fieldPointsTo.numElements == 0 && field.name == "out" && field.classFile.thisType.toJava == "java.lang.System"), which fired for caller OrderbookImplTest.testNegMeanRevStrategy at this getstatic site, proving the System.out field entity's points-to set is empty when the receiver is read. The failure is entirely in the caller-context processing of the getstatic + invokevirtual in testNegMeanRevStrategy, driven by the empty points-to set of the configured-but-unpopulated System.out field.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:161",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:215",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:69",
  "OPAL/tac/src/main/resources/reference.conf:1229"
 ],
 "codeSnippet": "// PointsToAnalysisBase.scala:203 handleGetStatic for System.out copies the field's points-to set into the receiver def-site:\nstate.includeSharedPointsToSet(defSiteObject, currentPointsTo(defSiteObject, field, filter), filter)\n// If the configured setOut0 model (reference.conf:1229 lhs System.out = rhs param) never populated the field, this set is empty and the invokevirtual println receiver resolves to no types -> edge missed."
}
```

**evidence**

- programs/njr/url708d477f92.../src/test/implementations/OrderbookImplTest.java:187 — System.out.println("Test Passed"); source maps to the trailing println; the reported source line 184 (assert statement) is a line-table discrepancy for the same method body.
- OrderbookImplTest.class testNegMeanRevStrategy() PC 122: getstatic #47 java/lang/System.out:Ljava/io/PrintStream; — receiver of the missed call is read from the static field System.out.
- OrderbookImplTest.class testNegMeanRevStrategy() PC 127: invokevirtual #72 java/io/PrintStream.println:(Ljava/lang/String;)V — the missed edge; its receiver points-to set is whatever flows from field System.out.
- JDK8 java.lang.System.<clinit>: calls registerNatives() then stores aconst_null into field out (out is initially null); the concrete PrintStream is installed only later.
- JDK8 java.lang.System.initializeSystemClass() PC 94/97: newPrintStream(...) -> setOut0(PrintStream) installs the real System.out via a native setter, so the field is never written by ordinary analyzable Java bytecode.
