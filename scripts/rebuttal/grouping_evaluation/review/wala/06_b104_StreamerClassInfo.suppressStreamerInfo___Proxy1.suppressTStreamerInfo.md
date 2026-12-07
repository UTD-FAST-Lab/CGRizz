# WALA #6: `b104_StreamerClassInfo.suppressStreamerInfo__$Proxy1.suppressTStreamerInfo`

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

- edge: `hep.io.root.output.StreamerClassInfo.suppressStreamerInfo()` → `com.sun.proxy.$Proxy1.suppressTStreamerInfo()`
- pattern_class: `dynamic_proxy_annotation_invocation`
- full report: [unsoundness_report.json](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b104_StreamerClassInfo.suppressStreamerInfo__%24Proxy1.suppressTStreamerInfo/unsoundness_report.json) · run dir: [b104_StreamerClassInfo.suppressStreamerInfo__$Proxy1.suppres](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b104_StreamerClassInfo.suppressStreamerInfo__%24Proxy1.suppressTStreamerInfo)

**toolLimitation.reason**

The receiver `classDef` at the invokeinterface site has type ClassDef, an annotation interface whose only runtime instance is a com.sun.proxy.$Proxy1 object created by java.lang.reflect.Proxy.newProxyInstance inside Class.getAnnotation()/sun.reflect.annotation.AnnotationParser. WALA does not model Proxy.newProxyInstance or annotation-proxy synthesis, so no InstanceKey for a ClassDef implementor is ever allocated. While analyzing the caller, WALA's 0-CFA DispatchOperator resolves the interface call by iterating over the receiver's points-to set; that set is empty, so getTargetForCall is never invoked and no $Proxy1.suppressTStreamerInfo() edge is added. 0-CFA is a pure points-to dispatch (not CHA), so an empty receiver set yields zero targets at the site. Confirmed by annotation/trace at com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1250, where the interface-dispatch side effect (DispatchOperator, lines 1235-1260) is registered for this call site with an empty receiver points-to set, so no target edge to $Proxy1.suppressTStreamerInfo() is ever produced.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1250",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1235",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1257"
 ],
 "codeSnippet": "IntSet currentObjs = rhs[rhsIndex].getValue(); ... if (call.getCallSite().isDispatch()) { recv = v[0].getConcreteType(); } CGNode target = getTargetForCall(node, call.getCallSite(), recv, v); // empty receiver points-to set (no modeled $Proxy1 alloc) => body never runs => no target"
}
```

**evidence**

- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerClassInfo.java:20 — field `classDef` declared with static type of the annotation interface ClassDef (private final ClassDef classDef)
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerClassInfo.java:31 — classDef initialized reflectively: (ClassDef) c.getAnnotation(ClassDef.class); at runtime this returns a dynamic proxy instance com.sun.proxy.$Proxy1 synthesized by java.lang.reflect.Proxy.newProxyInstance
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerClassInfo.java:88 — call site (PC 15): classDef.suppressTStreamerInfo() is an invokeinterface on ClassDef; at runtime it dispatches to $Proxy1.suppressTStreamerInfo() which delegates to sun.reflect.annotation.AnnotationInvocationHandler.invoke()
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/annotations/ClassDef.java:13-33 — ClassDef is a @Retention(RUNTIME) @interface (annotation type). Annotations are backed by JDK-generated dynamic proxy classes at runtime; there is no statically-declared concrete implementor of ClassDef in the program
