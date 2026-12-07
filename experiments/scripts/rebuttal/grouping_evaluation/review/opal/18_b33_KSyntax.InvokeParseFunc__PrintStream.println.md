# OPAL #18: `b33_KSyntax.InvokeParseFunc__PrintStream.println`

- member program: `url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8` (njr, cross-program)
- representative: `b191_ogLog.error__PrintStream.println` (group of 59, stratum `b191_ogLog.error__PrintStream.println`)
- draft verdict: strict **same**, realm **same**
- note: System.err empty; JVM bootstrap chain not driven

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

- edge: `org.KonohaScript.KSyntax.InvokeParseFunc(org.KonohaScript.UntypedNode, java.util.ArrayList, int, int, int)` → `java.io.PrintStream.println(java.lang.String)`
- pattern_class: `virtual_dispatch_on_jvm_bootstrapped_static_field`
- full report: [unsoundness_report.json](../../opal/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/OPAL/0-CFA/b33_KSyntax.InvokeParseFunc__PrintStream.println/unsoundness_report.json) · run dir: [b33_KSyntax.InvokeParseFunc__PrintStream.println](../../opal/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/OPAL/0-CFA/b33_KSyntax.InvokeParseFunc__PrintStream.println)

**toolLimitation.reason**

In the type-based 0-CFA points-to call graph, the targets of the invokevirtual at PC 25 are produced only by typeIterator.foreachType over the points-to set of the receiver variable, which is the value read from the static field System.err. System.err is never written by visible application bytecode; it is populated only by the JVM bootstrap chain System.<clinit>/registerNatives -> initializeSystemClass -> newPrintStream(...) -> setErr0(PrintStream). OPAL does provide a configured model mapping setErr0's parameter into field System.err (reference.conf:1242-1256) and registerNatives->initializeSystemClass (reference.conf:979-986), but from the Konoha.main entrypoint this bootstrap chain is not soundly reachable/propagated: newPrintStream's returned PrintStream allocation is not tracked into a non-empty points-to set, so the points-to set of System.err stays empty (NoTypes). With an empty receiver points-to set, foreachType iterates zero types, handleCall is never invoked, and no PrintStream.println edge is created. The call is simply dropped because the SA tool models the virtual call target purely from receiver types it has observed flowing to the static field. This was confirmed by annotation at CallGraphAnalysis.scala:174 (the end of the typeIterator.foreachType closure in CallGraphAnalysis.handleVirtualCall): the instrumented iteration counter recorded zero handled types for this call site, firing the [UNSOUNDNESS] marker and verifying that no PrintStream.println edge is emitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:174",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1242"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... handleCall(...) }\n// foreachType: typesProperty.forNewestNTypes(numTypes){ tpe => if (isPossibleType(use,tpe)) handleType(tpe) }\n// receiver = GetStatic System.err; its TypeBasedPointsToSet is empty (NoTypes) because the native bootstrap write via setErr0 is not reachable/propagated -> zero iterations -> edge omitted"
}
```

**evidence**

- programs/njr/.../src/org/KonohaScript/KSyntax.java:100 — System.err.println("invoking.." + ParseMethod); the receiver of the virtual call is the value read from the static field java.lang.System.err (a PrintStream).
- KSyntax.class bytecode InvokeParseFunc PC 0: getstatic java/lang/System.err:Ljava/io/PrintStream; — receiver def-site is a GetStatic of System.err.
- KSyntax.class bytecode InvokeParseFunc PC 25: invokevirtual java/io/PrintStream.println:(Ljava/lang/String;)V — the missed virtual call; its target set is driven solely by the points-to set of the System.err receiver.
- JDK java.lang.System: field 'err' is 'public static final PrintStream' assigned only by the native method setErr0 (via System.setErr0 / initializeSystemClass during VM bootstrap), never by a putstatic in analyzable application bytecode reachable from Konoha.main.
