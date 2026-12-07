# WALA #13: `b224_ocalCache$Segment.expand__ocalCache$StrongEntry.getNext`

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

- edge: `com.google.common.cache.LocalCache$Segment.expand()` → `com.google.common.cache.LocalCache$StrongEntry.getNext()`
- pattern_class: `virtual_dispatch_broken_by_unmodeled_native_container`
- full report: [unsoundness_report.json](../../wala/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/WALA/0-CFA/b224_ocalCache%24Segment.expand__ocalCache%24StrongEntry.getNext/unsoundness_report.json) · run dir: [b224_ocalCache$Segment.expand__ocalCache$StrongEntry.getNext](../../wala/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/WALA/0-CFA/b224_ocalCache%24Segment.expand__ocalCache%24StrongEntry.getNext)

**toolLimitation.reason**

The receiver of the getNext() interface call at expand() PC 254 comes exclusively from AtomicReferenceArray.get(). In the JDK, AtomicReferenceArray stores/loads elements through the native reference accessors sun.misc.Unsafe.putObjectVolatile / getObjectVolatile rather than through normal array aastore/aaload. WALA's native-method summaries (natives.xml) model only the primitive Unsafe accessors (getInt/putInt/getLong/... on (Object,J)); it provides NO model for the reference-typed accessors getObject/getObjectVolatile/putObject/putObjectVolatile/compareAndSwapObject. With no summary, the native call returns no instance key, so the StrongEntry allocated in EntryFactory$1.newEntry() never propagates through the AtomicReferenceArray into local v12. When SSAPropagationCallGraphBuilder's DispatchOperator evaluates the invokeinterface getNext() while analyzing expand(), the receiver points-to set is empty, so it iterates over zero receivers and adds no callee — leaving the edge expand()->StrongEntry.getNext() out of the 0-CFA call graph. CONFIRMED via annotation and trace: instrumentation added to the empty-receiver dispatch check in DispatchOperator.cpa (SSAPropagationCallGraphBuilder.java lines 1858-1885, confirmation print at line 1878) fired for caller com.google.common.cache.LocalCache$Segment.expand() with an empty receiver points-to set at the getNext() dispatch site, verifying that the missed edge originates at this code site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:814-859",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1858-1885 (confirmed root-cause site: empty receiver points-to set in DispatchOperator.cpa, confirmation print at line 1878)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1971-1990"
 ],
 "codeSnippet": "receiverVals = rhs[0].getValue();\nif (receiverVals == null) {\n  // right-hand-side (receiver points-to set) is empty -> no dispatch targets added\n  return NOT_CHANGED;\n}  // natives.xml models Unsafe.putInt/getInt(Object,J) but has NO getObject/putObject(Volatile) model, so nothing flows out of AtomicReferenceArray.get()"
}
```

**evidence**

- programs/njr/.../extracted_jar/com/google/common/cache/LocalCache$Segment.class : expand() PC 254 — invokeinterface com/google/common/cache/LocalCache$ReferenceEntry.getNext()Lcom/google/common/cache/LocalCache$ReferenceEntry; ; receiver (local v12) is declared as the interface type ReferenceEntry, so the concrete target is resolved only through the receiver's points-to set.
- programs/njr/.../extracted_jar/com/google/common/cache/LocalCache$Segment.class : expand() PC 65/206 — invokevirtual java/util/concurrent/atomic/AtomicReferenceArray.get(I)Ljava/lang/Object; followed by checkcast to LocalCache$ReferenceEntry; this AtomicReferenceArray.get is the only source of the receiver objects seen by getNext().
- programs/njr/.../extracted_jar/com/google/common/cache/LocalCache$Segment.class : expand() PC 110/178/237 — invokevirtual AtomicReferenceArray.set(ILjava/lang/Object;)V is how the rehashed StrongEntry objects are stored back into the new table before they are re-read by get().
- programs/njr/.../extracted_jar/com/google/common/cache/LocalCache$StrongEntry.class — StrongEntry implements ReferenceEntry directly and defines public ReferenceEntry getNext(); it is the concrete dispatch target observed dynamically.
- programs/njr/.../extracted_jar/com/google/common/cache/LocalCache$EntryFactory$1.class : newEntry() PC 0 — new com/google/common/cache/LocalCache$StrongEntry; the sole allocation site of StrongEntry, whose instances flow into the segment table and hence into expand()'s receiver.
- /opt/jdk8u342-b07 jre : java/util/concurrent/atomic/AtomicReferenceArray.set(int,E) -> sun.misc.Unsafe.putObjectVolatile(Object,J,Object) and get(int)->getRaw(long)->sun.misc.Unsafe.getObjectVolatile(Object,J) — the store and load of entry objects are performed by NATIVE Unsafe reference accessors, not by aastore/aaload on the backing Object[].
