# OPAL #25: `b46_GlobalDimensionBasedDynamicCase.constraints__$Proxy2.constraints`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.get` (group of 25, stratum `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.ge`)
- draft verdict: strict **different**, realm **different** Same
- note: annotation dynamic proxy from Method.getAnnotation, not native AtomicReferenceArray.get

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

- edge: `net.madz.test.stochastic.core.impl.GlobalDimensionBasedDynamicCase.constraints()` → `com.sun.proxy.$Proxy2.constraints()`
- pattern_class: `dynamic_proxy_annotation_invocation`
- full report: [unsoundness_report.json](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b46_GlobalDimensionBasedDynamicCase.constraints__%24Proxy2.constraints/unsoundness_report.json) · run dir: [b46_GlobalDimensionBasedDynamicCase.constraints__$Proxy2.con](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b46_GlobalDimensionBasedDynamicCase.constraints__%24Proxy2.constraints)

**toolLimitation.reason**

OPAL's 0-CFA points-to call graph resolves the interface call `testCase.constraints()` (INVOKEINTERFACE at PC 4) by iterating the points-to/instantiated-types set of the receiver variable and resolving the method for each concrete type (CallGraphAnalysis.doHandleVirtualCall -> typeIterator.foreachType). The receiver object originates from `java.lang.reflect.Method.getAnnotation(Class)`, for which OPAL has no points-to model: it never synthesizes an allocation of the JDK-generated `com.sun.proxy.$Proxy2` type that implements the `DynamicCase` annotation interface. Consequently the receiver's type set contains no concrete runtime type, `foreachType` never invokes its body for the proxy, and `$Proxy2.constraints()` is never added as a callee. The `!isPrecise` branch only flags the site as incomplete (addIncompleteCallSite) and emits no edge. The reflection reference config models only `Proxy.defineClass0` (returning a Class) and explicitly notes (TamiFlexKey.scala:130) that annotation-accessor methods such as getAnnotations are not handled, so no proxy instance is ever created. This root cause was confirmed by annotation and trace instrumentation of `doHandleVirtualCall` in CallGraphAnalysis.scala (probe at line 163, within the method spanning lines 132-196): during analysis of the caller the reflective `Method.getAnnotation`/`getDeclaredAnnotation` call is observed, after which the receiver's points-to set for the subsequent `testCase.constraints()` interface call contains no `com.sun.proxy.$Proxy2` type, so `foreachType` never dispatches to `$Proxy2.constraints()` and no edge is emitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:132-196 (doHandleVirtualCall; confirmed by annotation+trace at line 163)",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:459-473",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/TamiFlexKey.scala:130"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType =>\n  val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor)\n  handleCall(...)\n}  // receiver points-to set is empty (getAnnotation unmodeled -> no $Proxy2 type), so body never runs for the proxy"
}
```

**evidence**

- src/net/madz/test/stochastic/core/impl/DynamicDemo.java:24 — `DynamicCase dynamicCase = m.getAnnotation(DynamicCase.class);` obtains the annotation instance, which the JVM materializes at runtime as a dynamically generated proxy `com.sun.proxy.$Proxy2` implementing the `DynamicCase` annotation interface.
- src/net/madz/test/stochastic/core/impl/DynamicDemo.java:26 — the proxy is wrapped: `new GlobalDimensionBasedDynamicCase(dynamicCase)`, flowing the $Proxy2 object into the constructor parameter.
- src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:18,20-22 — final field `testCase` of static type `DynamicCase` (annotation interface) is assigned the proxy object in the constructor.
- src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:45-47 — `public Constraint[] constraints() { return testCase.constraints(); }`: PC 4 is an INVOKEINTERFACE on the `DynamicCase` annotation interface whose receiver (`testCase`) holds the $Proxy2 instance; at runtime this dispatches to `$Proxy2.constraints()` which forwards to `sun.reflect.annotation.AnnotationInvocationHandler.invoke()`.
- src/net/madz/test/stochastic/utilities/annotations/DynamicCase.java:13,24 — `@interface DynamicCase` declares `Constraint[] constraints() default {}`; being a RUNTIME-retention annotation, its concrete runtime implementation is always a JDK `java.lang.reflect.Proxy` subclass, never a source-level class.
