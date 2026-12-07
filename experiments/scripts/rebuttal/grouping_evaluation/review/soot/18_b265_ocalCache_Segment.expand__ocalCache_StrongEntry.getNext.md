# SOOT #18: `b265_ocalCache$Segment.expand__ocalCache$StrongEntry.getNext`

- member program: `urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8` (njr, cross-program)
- representative: `b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey` (group of 25, stratum `b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey`)
- draft verdict: strict **same**, realm **same**
- note: entry via AtomicReferenceArray; Unsafe putOrderedObject/getObjectVolatile unmodeled

## Representative

- edge: `com.google.common.cache.LocalCache$Segment.getEntry(java.lang.Object, int)` → `com.google.common.cache.LocalCache$StrongEntry.getKey()`
- pattern_class: `virtual_dispatch_empty_points_to_from_unmodeled_native`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b60_ocalCache%24Segment.getEntry__ocalCache%24StrongEntry.getKey/unsoundness_report.json) · run dir: [b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b60_ocalCache%24Segment.getEntry__ocalCache%24StrongEntry.getKey)

**toolLimitation.reason**

SPARK's native method simulator for sun.misc.Unsafe (SunMiscUnsafeNative) handles only allocateInstance() and routes all other Unsafe methods, including getObjectVolatile(), to defaultMethod() which performs no modeling — it neither creates an allocation node nor connects a return-value edge. Because AtomicReferenceArray.get() internally calls getObjectVolatile() to retrieve stored objects, the return node of AtomicReferenceArray.get() has an empty points-to set in SPARK's PAG. The receiver local variable at the getKey() invokeinterface in getEntry() is derived from that empty return value, so SPARK's on-fly call graph builder never calls addType() for that receiver, and no virtual edge to StrongEntry.getKey() is ever created. This was confirmed by annotation and trace inspection at soot.jimple.toolkits.callgraph.OnFlyCallGraphBuilder.findReceivers (OnFlyCallGraphBuilder.java:867): the instrumentation fired at exactly this InstanceInvokeExpr-receiver processing site, where the receiver is transitively defined by the unmodeled AtomicReferenceArray.get()/getObjectVolatile() return value and the virtual edge to the concrete callee is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:867",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/SunMiscUnsafeNative.java:37-50",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45-50",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/util/NativeMethodDriver.java:78-127"
 ],
 "codeSnippet": "if (subSignature.equals(\"java.lang.Object allocateInstance(java.lang.Class)\")) {\n  sun_misc_Unsafe_allocateInstance(method, thisVar, returnVar, params);\n  return;\n}\n{ defaultMethod(method, thisVar, returnVar, params); return; }  // getObjectVolatile falls here \u2014 no return-value modeling"
}
```

**evidence**

- jar:url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8.jar!com/google/common/cache/LocalCache$Segment.class — getEntry() at bytecode offset 24: invokeinterface com/google/common/cache/LocalCache$ReferenceEntry.getKey:()Ljava/lang/Object; receiver loaded from local var 3 (result of getFirst())
- jar:url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8.jar!com/google/common/cache/LocalCache$Segment.class — getFirst() at bytecode offset 14: invokevirtual AtomicReferenceArray.get(int), result cast via checkcast to ReferenceEntry; receiver var's points-to set depends on the return value of AtomicReferenceArray.get()
- jar:url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8.jar!java/util/concurrent/atomic/AtomicReferenceArray.class — get(int) delegates to private getRaw(long) which calls sun.misc.Unsafe.getObjectVolatile(Object, long) — a native method returning Object
- jar:url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8.jar!com/google/common/cache/LocalCache$EntryFactory$1.class — newEntry() allocates new StrongEntry and returns it as ReferenceEntry; StrongEntry instances are placed into the AtomicReferenceArray table field of Segment
- jar:url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8.jar!com/google/common/cache/LocalCache$StrongEntry.class — getKey() is a concrete override of the interface method ReferenceEntry.getKey()

## Group member

- edge: `com.google.common.cache.LocalCache$Segment.expand()` → `com.google.common.cache.LocalCache$StrongEntry.getNext()`
- pattern_class: `virtual_dispatch_empty_points_to_via_unmodeled_native_container`
- full report: [unsoundness_report.json](../../soot/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b265_ocalCache%24Segment.expand__ocalCache%24StrongEntry.getNext/unsoundness_report.json) · run dir: [b265_ocalCache$Segment.expand__ocalCache$StrongEntry.getNext](../../soot/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b265_ocalCache%24Segment.expand__ocalCache%24StrongEntry.getNext)

**toolLimitation.reason**

SPARK is a points-to-driven (on-the-fly) call graph builder: a virtual/interface call target is only created for the concrete types that appear in the receiver's points-to set, via OnFlyCallGraphBuilder.addType -> VirtualCalls.resolve. In expand() the receiver of getNext() is loaded from the segment's AtomicReferenceArray table. The StrongEntry object is stored into and retrieved from that array exclusively through sun.misc.Unsafe.putOrderedObject / getObjectVolatile (the JDK AtomicReferenceArray implementation). Soot's native model SunMiscUnsafeNative only simulates allocateInstance; putOrderedObject/putObjectVolatile/getObjectVolatile/compareAndSwapObject fall through to NativeMethodClass.defaultMethod, which has 'No side effects'. Consequently the StrongEntry allocation is never propagated through the array, the points-to set of the getNext() receiver is empty, addType is never invoked with type StrongEntry, and SPARK omits the edge. Because SPARK trusts the (empty) points-to result and does not fall back to CHA/declared-type dispatch for unresolved receivers, no target is added at the site. This is confirmed by annotation at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:856, the interface-invoke resolution site where the empty points-to set of the AtomicReferenceArray-loaded receiver leaves the getNext() call unresolved and addType(...,StrongEntry) never fires.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/SunMiscUnsafeNative.java:42",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:856"
 ],
 "codeSnippet": "if (subSignature.equals(\"java.lang.Object allocateInstance(java.lang.Class)\")) { ... } else { defaultMethod(...); return; } // putOrderedObject/getObjectVolatile => defaultMethod => 'No side effects', so the stored StrongEntry is never propagated to the array load; the getNext() receiver stays empty and addType(...,StrongEntry) never fires"
}
```

**evidence**

- extracted_jar/com/google/common/cache/LocalCache$Segment.class — expand() PC 80: invokeinterface com/google/common/cache/LocalCache$ReferenceEntry.getNext()Lcom/google/common/cache/LocalCache$ReferenceEntry; — the call site is dispatched on the interface type ReferenceEntry, receiver local #7
- extracted_jar/com/google/common/cache/LocalCache$Segment.class — expand() PC 62-71: the receiver #7 is produced by AtomicReferenceArray.get(I)Ljava/lang/Object; followed by checkcast com/google/common/cache/LocalCache$ReferenceEntry (field 'table' of type java.util.concurrent.atomic.AtomicReferenceArray)
- extracted_jar/com/google/common/cache/LocalCache$StrongEntry.class — class StrongEntry implements ReferenceEntry; getNext() returns the 'next' field; this is the concrete dynamic target observed at runtime
- extracted_jar/com/google/common/cache/LocalCache$EntryFactory$1.class — newEntry(...) PC 0: new com/google/common/cache/LocalCache$StrongEntry — the only allocation site of StrongEntry; the created object is stored into the segment table (AtomicReferenceArray)
- JDK java.util.concurrent.atomic.AtomicReferenceArray — set(int,E) stores via sun.misc.Unsafe.putOrderedObject and get(int)/getRaw(long) loads via sun.misc.Unsafe.getObjectVolatile; the StrongEntry reference flows store->load exclusively through these native Unsafe methods, never through a Jimple array/field store SPARK can track
