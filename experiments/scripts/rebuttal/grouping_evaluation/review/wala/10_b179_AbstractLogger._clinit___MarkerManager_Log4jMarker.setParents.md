# WALA #10: `b179_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setParents`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, same program as representative)
- representative: `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setParents` (group of 25, stratum `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setPar`)
- draft verdict: strict **same**, realm **same**
- note: ConcurrentHashMap Unsafe object accessors

## Representative

- edge: `org.apache.logging.log4j.spi.AbstractLogger.<clinit>()V` → `org.apache.logging.log4j.MarkerManager$Log4jMarker.setParents([Lorg/apache/logging/log4j/Marker;)Lorg/apache/logging/log4j/Marker;`
- pattern_class: `virtual_dispatch_receiver_laundered_through_unmodeled_native_heap`
- full report: [unsoundness_report.json](../../../../results_wala_njr/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/WALA/0-CFA/b0_AbstractLogger.%3Cclinit%3E__MarkerManager%24Log4jMarker.setParents/unsoundness_report.json) · run dir: [b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setPar](../../../../results_wala_njr/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/WALA/0-CFA/b0_AbstractLogger.%3Cclinit%3E__MarkerManager%24Log4jMarker.setParents)

**toolLimitation.reason**

While analyzing the caller chain (AbstractLogger.<clinit> -> MarkerManager.getMarker -> ConcurrentHashMap.get/putVal), the concrete Log4jMarker instance is laundered through java.util.concurrent.ConcurrentHashMap, whose JDK8 implementation stores and loads bucket references exclusively via sun.misc.Unsafe object-reference accessors: putObjectVolatile / compareAndSwapObject on the store side and getObjectVolatile on the load side. WALA's native model (natives.xml) provides a summary for Unsafe ONLY for primitive accessors (getInt/putLong/getByte/...); it has NO summary for the Object-typed accessors getObjectVolatile, putObjectVolatile, or compareAndSwapObject. These are real native methods with no IR, so WALA generates no SSA statements that copy the stored reference to the load result. Consequently the Log4jMarker instance key written into the map never propagates back out of ConcurrentHashMap.get(), so the value returned by MarkerManager.getMarker(String) carries an empty points-to set at AbstractLogger.<clinit>. In 0-CFA, an interface/virtual call (invokeinterface Marker.setParents at PC=77) is resolved lazily by a DispatchOperator side-effect keyed on the receiver's points-to set: with no concrete InstanceKey ever reaching that receiver, no target is created and the edge to MarkerManager$Log4jMarker.setParents is never added. This was confirmed by annotation and trace at SSAPropagationCallGraphBuilder.java line 1230 (the dispatch side-effect block at lines 1225-1250 in dispatchCall): the instrumentation observed that for the invokeinterface Marker.setParents site the receiver's points-to set (findOrCreatePointsToSet on the receiver PointerKey) was null/empty, so the DispatchOperator newSideEffect never fired for any concrete override and the call-graph edge to MarkerManager$Log4jMarker.setParents was omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:814-859",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:159-189",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1225-1250"
 ],
 "codeSnippet": "// natives.xml Unsafe block (lines 814-859): only primitive accessors modeled, e.g.\n<method name=\"getInt\" descriptor=\"(Ljava/lang/Object;J)I\" />\n// ...no getObjectVolatile/putObjectVolatile/compareAndSwapObject for Object refs.\n// BypassMethodTargetSelector.findOrCreateSyntheticMethod: summ = findSummary(m); if (summ == null) { syntheticMethods.put(m, null); return null; } // unmodeled native -> no body, no return flow\n// SSAPropagationCallGraphBuilder: DispatchOperator side-effect on receiver pk; fires only when an InstanceKey reaches the receiver -> empty pts-to => no setParents target."
}
```

**evidence**

- url9e7e48285f...MainJ8.jar!org/apache/logging/log4j/spi/AbstractLogger.class:<clinit> PC=77 — invokeinterface org/apache/logging/log4j/Marker.setParents([Lorg/apache/logging/log4j/Marker;) on a receiver typed as the INTERFACE Marker (declared static type is the abstract interface, not the concrete Log4jMarker).
- url9e7e48285f...MainJ8.jar!org/apache/logging/log4j/spi/AbstractLogger.class:<clinit> PC=10 — the receiver is produced by invokestatic MarkerManager.getMarker(String):Marker (the ENTRY/EXIT/THROWING/CATCHING markers, e.g. PC=8 ldc "ENTRY" then getMarker).
- url9e7e48285f...MainJ8.jar!org/apache/logging/log4j/MarkerManager.class:getMarker(String) PC=4 — new MarkerManager$Log4jMarker is allocated, then PC=12 invokeinterface ConcurrentMap.putIfAbsent stores it into the static field MARKERS:ConcurrentMap.
- url9e7e48285f...MainJ8.jar!org/apache/logging/log4j/MarkerManager.class:getMarker(String) PC=22..30 — the returned reference is read back out of the map via invokeinterface ConcurrentMap.get(Object), checkcast Marker, areturn; i.e. the concrete object flows OUT of getMarker only through the heap (the ConcurrentHashMap), never directly from the allocation site.
- jre/lib/rt.jar!java/util/concurrent/ConcurrentHashMap.class:get / tabAt PC=14 — bucket read uses sun.misc.Unsafe.getObjectVolatile(Object,long):Object (a native method); casTabAt uses Unsafe.compareAndSwapObject(...) and setTabAt uses Unsafe.putObjectVolatile(...). The Log4jMarker reference is written and read back exclusively through these native Unsafe object accessors.
- url9e7e48285f...MainJ8.jar!org/apache/logging/log4j/MarkerManager$Log4jMarker.class — provides setParents(Marker...), the concrete override of Marker.setParents that is missed.

## Group member

- edge: `org.apache.logging.log4j.spi.AbstractLogger.<clinit>()` → `org.apache.logging.log4j.MarkerManager$Log4jMarker.setParents(org.apache.logging.log4j.Marker[])`
- pattern_class: `virtual_dispatch_lost_through_container`
- full report: [unsoundness_report.json](../../wala/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/WALA/0-CFA/b179_AbstractLogger.%3Cclinit%3E__MarkerManager%24Log4jMarker.setParents/unsoundness_report.json) · run dir: [b179_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setP](../../wala/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/WALA/0-CFA/b179_AbstractLogger.%3Cclinit%3E__MarkerManager%24Log4jMarker.setParents)

**toolLimitation.reason**

The setParents receiver is the return of MarkerManager.getMarker, which yields the object only after storing a Log4jMarker into a ConcurrentHashMap (putIfAbsent) and reading it back (get). ConcurrentHashMap moves references through its Node[] table using sun.misc.Unsafe.getObjectVolatile / compareAndSwapObject / putOrderedObject. WALA's native summary file models only primitive-typed Unsafe accessors (getInt/putLong/etc.) and has no summary for the reference-typed accessors, so object flow through the map is severed. Under makeZeroCFABuilder (ZeroXInstanceKeys.NONE) no container/collection abstraction compensates for this. As a result the getMarker return value — and therefore the setParents receiver — has an empty points-to set. Annotation confirmed the failure at SSAPropagationCallGraphBuilder.java:1874, inside the DispatchOperator.cpa side-effect (lines 1858-1881): the dispatch operator fires for the invokeinterface but resolves no target because the receiver's points-to set is empty, so no concrete instance key ever reaches the invoke and no target is added. With an empty receiver set the Marker.setParents → Log4jMarker.setParents edge is omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:814-859",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/impl/Util.java:381",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1874"
 ],
 "codeSnippet": "<class name=\"Unsafe\" allocatable=\"true\"> ... <method name=\"getInt\" descriptor=\"(Ljava/lang/Object;J)I\" /> ... <method name=\"putLong\" descriptor=\"(JJ)V\" /> </class>  // only primitive accessors modeled; getObjectVolatile/compareAndSwapObject/putOrderedObject (used by ConcurrentHashMap) have no summary, so references stored via the map never flow to reads"
}
```

**evidence**

- org/apache/logging/log4j/spi/AbstractLogger.class <clinit> PC 23 — invokeinterface org/apache/logging/log4j/Marker.setParents([Lorg/apache/logging/log4j/Marker;)Lorg/apache/logging/log4j/Marker; on an interface-typed receiver (Marker) whose runtime type is MarkerManager$Log4jMarker
- org/apache/logging/log4j/spi/AbstractLogger.class <clinit> PC 8-10 — receiver is the return value of MarkerManager.getMarker("ENTRY") which is typed as the Marker interface
- org/apache/logging/log4j/MarkerManager.class getMarker(String) PC 4-9 — new MarkerManager$Log4jMarker is allocated and passed to ConcurrentMap.putIfAbsent(key, value)
- org/apache/logging/log4j/MarkerManager.class getMarker(String) PC 18-30 — the returned Marker is obtained via ConcurrentMap.get(key) then checkcast Marker; the concrete Log4jMarker allocation only flows out through the map's internal storage
- org/apache/logging/log4j/MarkerManager.class <clinit> PC 0-7 — MARKERS field is a java.util.concurrent.ConcurrentHashMap whose internal Node[] table is read/written via sun.misc.Unsafe reference accessors
- org/apache/logging/log4j/MarkerManager$Log4jMarker.class — sole concrete implementor of Marker.setParents in the program
