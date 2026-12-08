# SOOT #19: `b85_ocalCache$Segment.enqueueNotification__ocalCache$StrongEntry.getHash`

- member program: `urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8` (njr, cross-program)
- representative: `b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey` (group of 25, stratum `b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey`)
- draft verdict: strict **same**, realm **same**
- note: entry read via AtomicReferenceArray; Unsafe getObjectVolatile/putObjectVolatile unmodeled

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

- edge: `com.google.common.cache.LocalCache$Segment.enqueueNotification(com.google.common.cache.LocalCache$ReferenceEntry, com.google.common.cache.RemovalCause)` → `com.google.common.cache.LocalCache$StrongEntry.getHash()`
- pattern_class: `virtual_dispatch_broken_by_unmodeled_native_container`
- full report: [unsoundness_report.json](../../soot/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b85_ocalCache%24Segment.enqueueNotification__ocalCache%24StrongEntry.getHash/unsoundness_report.json) · run dir: [b85_ocalCache$Segment.enqueueNotification__ocalCache$StrongE](../../soot/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b85_ocalCache%24Segment.enqueueNotification__ocalCache%24StrongEntry.getHash)

**toolLimitation.reason**

The receiver of the getHash() interface call flows out of the segment's AtomicReferenceArray 'table'. AtomicReferenceArray.get/set do not use plain array load/store; they read and write the backing element through sun.misc.Unsafe.getObjectVolatile/putObjectVolatile (native). SPARK's native-method model class SunMiscUnsafeNative only simulates 'allocateInstance'; every other Unsafe method (including getObjectVolatile and putObjectVolatile) falls through to NativeMethodClass.defaultMethod, which is explicitly a no-op ('Currently, it does nothing'). As a result, StrongEntry objects written via putObjectVolatile never propagate to the value returned by getObjectVolatile, so the receiver parameter of enqueueNotification has no StrongEntry in its points-to set. Being points-to driven, SPARK then resolves zero concrete targets for the invokeinterface ReferenceEntry.getHash() and omits the enqueueNotification -> StrongEntry.getHash edge. Confirmed by annotation/trace: soot.jimple.spark.builder.MethodNodeFactory.handleStmt (MethodNodeFactory.java:155) is the site where SPARK processes the atomic-container read/write statement whose value flows through the unmodeled Unsafe getObjectVolatile/putObjectVolatile, leaving the retrieved receiver with an empty points-to set so the interface call to the concrete implementor is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:155",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/SunMiscUnsafeNative.java:42",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/util/NativeMethodDriver.java:126"
 ],
 "codeSnippet": "if (subSignature.equals(\"java.lang.Object allocateInstance(java.lang.Class)\")) { sun_misc_Unsafe_allocateInstance(...); return; } { defaultMethod(method, thisVar, returnVar, params); return; }  // getObjectVolatile/putObjectVolatile => defaultMethod, which 'does nothing'"
}
```

**evidence**

- programs/njr/.../com/google/common/cache/LocalCache$Segment.class — enqueueNotification(ReferenceEntry,RemovalCause), PC 8: invokeinterface com.google.common.cache.LocalCache$ReferenceEntry.getHash()I on the interface-typed parameter (receiver). The only concrete implementor of ReferenceEntry present is LocalCache$StrongEntry.
- programs/njr/.../com/google/common/cache/LocalCache$StrongEntry.class — 'class LocalCache$StrongEntry implements LocalCache$ReferenceEntry' with 'public int getHash()' returning the final int hash field; this is the concrete target observed dynamically.
- programs/njr/.../com/google/common/cache/LocalCache$EntryFactory$1.class — newEntry allocates 'new LocalCache$StrongEntry' (PC 0). This is where the StrongEntry objects that reach enqueueNotification originate.
- programs/njr/.../com/google/common/cache/LocalCache$Segment.class — clear() (the trace predecessor) iterates the segment 'table' field (java.util.concurrent.atomic.AtomicReferenceArray) via AtomicReferenceArray.get(I) and passes each returned entry to enqueueNotification(ReferenceEntry,RemovalCause) (PC 58). The receiver therefore comes out of the AtomicReferenceArray.
- JDK 1.8 java.util.concurrent.atomic.AtomicReferenceArray.getRaw(long) — reads the stored element via sun.misc.Unsafe.getObjectVolatile(array, offset); set(int,E)/getAndSetObject etc. write it via sun.misc.Unsafe.putObjectVolatile. The StrongEntry store and load both pass through these native Unsafe methods rather than normal aaload/aastore.
