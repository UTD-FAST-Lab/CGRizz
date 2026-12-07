# WALA #9: `b119_ConfigFile.write__JAXBContextImpl.createMarshaller`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, same program as representative)
- representative: `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setParents` (group of 25, stratum `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setPar`)
- draft verdict: strict **different**, realm **different** Same
- note: JAXB service-provider reflection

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

- edge: `com.my.config.ConfigFile.write(com.my.config.Config)` → `com.sun.xml.internal.bind.v2.runtime.JAXBContextImpl.createMarshaller()`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../wala/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/WALA/0-CFA/b119_ConfigFile.write__JAXBContextImpl.createMarshaller/unsoundness_report.json) · run dir: [b119_ConfigFile.write__JAXBContextImpl.createMarshaller](../../wala/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/WALA/0-CFA/b119_ConfigFile.write__JAXBContextImpl.createMarshaller)

**toolLimitation.reason**

The receiver of the ABSTRACT method javax.xml.bind.JAXBContext.createMarshaller() at ConfigFile.write:23 (PC 52) has no concrete InstanceKey under 0-CFA. The only concrete JAXBContext subtype (JAXBContextImpl) is created deep inside JAXBContext.newInstance -> ContextFinder via reflective safeLoadClass/Class.forName + Method.invoke, where the provider class name originates from a service-provider resource / default provider string rather than a compile-time constant. WALA's ClassFactoryContextSelector.getCalleeTarget only synthesizes a concrete PointType/JavaTypeContext for Class.forName/loadClass when the name argument is a string constant (symbolTable.isStringConstant(use)) or a ConstantKey string; for the non-constant provider name it returns null, so no JAXBContextImpl allocation is ever modeled. This fall-through null-return path is confirmed by annotation/trace at ClassFactoryContextSelector.java:130 (the '[UNSOUNDNESS] reflection_indirect_instantiation' site reached after both the isStringConstant gate at line 98 and the ConstantKey-string gate fail), just before the method returns null without synthesizing a JavaTypeContext. Because createMarshaller() is abstract (no bytecode body) it cannot be resolved by class-hierarchy fallback, and 0-CFA has no points-to element of any JAXBContext subtype flowing into the abstract receiver, so the virtual dispatch resolves to zero targets and the JAXBContextImpl.createMarshaller edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassFactoryContextSelector.java:98",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassFactoryContextSelector.java:130"
 ],
 "codeSnippet": "int use = getUseOfStringParameter(invokeInstructions[0]);\nif (symbolTable.isStringConstant(use)) {\n  ... return new JavaTypeContext(new PointType(klass));\n}\n... return null; // non-constant provider name -> no JAXBContextImpl instance modeled, abstract createMarshaller() receiver stays empty"
}
```

**evidence**

- programs/njr/url9e7e48285f_.../src/com/my/config/ConfigFile.java:22 — JAXBContext jaxb = JAXBContext.newInstance(clazz): the JAXBContext receiver is produced by the JAXB provider-lookup abstraction, not by a direct 'new' of any concrete subtype.
- programs/njr/url9e7e48285f_.../src/com/my/config/ConfigFile.java:23 — Marshaller marshaller = jaxb.createMarshaller(): virtual invoke on the ABSTRACT type javax.xml.bind.JAXBContext, whose createMarshaller() is declared ABSTRACT; the dynamic receiver is the concrete provider com.sun.xml.internal.bind.v2.runtime.JAXBContextImpl (extends JAXBRIContext).
- JDK rt.jar javax/xml/bind/JAXBContext.class — 'public abstract Marshaller createMarshaller()' has no body; a concrete subtype instance is required for any target to exist.
- JDK rt.jar javax/xml/bind/ContextFinder.newInstance(...) — the concrete provider is loaded by name via safeLoadClass()/Class.forName() and instantiated via Class.getMethod('createContext',...)+Method.invoke(); the provider class name comes from META-INF/services / a default provider string (com.sun.xml.internal.bind.v2.ContextFactory), NOT a compile-time string constant at the forName call site.
- Trace: com.my.main.Main.main → Main.createConfigs → com.my.config.ConfigFile.write — confirms the caller is reachable and the JAXB call site is exercised at runtime, producing a JAXBContextImpl receiver dynamically.
