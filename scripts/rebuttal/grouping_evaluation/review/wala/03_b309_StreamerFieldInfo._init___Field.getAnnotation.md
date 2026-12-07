# WALA #3: `b309_StreamerFieldInfo.<init>__Field.getAnnotation`

- member program: `urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8` (njr, cross-program)
- representative: `b11_Excluder.excludeField__Field.getModifiers` (group of 53, stratum `b11_Excluder.excludeField__Field.getModifiers`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `org.jczh.appliedxml.Excluder.excludeField(java.lang.reflect.Field, boolean)` → `java.lang.reflect.Field.getModifiers()`
- pattern_class: `reflection_unmodeled_native_factory`
- full report: [unsoundness_report.json](../../../../results_wala_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b11_Excluder.excludeField__Field.getModifiers/unsoundness_report.json) · run dir: [b11_Excluder.excludeField__Field.getModifiers](../../../../results_wala_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b11_Excluder.excludeField__Field.getModifiers)

**toolLimitation.reason**

The Field objects passed to excludeField come from Class.getDeclaredFields(), which bottoms out in the native method getDeclaredFields0. WALA's synthetic native model file (natives.xml) supplies a Field-allocating summary only for Class.getFields()/getField0(), NOT for getDeclaredFields/getDeclaredFields0. With no model, the unanalyzable native call returns an array containing no java.lang.reflect.Field InstanceKey, so under 0-CFA the receiver `field` in excludeField has an empty points-to set. The dropped edge manifests in SSAPropagationCallGraphBuilder.DispatchOperator.cpa (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java, confirmed by annotation logging at line 1833): with the receiver's points-to set empty, currentObjs.foreachExcluding (line 1847) iterates over no instances, so getTargetForCall (line 1860) is never invoked and no target is resolved at the invokevirtual Field.getModifiers() site, omitting the edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:236-243 (Class.getFields modeled, allocates Ljava/lang/reflect/Field)",
  "com.ibm.wala.core/src/main/resources/natives.xml:137-268 (java.lang.Class model block: no getDeclaredFields/getDeclaredFields0 entry)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:159-185 (findOrCreateSyntheticMethod: uses XML summary via findSummary, else generates a NoOp summary that allocates nothing)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1833 (DispatchOperator.cpa: confirmed dropped-edge site \u2014 annotation log fires here; empty receiver points-to set makes foreachExcluding iterate nothing so getTargetForCall is never invoked at the Field.getModifiers() call site)"
 ],
 "codeSnippet": "<method name=\"getFields\" descriptor=\"()[Ljava/lang/reflect/Field;\"> <new def=\"y\" class=\"Ljava/lang/reflect/Field\" /> ... </method>  <!-- getDeclaredFields/getDeclaredFields0 have no such Field-allocating model, so getDeclaredFields() yields no Field InstanceKey -->"
}
```

**evidence**

- programs/.../src/org/jczh/appliedxml/Excluder.java:77 — call site `(modifiers & field.getModifiers()) != 0`; invokevirtual on the `Field` parameter (bytecode PC 21, `invokevirtual java/lang/reflect/Field.getModifiers:()I`).
- programs/.../src/org/jczh/appliedxml/Excluder.java:72 — `field` is the formal parameter of excludeField; its receiver points-to set is the only source for dispatch at the getModifiers call site.
- programs/.../src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:275 — `Field[] fields = raw.getDeclaredFields();` is where the Field objects originate; they flow into checkFieldSerialialbe (line 279/280) and then into Excluder.excludeField.
- JDK java.lang.Class.getDeclaredFields() -> privateGetDeclaredFields(boolean) -> `private native Field[] getDeclaredFields0(boolean)`: the actual Field instances are allocated inside the native method getDeclaredFields0, which WALA cannot analyze.

## Group member

- edge: `hep.io.root.output.StreamerFieldInfo.<init>(hep.io.root.output.StreamerClassInfo, java.lang.reflect.Field)` → `java.lang.reflect.Field.getAnnotation(java.lang.Class)`
- pattern_class: `reflection_unmodeled_object_source`
- full report: [unsoundness_report.json](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b309_StreamerFieldInfo.%3Cinit%3E__Field.getAnnotation/unsoundness_report.json) · run dir: [b309_StreamerFieldInfo.<init>__Field.getAnnotation](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b309_StreamerFieldInfo.%3Cinit%3E__Field.getAnnotation)

**toolLimitation.reason**

The receiver 'f' at the call site is a java.lang.reflect.Field produced upstream by Class.getDeclaredFields(). WALA's reflection support (the DelegatingSSAContextInterpreter chain built in ReflectionContextInterpreter.createReflectionContextInterpreter) only models Class.forName, Class.newInstance, Constructor.newInstance, Method.invoke, and Class.get{Constructor,Method,Field}-for-invocation. It has NO model for Class.getDeclaredFields()/getFields() that would synthesize concrete java.lang.reflect.Field instance keys. Consequently, under 0-CFA the points-to set of 'f' is empty. This was CONFIRMED by annotation and trace: in SSAPropagationCallGraphBuilder.DispatchOperator.cpa (SSAPropagationCallGraphBuilder.java:1828 in the annotated tool), virtual dispatch is driven by the receiver dimension rhs[0]; the instrumentation fires exactly when call.getCallSite().isDispatch() && rhs[0].getValue() is null/empty for this caller and call site. With an empty receiver points-to set, the currentObjs.foreachExcluding cross-product callback never runs, getTargetForCall is never invoked, and no call-graph edge to Field.getAnnotation is added — even though the caller constructor itself is reachable.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1828",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ReflectionContextInterpreter.java:115"
 ],
 "codeSnippet": "IntIterator receiverIter = receiverVals.intIterator();\nwhile (receiverIter.hasNext()) { // empty for 'f' (no Field instanceKey ever created)\n  final int rcvr = receiverIter.next();\n  keys[0] = system.getInstanceKey(rcvr);\n  CGNode target = getTargetForCall(node, call.getCallSite(), keys[0].getConcreteType(), keys); // never reached -> no edge to Field.getAnnotation"
}
```

**evidence**

- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerFieldInfo.java:28 — constructor StreamerFieldInfo(StreamerClassInfo c, Field f) receives the java.lang.reflect.Field 'f' as a parameter (never allocated inside the analyzed program).
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerFieldInfo.java:35 — Title titleAnnotation = f.getAnnotation(Title.class); the missed invokevirtual on receiver 'f' (java.lang.reflect.Field), PC 64.
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerClassInfo.java:50 — the Field instances originate from javaClass.getDeclaredFields() (Class.getDeclaredFields reflection call).
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerClassInfo.java:53 — new StreamerFieldInfo(this, f) passes each reflectively-obtained Field into the caller constructor.
- JDK8 rt.jar — java.lang.reflect.Field.getAnnotation(Class) is a concrete override of AccessibleObject.getAnnotation; it is NOT excluded by WALA's default scope (only sun/*, jdk/*, com/sun/* are), so the target method exists in the class hierarchy but is never reached because no Field receiver object is ever created by the analysis.
