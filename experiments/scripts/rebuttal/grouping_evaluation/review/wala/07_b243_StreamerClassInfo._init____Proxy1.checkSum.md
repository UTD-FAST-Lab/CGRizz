# WALA #7: `b243_StreamerClassInfo.<init>__$Proxy1.checkSum`

- member program: `urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8` (njr, cross-program)
- representative: `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` (group of 26, stratum `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`)
- draft verdict: strict **different**, realm **different**
- note: annotation dynamic proxy

## Representative

- edge: `net.xeoh.plugins.base.impl.spawning.Spawner.processOtherPluginLoadedAnnotation(Lnet/xeoh/plugins/base/Plugin;)` → `java.util.ArrayList.iterator()`
- pattern_class: `virtual_dispatch_on_field_of_value_retrieved_via_native_jdk_internal`
- full report: [unsoundness_report.json](../../../../results_wala_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/WALA/0-CFA/b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator/unsoundness_report.json) · run dir: [b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i](../../../../results_wala_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/WALA/0-CFA/b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator)

**toolLimitation.reason**

WALA 0-CFA has no model for the native method sun.misc.Unsafe.getObjectVolatile(Object, long). This method is called by the JDK-internal static helper ConcurrentHashMap.tabAt(), which reads ConcurrentHashMap$Node entries from the internal hash table array using unsafe memory access. When ConcurrentHashMap.get() is analyzed, the call to tabAt() → Unsafe.getObjectVolatile() encounters a native method for which WALA's SSACache.findOrCreateIR() returns null (line 55: if m.isNative() return null). With no IR, no return constraint is generated for getObjectVolatile(). As a result, the ConcurrentHashMap$Node returned by tabAt() has empty pts, Node.val has empty pts, and ConcurrentHashMap.get() returns empty pts. Back in getMetaInformationFor(), the checkcast to PluginMetaInformation filters an already-empty set, so pmi has empty pts. With empty pts for pmi, the GetFieldOperator on pmi.pluginLoadedInformation never fires, leaving the List variable also empty. The DispatchOperator for invokeinterface List.iterator() at PC=53 then finds no receiver objects and records zero callees, missing the edge to ArrayList.iterator(). This was confirmed by annotation and trace at SSAPropagationCallGraphBuilder.java:1855-1872 (the dispatch branch taken when the receiver position has an empty points-to set; the [UNSOUNDNESS] marker fires at line 1866), which records zero callees for this call site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ssa/SSACache.java:55-57",
  "tools/wala/com.ibm.wala.core/src/main/resources/natives.xml:814-859",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1855-1872"
 ],
 "codeSnippet": "// SSACache.java:55 \u2014 native methods produce no IR and therefore no return constraints\nif (m.isAbstract() || m.isNative()) {\n  return null;  // Unsafe.getObjectVolatile is native: no IR, no return pts propagated\n}"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/spawning/Spawner.java:162 — for-each over pmi.pluginLoadedInformation calls invokeinterface List.iterator() at PC=53; receiver is obtained via getfield on pmi
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/registry/PluginMetaInformation.java:99 — field pluginLoadedInformation declared as List<PluginLoadedInformation> and initialized to new ArrayList<PluginLoadedInformation>() in the constructor
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/registry/PluginRegistry.java:52 — pluginMetaInformation field declared as Map<Plugin, PluginMetaInformation>, initialized to new ConcurrentHashMap<>() in the constructor
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/registry/PluginRegistry.java:81 — getMetaInformationFor() returns this.pluginMetaInformation.get(plugin) via invokeinterface Map.get(), which dispatches to ConcurrentHashMap.get() at runtime
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/spawning/Spawner.java:159-160 — pmi is the return value of getPluginRegistry().getMetaInformationFor(plugin) at PC=43; its pts must be non-empty for the getfield at PC=50 and the invokeinterface at PC=53 to be resolved

## Group member

- edge: `hep.io.root.output.StreamerClassInfo.<init>(java.lang.Class)` → `com.sun.proxy.$Proxy1.checkSum()`
- pattern_class: `dynamic_proxy_annotation_invocation`
- full report: [unsoundness_report.json](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b243_StreamerClassInfo.%3Cinit%3E__%24Proxy1.checkSum/unsoundness_report.json) · run dir: [b243_StreamerClassInfo.<init>__$Proxy1.checkSum](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b243_StreamerClassInfo.%3Cinit%3E__%24Proxy1.checkSum)

**toolLimitation.reason**

While analyzing the caller StreamerClassInfo.<init>, WALA processes the interface invoke classDef.checkSum() by registering a DispatchOperator side-effect keyed on the receiver's points-to set (SSAPropagationCallGraphBuilder.java:1271-1274, at the site instrumented and confirmed at line 1261). The receiver value comes from Class.getAnnotation(...), which internally allocates the annotation object through java.lang.reflect.Proxy.newProxyInstance. WALA's reflection layer (ReflectionContextInterpreter) only wires interpreters for Class.forName/newInstance, Method.invoke, getMethod, getClass and clone; it has no model for Class.getAnnotation nor for Proxy.newProxyInstance, and no natives.xml summary allocates a proxy instance. Consequently no instance key for the synthetic com.sun.proxy.$Proxy1 type is ever created or propagated into the receiver's points-to set. The DispatchOperator therefore never fires for a proxy target, and the interface call resolves to no concrete callee, so the edge to $Proxy1.checkSum() is omitted. Annotation-based tracing at SSAPropagationCallGraphBuilder.java:1261 confirmed this call site: it emits the [UNSOUNDNESS] marker for the dynamic_proxy_annotation_invocation pattern precisely when the interface invoke on the annotation type is visited and no proxy instance key is available to the ensuing DispatchOperator.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ReflectionContextInterpreter.java:34-137",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1261",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1271-1274"
 ],
 "codeSnippet": "DispatchOperator dispatchOperator = getBuilder().new DispatchOperator(instruction, node, invariantParameters, uniqueCatch, params); system.newSideEffect(dispatchOperator, pks.toArray(new PointerKey[0])); // fires only when an instance key flows into the receiver PTS; no Proxy.newProxyInstance/getAnnotation model ever creates a $Proxy1 key"
}
```

**evidence**

- programs/njr/.../src/hep/io/root/output/StreamerClassInfo.java:31 — classDef = (ClassDef) c.getAnnotation(ClassDef.class); the annotation object is obtained reflectively via Class.getAnnotation
- programs/njr/.../src/hep/io/root/output/StreamerClassInfo.java:33 — checkSum = classDef.checkSum(); an interface invocation on the ClassDef annotation object, which at runtime is a JDK dynamic proxy com.sun.proxy.$Proxy1
- programs/njr/.../src/hep/io/root/output/annotations/ClassDef.java:15 — ClassDef is a @Retention(RUNTIME) @interface (annotation interface); its members (checkSum()) are implemented at runtime by a synthetic proxy generated by sun.reflect.annotation.AnnotationParser via java.lang.reflect.Proxy.newProxyInstance
- JDK sun.reflect.annotation.AnnotationParser.annotationForMap → Proxy.newProxyInstance produces com.sun.proxy.$Proxy1 implementing ClassDef; the checkSum() call dispatches to AnnotationInvocationHandler and appears in the dynamic call graph as $Proxy1.checkSum
