# OPAL #13: `b359_Monitor.main__PrintStream.println`

- member program: `url542ae48576_tonyheadford_m68k_tgz-pJ8-m68k_MonitorJ8` (njr, cross-program)
- representative: `b69_TestMain.main__PrintStream.println` (group of 97, stratum `b69_TestMain.main__PrintStream.println`)
- draft verdict: strict **same**, realm **same**
- note: System.out empty; native setOut0 initialization not modeled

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

- edge: `m68k.Monitor.main(java.lang.String[])` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_on_unmodeled_native_initialized_field`
- full report: [unsoundness_report.json](../../opal/runs/url542ae48576_tonyheadford_m68k_tgz-pJ8-m68k_MonitorJ8/OPAL/0-CFA/b359_Monitor.main__PrintStream.println/unsoundness_report.json) · run dir: [b359_Monitor.main__PrintStream.println](../../opal/runs/url542ae48576_tonyheadford_m68k_tgz-pJ8-m68k_MonitorJ8/OPAL/0-CFA/b359_Monitor.main__PrintStream.println)

**toolLimitation.reason**

With the 0-CFA TypeBasedPointsToCallGraphKey, OPAL resolves the invokevirtual at PC 65 by iterating over the runtime types in the points-to set of the receiver (System.out). The receiver type comes from handleGetStatic, which reads the points-to set of the System.out field entity. Because the only writer of System.out is the native JDK method setOut0 (a native assignment that OPAL does not model and for which there is no stub/configured points-to entry), that field's points-to set stays empty. In doHandleVirtualCall (CallGraphAnalysis.scala, the typeIterator.foreachType dispatch loop), the loop then iterates over zero receiver types, so instanceCall is never resolved and no edge to PrintStream.println(String) is ever added. This was confirmed by annotating the SA tool at CallGraphAnalysis.scala:184: the instrumentation logs the boundary exactly when the dispatch-type count is zero, and it fired for caller main at this call site, proving the virtual-dispatch loop ran zero iterations. The miss is purely in the analysis of the caller (main): the receiver's points-to set is empty because the native field initialization is not modeled, not because PrintStream.println itself is unanalyzable.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:184 \u2014 confirmed via annotation inside doHandleVirtualCall: actualTypes = typeIterator.typesProperty(call.receiver, ...) is empty, so the typeIterator.foreachType dispatch loop runs zero iterations and the edge-adding handleCall is never invoked; the instrumentation at this line logs the boundary precisely when the dispatched-type count is zero and fired for this caller/site",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700 \u2014 points-to foreachType iterates typesProperty.forNewestNTypes(typesProperty.numTypes); an empty points-to set yields zero iterations",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:203 \u2014 handleGetStatic seeds the receiver def-site solely from the (empty) points-to set of the System.out field entity, since no analyzed code writes it (only the unmodeled native setOut0 does)"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType =>\n    val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor)\n    handleCall(callContext, call.name, call.descriptor, call.declaringClass, isStatic = false, possibleTgtType, pc, tgtR, calleesAndCallers)\n} // actualTypes (points-to set of System.out) is empty -> body never runs -> println edge omitted"
}
```

**evidence**

- programs/njr/url542ae48576_tonyheadford_m68k_tgz-pJ8-m68k_MonitorJ8/src/m68k/Monitor.java:80 — System.out.println("m68k Monitor v0.1 ..."); the argument is a String literal, so the invoked overload is println(String)
- bytecode m68k.Monitor.main PC 60: getstatic java/lang/System.out:Ljava/io/PrintStream; — receiver is the static field System.out of declared type java.io.PrintStream
- bytecode m68k.Monitor.main PC 65: invokevirtual java/io/PrintStream.println:(Ljava/lang/String;)V — the missed virtual call; receiver def-site is the GetStatic of System.out
- JDK java.lang.System: the static field 'out' is only ever assigned through the native path setOut0 (invoked from System.initializeSystemClass / setOut), never by a bytecode-visible allocation/PutStatic that OPAL's points-to analysis can observe
