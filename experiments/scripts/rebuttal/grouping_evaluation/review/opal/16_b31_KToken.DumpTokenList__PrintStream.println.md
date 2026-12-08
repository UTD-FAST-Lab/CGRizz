# OPAL #16: `b31_KToken.DumpTokenList__PrintStream.println`

- member program: `url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8` (njr, cross-program)
- representative: `b191_ogLog.error__PrintStream.println` (group of 59, stratum `b191_ogLog.error__PrintStream.println`)
- draft verdict: strict **same**, realm **same**
- note: System.out empty; JVM bootstrap chain not driven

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

- edge: `org.KonohaScript.KToken.DumpTokenList(int, java.lang.String, java.util.ArrayList, int, int)` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_on_jvm_bootstrapped_static_field`
- full report: [unsoundness_report.json](../../opal/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/OPAL/0-CFA/b31_KToken.DumpTokenList__PrintStream.println/unsoundness_report.json) · run dir: [b31_KToken.DumpTokenList__PrintStream.println](../../opal/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/OPAL/0-CFA/b31_KToken.DumpTokenList__PrintStream.println)

**toolLimitation.reason**

The receiver of the println invocation is the value of getstatic java/lang/System.out, a JDK static field whose concrete PrintStream is created and stored ONLY by the JVM bootstrap chain System.registerNatives -> initializeSystemClass -> newPrintStream -> setOut0 (a native). OPAL's points-to analysis has a config model for setOut0/setErr0 (reference.conf) but it only fires if that bootstrap is reachable with a non-empty argument points-to set. Under TypeBasedPointsToCallGraphKey (0-CFA) the entry points are supplied by ConfigurationEntryPointsFinder seeded solely by the application main (CallGraph.scala:431-446), so the JRE bootstrap that initializes System and calls setOut0/setErr0 is never driven. The System.out/System.err field points-to sets therefore remain empty (NoTypes). When OPAL analyses the CALLER method DumpTokenList and reaches the invokevirtual PrintStream.println at PC 143, CallGraphAnalysis.doHandleVirtualCall obtains the receiver types via typeIterator.typesProperty(call.receiver,...) (CallGraphAnalysis.scala:152) and iterates them with typeIterator.foreachType (CallGraphAnalysis.scala:157); because the set is empty the body of foreachType executes zero times, handleCall is never invoked, and no PrintStream.println edge is added. This was CONFIRMED by annotating the SA tool: a probe placed in doHandleVirtualCall (CallGraphAnalysis.scala:190) fired for this exact call site, observing that the resolved receiver-type count was zero (__unsoundnessResolvedTypeCount == 0) for the PrintStream.println call whose receiver is the JVM-bootstrapped System.out/System.err static field. This is not an upstream reflection/reachability problem (DumpTokenList is reachable and its other callees are found) and not a precision choice — it is a missing/incomplete model of the JVM bootstrap that initializes the System.out/System.err static fields, which is why every System.out/System.err call site in the program is missed identically.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:190",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:459",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1229"
 ],
 "codeSnippet": "// CallGraphAnalysis.doHandleVirtualCall, processing the caller's invokevirtual:\nval actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType =>\n  val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor)\n  handleCall(...) // never runs: System.out points-to set is NoTypes (setOut0 bootstrap undriven)\n}"
}
```

**evidence**

- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KToken.java:108 — System.out.println("End: " + Message); the reported missed call site (bytecode PC 143: invokevirtual java/io/PrintStream.println), receiver loaded at PC 121 via getstatic java/lang/System.out:Ljava/io/PrintStream;.
- DumpTokenList IS statically reachable (not a reflection/reachability miss): UntypedNode.java:188 calls KToken.DumpTokenList(0, "ParseNewNode2", ...) with a non-null constant Message via invokestatic, reached by the pure static/virtual chain main -> Konoha.Eval(Konoha.java:234 DefaultNameSpace.Eval, receiver is the final class KNameSpace) -> KNameSpace.Eval(KNameSpace.java:229 invokestatic ParseNewNode2) -> UntypedNode.ParseNewNode2 -> KToken.DumpTokenList. OPAL does resolve the non-println callees of DumpTokenList (e.g. ArrayList.get, KToken.Dump, StringBuilder.*), so the method body is analyzed.
- The miss is systematic across the whole application, not specific to this one call site: in the OPAL boundaries every single System.out/System.err PrintStream call is uncovered — KToken.DumpTokenList lines 96/102/108, KToken.Dump line 86, KonohaDebug.P line 7, KonohaDebug.Indent line 14, KNameSpace.Eval lines 225/230, KNameSpace.Message line 220, KSyntax.InvokeParseFunc line 100, MiniKonoha.DefineIntegerMethod line 529. This rules out the earlier 'only this println / empty-set-by-reflection' hypothesis: the receiver (System.out/System.err) is unresolved program-wide.
- The shared receiver def-site is getstatic of a JVM-bootstrapped library field. System.out / System.err are assigned only inside the JRE: System.registerNatives -> System.initializeSystemClass -> newPrintStream(...) -> native setOut0(PrintStream)/setErr0(PrintStream) (modeled in OPAL reference.conf lines 980-986 and 1227-1256). With the ConfigurationEntryPointsFinder seeded only by the application main (CallGraph.scala:431-446), System's class-initialization / registerNatives bootstrap is never a call-graph root and no application code calls it, so the JRE PrintStream allocation never propagates into setOut0/setErr0.
- Consequently the TypeBasedPointsToSet of the System.out (and System.err) fields stays NoTypes; reading it at each getstatic yields an empty receiver points-to set, so the virtual call to PrintStream.println resolves to zero callees everywhere.
