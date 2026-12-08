# OPAL #24: `b401_AbsScriptEngine.executeScript__$Proxy5.value`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.get` (group of 25, stratum `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.ge`)
- draft verdict: strict **different**, realm **different** Same
- note: annotation dynamic proxy value(), not native AtomicReferenceArray.get

## Representative

- edge: `com.google.common.cache.LocalCache$Segment.get(Ljava/lang/Object;I)Ljava/lang/Object;` → `com.google.common.cache.LocalCache$StrongValueReference.get()Ljava/lang/Object;`
- pattern_class: `virtual_dispatch_through_opaque_native_return`
- full report: [unsoundness_report.json](../../../../results_opal_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b36_ocalCache%24Segment.get__ocalCache%24StrongValueReference.get/unsoundness_report.json) · run dir: [b36_ocalCache$Segment.get__ocalCache$StrongValueReference.ge](../../../../results_opal_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b36_ocalCache%24Segment.get__ocalCache%24StrongValueReference.get)

**toolLimitation.reason**

OPAL's TypeBasedPointsTo (0-CFA) cannot determine which concrete types flow through the return value of AtomicReferenceArray.get(int), a JDK native method loaded without a body. The analysis therefore assigns an empty points-to set to the variable 'e' (the ReferenceEntry retrieved from the segment table), so the receiver of the subsequent getValueReference() call also has an empty points-to set, and the receiver of ValueReference.get() at PC 49 contains no types. Because no concrete type is ever associated with the ValueReference receiver, OPAL emits no callee for that interface dispatch. This was confirmed by annotation and trace: the missed edge manifests in CallGraphAnalysis.scala at line 187, inside the handleVirtualCall path where the guard '!isPrecise && resolvedTypeCount == 0 && cbsTargets.isEmpty' (line 181) holds — the non-precise interface dispatch resolves zero target types because the receiver's points-to set is empty, so no callee is added for the call site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:187",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/ReachableMethodAnalysis.scala:63",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:195",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:183"
 ],
 "codeSnippet": "if (method.body.isEmpty)\n    return processMethodWithoutBody(callersEOptP);  // no pts analysis for native method\n// ...in AbstractPointsToAnalysis, return pts of call:\ntargets.collect { case target if ... => currentPointsTo(defSiteObject, target, filter) }\n// currentPointsTo for AtomicReferenceArray.get() returns emptyPointsToSet (NoTypes)"
}
```

**evidence**

- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8.jar:com/google/common/cache/LocalCache$Segment.class — method get(Object,int) at PC 44: invokeinterface LocalCache$ReferenceEntry.getValueReference() followed at PC 49 by invokeinterface LocalCache$ValueReference.get()
- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8.jar:com/google/common/cache/LocalCache$Segment.class — method getFirst(int): calls AtomicReferenceArray.get(int) (a JDK native method) and casts result to LocalCache$ReferenceEntry; this is the only source of ReferenceEntry values consumed by getEntry() and getLiveEntry()
- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8.jar:com/google/common/cache/LocalCache$StrongEntry.class — getValueReference() returns field valueReference:LocalCache$ValueReference, which is set to a new StrongValueReference via setValueReference()
- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8.jar:com/google/common/cache/LocalCache$Strength$1.class — referenceValue() creates new StrongValueReference (weight==1) or new WeightedStrongValueReference (weight>1) and calls setValueReference() on an entry
- programs/njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/src/com/strategy/havannah/logic/BddCacheHavannah.java:71 — cache.put() triggers the StrongValueReference allocation path; cache.getIfPresent() is the path leading to Segment.get()

## Group member

- edge: `net.madz.test.stochastic.core.AbsScriptEngine.executeScript(net.madz.test.stochastic.core.TestContext, java.lang.annotation.Annotation)` → `com.sun.proxy.$Proxy5.value()`
- pattern_class: `dynamic_proxy_annotation_member_dispatch`
- full report: [unsoundness_report.json](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b401_AbsScriptEngine.executeScript__%24Proxy5.value/unsoundness_report.json) · run dir: [b401_AbsScriptEngine.executeScript__$Proxy5.value](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b401_AbsScriptEngine.executeScript__%24Proxy5.value)

**toolLimitation.reason**

Under TypeBasedPointsToCallGraphKey (0-CFA), OPAL resolves the interface call `processor.value()` by querying the points-to set of the receiver variable and intersecting it with the receiver's declared type Processor (CallGraphAnalysis.doHandleVirtualCall: `typeIterator.foreachType(call.receiver.asVar, actualTypes, ...)`). The receiver flows from `annotationType().getAnnotation(Processor.class)`, a JDK method OPAL does not model, so no concrete type is added to its points-to set. Crucially, OPAL has no model for java.lang.reflect.Proxy.newProxyInstance / annotation-proxy creation: reference.conf only models `java/lang/reflect/Proxy.defineClass0` as returning a generic java.lang.Class, and never creates an instance of the generated proxy class, never records that the proxy implements the Processor interface, and never routes invokeinterface calls on a proxy through InvocationHandler.invoke (here sun.reflect.annotation.AnnotationInvocationHandler). Consequently the receiver's points-to set is empty of any com.sun.proxy.$Proxy5 type, foreachType yields no target, and the edge to $Proxy5.value() is omitted. The `!isPrecise` fallback only emits an unknownLibraryCall / marks the site incomplete; it never materializes a concrete edge to the runtime-generated proxy class. CONFIRMED via annotation and trace check: the edge is lost in the `!isPrecise` fallback block of CallGraphAnalysis.doHandleVirtualCall (CallGraphAnalysis.scala:180-227), where the instrumented `[UNSOUNDNESS]` probe at line 193 fires for this call site because resolvedConcreteTargets == 0 for the interface call, proving no concrete type (and hence no com.sun.proxy.$Proxy5) ever entered actualTypes and no edge to $Proxy5.value() was materialized.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:180-195 (confirmed: the `!isPrecise` fallback where the missed edge is lost; the instrumented `[UNSOUNDNESS]` site is at line 193)",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152-172",
  "OPAL/tac/src/main/resources/reference.conf:1163-1182",
  "OPAL/tac/src/main/scala/org/opalj/tac/cg/TypeBasedPointsToCallGraphKey.scala:38-53"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType =>\n  val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor)\n  handleCall(..., possibleTgtType, pc, tgtR, calleesAndCallers)\n} // no proxy type ever enters actualTypes: Proxy.newProxyInstance / getAnnotation are unmodeled (reference.conf only maps Proxy.defineClass0 -> java.lang.Class)"
}
```

**evidence**

- src/net/madz/test/stochastic/core/AbsScriptEngine.java:29 — `script.annotationType().getAnnotation(Processor.class)` obtains the @Processor annotation; at runtime the JVM returns a JDK dynamic proxy (sun.reflect.annotation.AnnotationInvocationHandler wrapped in com.sun.proxy.$Proxy5) that implements the Processor interface
- src/net/madz/test/stochastic/core/AbsScriptEngine.java:34-35 — `processor.value()` is compiled to `invokeinterface net/madz/test/stochastic/utilities/annotations/Processor.value` (PC 73); the receiver is the proxy instance, so the real runtime target is com.sun.proxy.$Proxy5.value()
- src/net/madz/test/stochastic/utilities/annotations/Processor.java:12-14 — @Processor is a RUNTIME-retained annotation declaring `Class<? extends AbsScriptEngine<?>> value();`, the member method invoked through the proxy
- The concrete type com.sun.proxy.$Proxy5 is synthesized by java.lang.reflect.Proxy.newProxyInstance at runtime and is never allocated by any `new` instruction in the analyzed bytecode, so no allocation site for it exists for the points-to analysis to observe
