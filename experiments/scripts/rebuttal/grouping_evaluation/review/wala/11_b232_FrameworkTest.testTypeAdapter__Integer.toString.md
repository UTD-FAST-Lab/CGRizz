# WALA #11: `b232_FrameworkTest.testTypeAdapter__Integer.toString`

- member program: `fitjava-1.1` (xcorpus, cross-program)
- representative: `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setParents` (group of 25, stratum `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setPar`)
- draft verdict: strict **different**, realm **different** Same
- note: reflective Field.set store not modeled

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

- edge: `fit.FrameworkTest.testTypeAdapter()V` → `java.lang.Integer.toString()Ljava/lang/String;`
- pattern_class: `reflection_field_store_untracked_receiver`
- full report: [unsoundness_report.json](../../wala/runs/fitjava-1.1/WALA/0-CFA/b232_FrameworkTest.testTypeAdapter__Integer.toString/unsoundness_report.json) · run dir: [b232_FrameworkTest.testTypeAdapter__Integer.toString](../../wala/runs/fitjava-1.1/WALA/0-CFA/b232_FrameworkTest.testTypeAdapter__Integer.toString)

**toolLimitation.reason**

The receiver of Integer.toString() at PC 86 is obtained by reading TestFixture.sampleInteger (getfield at PC 83). WALA's 0-CFA propagates instance keys into a field's points-to set only from statically-modeled putfield stores; the only write to sampleInteger is the reflective java.lang.reflect.Field.set inside TypeAdapter.set, and WALA has no model for Field.set/Field.get in its reflection package. As a result the sampleInteger field's points-to set is empty, so the GetFieldOperator produces an empty points-to set for the receiver v-node. With an empty receiver set the virtual-call DispatchOperator never fires (handleAllReceivers iterates over an empty receiverVals), so no target class is ever selected and Integer.toString() is never added to the call graph. Confirmed by annotation and trace at SSAPropagationCallGraphBuilder.java:1246, the virtual dispatch of this reflectively-stored-field receiver is reached but the DispatchOperator side effect installed immediately below in the visitInvoke handler never fires because the receiver v-node's points-to set is empty.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1246",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:935",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1007",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1877",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ReflectionContextInterpreter.java"
 ],
 "codeSnippet": "// visitGet: receiver's pts = field's pts, empty because only Field.set (unmodeled) wrote it\nsystem.newSideEffect(getBuilder().new GetFieldOperator(f, system.findOrCreatePointsToSet(def)), refKey);\n// DispatchOperator: no receiver -> no target\nreceiverVals = rhs[0].getValue(); // empty -> handleAllReceivers never adds Integer.toString"
}
```

**evidence**

- fitjava-1.1-sources/source/imp/java/src/fit/FrameworkTest.java:25 — 'f.sampleInteger.toString()' dispatches Integer.toString() on the value read from the TestFixture.sampleInteger field (bytecode PC 83 getfield sampleInteger:Ljava/lang/Integer;, PC 86 invokevirtual Integer.toString()).
- fitjava-1.1-sources/source/imp/java/src/fit/FrameworkTest.java:123-127 — inner class TestFixture declares 'public Integer sampleInteger;', which is never assigned by any normal putfield in the program.
- fitjava-1.1-sources/source/imp/java/src/fit/FrameworkTest.java:24 — the field is populated at runtime by 'a.set(a.parse("54321"))', i.e. through the TypeAdapter, not by a direct field store.
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:79-81 — TypeAdapter.set(Object) writes the value with 'field.set(target, value)', a reflective java.lang.reflect.Field.set store into sampleInteger.
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:139-143 — ClassIntegerAdapter.parse() creates the concrete object with 'new Integer(Integer.parseInt(s))'; this Integer instance is the receiver of the missed toString() call but reaches the field only via reflective Field.set.
