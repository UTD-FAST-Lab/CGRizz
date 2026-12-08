# OPAL #7: `b147_SerializedObject.read__PrintStream.println`

- member program: `url270fc4f5ee_ykcilborw_Joust_tgz-pJ8-fri_patterns_interpreter_parsergenerator_examples_HowToOverrideLexerImplJ8` (njr, cross-program)
- representative: `b69_TestMain.main__PrintStream.println` (group of 97, stratum `b69_TestMain.main__PrintStream.println`)
- draft verdict: strict **same**, realm **same**
- note: System.err empty; JDK bootstrap setErr0 not propagated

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

- edge: `fri.patterns.interpreter.parsergenerator.builder.SerializedObject.read(java.lang.String)` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_receiver_pointsto_on_jvm_initialized_static_field`
- full report: [unsoundness_report.json](../../opal/runs/url270fc4f5ee_ykcilborw_Joust_tgz-pJ8-fri_patterns_interpreter_parsergenerator_examples_HowToOverrideLexerImplJ8/OPAL/0-CFA/b147_SerializedObject.read__PrintStream.println/unsoundness_report.json) · run dir: [b147_SerializedObject.read__PrintStream.println](../../opal/runs/url270fc4f5ee_ykcilborw_Joust_tgz-pJ8-fri_patterns_interpreter_parsergenerator_examples_HowToOverrideLexerImplJ8/OPAL/0-CFA/b147_SerializedObject.read__PrintStream.println)

**toolLimitation.reason**

Under TypeBasedPointsToCallGraphKey (0-CFA), OPAL resolves a virtual call by iterating the points-to set of the receiver (TypeIterator.foreachType -> typesProperty.forNewestNTypes). The receiver of println at both call sites is read from the static field java.lang.System.err via handleGetStatic, which returns currentPointsTo(defSite, field). That field is written ONLY by the native method System.setErr0; OPAL models this via the ConfiguredMethodsPointsToAnalysis reference.conf entry for setErr0 (lhs=System.err, rhs=setErr0 param index 1), but that relation is applied only if setErr0 becomes reachable through System.registerNatives->initializeSystemClass AND the concrete PrintStream allocation from initializeSystemClass/newPrintStream flows in as its argument. In this program that bootstrap chain is not driven to populate the field, so the points-to set of System.err stays EMPTY (NoTypes). Consequently foreachType's loop body never fires, no receiver type is produced, and neither PrintStream.println call site (PC 28 and PC 77) gets any callee — both println edges are omitted and staticCalleesAtSite is empty. Confirmed by annotation/trace: the missed-callee site surfaces at CallGraphAnalysis.scala:187 (inside handleVirtualCall), where the guard `!isPrecise && resolvedTargetTypes == 0 && cbsTargets.isEmpty` at line 183 holds, so the virtual dispatch produced zero resolved target types and no callee edge is added for the println call.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:183-187",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:203-213",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700-708",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:68-83",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1242-1256",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/cg/TypeBasedPointsToCallGraphKey.scala:44-53"
 ],
 "codeSnippet": "typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe => if (isPossibleType(use, tpe)) handleType(tpe) } // receiver = points-to of System.err; set is empty (NoTypes), so handleType is never called and PrintStream.println is never resolved"
}
```

**evidence**

- programs/njr/url270fc4f5ee_.../src/fri/patterns/interpreter/parsergenerator/builder/SerializedObject.java:35 — the missed call is `System.err.println(e.getMessage())`; the receiver is the static field `java.lang.System.err` of declared type `java.io.PrintStream`
- programs/njr/url270fc4f5ee_.../src/fri/patterns/interpreter/parsergenerator/builder/SerializedObject.java:27 — a SECOND `System.err.println(...)` on the normal (non-exception) path; the input boundaries.json contains TWO entries with the identical missed callee java/io/PrintStream.println — one at line 27/PC 28 and one at line 35/PC 77 — both are missed and both have empty staticCalleesAtSite, which rules out the earlier 'exception-handler dead-code' hypothesis (a pruned handler would miss only PC 77, not PC 28)
- SerializedObject.read bytecode: PC 6 `getstatic System.err:PrintStream` then PC 28 `invokevirtual PrintStream.println` (normal path), and PC 70 `getstatic System.err:PrintStream` then PC 77 `invokevirtual PrintStream.println` (handler path). The receiver of BOTH virtual calls is the value read from the static field java/lang/System.err
- JDK java.lang.System: the fields `out`/`err` (declared `public static final PrintStream`) are never assigned by ordinary bytecode in the application; they are populated only via the NATIVE methods System.setOut0/System.setErr0 (invoked from the private static initializer helper initializeSystemClass, which allocates the PrintStream in newPrintStream and passes it to the native setter). OPAL/0-CFA does not execute native code, so the PrintStream allocation never reaches the field through normal data flow
- SerializedObject.read bytecode: PC 74 `invokevirtual java/lang/Exception.getMessage` sits in the SAME handler block as PC 77 — the handler block IS analyzed (its getMessage call is resolved), confirming the handler is NOT pruned; only the PrintStream.println virtual dispatches are unresolved because their receiver (System.err) has an empty points-to set
