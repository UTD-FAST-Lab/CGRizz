# WALA #12: `b207_ocalCache$Segment.expand__ocalCache$StrongEntry.getHash`

- member program: `urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8` (njr, same program as representative)
- representative: `b25_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` (group of 24, stratum `b25_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `com.google.common.cache.LocalCache$Segment.copyEntry(Lcom/google/common/cache/LocalCache$ReferenceEntry;Lcom/google/common/cache/LocalCache$ReferenceEntry;)` → `com.google.common.cache.LocalCache$StrongEntry.getKey()`
- pattern_class: `virtual_dispatch_empty_points_to_via_unmodeled_native`
- full report: [unsoundness_report.json](../../../../results_wala_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/WALA/0-CFA/b25_ocalCache%24Segment.copyEntry__ocalCache%24StrongEntry.getKey/unsoundness_report.json) · run dir: [b25_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe](../../../../results_wala_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/WALA/0-CFA/b25_ocalCache%24Segment.copyEntry__ocalCache%24StrongEntry.getKey)

**toolLimitation.reason**

WALA's natives.xml provides stubs for sun.misc.Unsafe primitive getter/setter methods but does not model getObjectVolatile(Object,J)Object or putObjectVolatile. AtomicReferenceArray.get() internally calls getRaw() which calls getObjectVolatile. Because getObjectVolatile has no return-value model, WALA cannot propagate any points-to information through it; the return variable of AtomicReferenceArray.get() has an empty points-to set. When expand() passes this variable as the first argument to copyEntry(), the parameter v1 in copyEntry also carries an empty points-to set. The DispatchOperator.cpa() iterating that empty set never fires the dispatch lambda, so no receiver type is resolved and no callee is added for the invokeinterface getKey() call at PC=1 in copyEntry. This was confirmed by annotation and trace at SSAPropagationCallGraphBuilder.java:1890, inside the DispatchOperator.cpa() empty-receiver detection block (lines 1865-1898), where the dispatching call's receiver points-to set (rhs[0]) is observed to be empty/null and the dispatch lambda never fires.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:814-859",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1865-1898",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1890"
 ],
 "codeSnippet": "// natives.xml: sun.misc.Unsafe stubs list only primitive-typed gets; getObjectVolatile(Object,J)Object is absent\n// SSAPropagationCallGraphBuilder.java:1818-1831 (DispatchOperator.cpa):\ncurrentObjs.foreachExcluding(oldObjs, x -> new CrossProductRec(..., v -> {\n    IClass recv = call.getCallSite().isDispatch() ? v[0].getConcreteType() : null;\n    CGNode target = getTargetForCall(node, call.getCallSite(), recv, v);\n// If currentObjs is empty (no types flow through unmodeled getObjectVolatile), foreachExcluding never fires and no target is resolved."
}
```

**evidence**

- extracted_jar/com/google/common/cache/LocalCache$Segment.class:copyEntry — bytecode offset 1: invokeinterface com/google/common/cache/LocalCache$ReferenceEntry.getKey on parameter aload_1, whose runtime type is StrongEntry
- extracted_jar/com/google/common/cache/LocalCache$Segment.class:expand — bytecode offset 208-221: calls AtomicReferenceArray.get(I) (checkcast to ReferenceEntry) then passes result as first argument to copyEntry; the concrete type at runtime is StrongEntry
- extracted_jar/com/google/common/cache/LocalCache$StrongEntry.class — implements ReferenceEntry and provides concrete getKey() returning the key field
- /opt/jdk8u342-b07/jre/lib/rt.jar:java.util.concurrent.atomic.AtomicReferenceArray.get(I) — delegates to private getRaw(J) which calls sun.misc.Unsafe.getObjectVolatile(Object,J):Object, a native method
- tools/wala/com.ibm.wala.core/src/main/resources/natives.xml:814-859 — sun.misc.Unsafe stubs only cover primitive-typed getters; getObjectVolatile(Object,J)Object and putObjectVolatile(Object,J,Object)V have no stub

## Group member

- edge: `com.google.common.cache.LocalCache$Segment.expand()` → `com.google.common.cache.LocalCache$StrongEntry.getHash()`
- pattern_class: `virtual_dispatch_via_unmodeled_native_container`
- full report: [unsoundness_report.json](../../wala/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/WALA/0-CFA/b207_ocalCache%24Segment.expand__ocalCache%24StrongEntry.getHash/unsoundness_report.json) · run dir: [b207_ocalCache$Segment.expand__ocalCache$StrongEntry.getHash](../../wala/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/WALA/0-CFA/b207_ocalCache%24Segment.expand__ocalCache%24StrongEntry.getHash)

**toolLimitation.reason**

The getHash() call in expand() is an interface dispatch on LocalCache$ReferenceEntry whose receiver is read out of a java.util.concurrent.atomic.AtomicReferenceArray via get(int). WALA 0-CFA has no summary model for AtomicReferenceArray.get/set (backed by native sun.misc.Unsafe.getObjectVolatile/putObjectVolatile, which are also unmodeled in natives.xml). The StrongEntry instance stored into the array via set() is therefore never propagated back through get(), so the points-to set of the getHash() receiver is empty. Confirmed by annotation and trace at SSAPropagationCallGraphBuilder.java:1828: the DispatchOperator.cpa target-resolution loop only fires per concrete instance key in the receiver's points-to set (rhs[0]); with an empty receiver set the foreachExcluding body never executes, so recv = v[0].getConcreteType() and getTargetForCall(...) never run and StrongEntry.getHash() is never added as a callee while analyzing expand().

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1828",
  "com.ibm.wala.core/src/main/resources/natives.xml:1"
 ],
 "codeSnippet": "currentObjs.foreachExcluding(oldObjs, x -> new CrossProductRec(...) { { rec(0,0); } ... }); // recv = v[0].getConcreteType(); target = getTargetForCall(...) -- never runs when the receiver points-to set (from unmodeled AtomicReferenceArray.get) is empty"
}
```

**evidence**

- extracted_jar/com/google/common/cache/LocalCache$Segment.class:expand() PC 194 — invokeinterface com/google/common/cache/LocalCache$ReferenceEntry.getHash()I on a receiver obtained from the segment table (also at PC 89 and PC 135)
- extracted_jar/com/google/common/cache/LocalCache$Segment.class:expand() PC 62-68 — receiver 'e' is loaded via AtomicReferenceArray.get(I):Object then checkcast to LocalCache$ReferenceEntry; the concrete element type (StrongEntry) is only known through the native-backed array
- extracted_jar/com/google/common/cache/LocalCache$EntryFactory$1.class:newEntry() PC 0-11 — the only allocation site of StrongEntry ('new LocalCache$StrongEntry'); reached through the abstract enum dispatch EntryFactory.newEntry(...)
- extracted_jar/com/google/common/cache/LocalCache$Segment.class:put() PC 303/323 — the StrongEntry returned by newEntry(...) is stored into the AtomicReferenceArray table via AtomicReferenceArray.set(I,Object)V; expand() later reads it back with get(I)
- StrongEntry implements ReferenceEntry and provides the concrete getHash(); it is the dynamic target observed at runtime
