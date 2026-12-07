# WALA #8: `b90_XmlWriter.isEmpty__String.length`

- member program: `url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8` (njr, cross-program)
- representative: `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` (group of 26, stratum `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`)
- draft verdict: strict **different**, realm **different**
- note: annotation proxies / reflective field names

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

- edge: `org.jczh.appliedxml.XmlWriter.isEmpty(java.lang.String)` → `java.lang.String.length()`
- pattern_class: `virtual_dispatch_empty_receiver_points_to`
- full report: [unsoundness_report.json](../../wala/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b90_XmlWriter.isEmpty__String.length/unsoundness_report.json) · run dir: [b90_XmlWriter.isEmpty__String.length](../../wala/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b90_XmlWriter.isEmpty__String.length)

**toolLimitation.reason**

In WALA 0-CFA the edge for the invokevirtual value.length() is only created when the receiver pointer variable ('value', the String parameter of isEmpty) has a non-empty points-to set. The Strings that flow into isEmpty originate from JDK annotation dynamic proxies (attributeAnnotation.name()/.prefix()) and reflective field-name resolution, none of which WALA models with a concrete InstanceKey. Consequently the receiver's points-to set stays empty, the DispatchOperator never enters handleAllReceivers, getTargetForCall is never invoked, and no edge isEmpty -> String.length is recorded — even though the receiver type String is exact and unambiguous. isEmpty itself is still reachable, so only the outgoing JDK edge is dropped. Confirmed by annotation/trace: in SSAPropagationCallGraphBuilder.java (the DispatchOperator.cpa handling), the instrumented guard 'call.getCallSite().isDispatch() && (rhs[0].getValue() == null || rhs[0].getValue().isEmpty())' fires for caller isEmpty(String) at the value.length() dispatch site (diagnostic emitted at SSAPropagationCallGraphBuilder.java:1868), proving the receiver's points-to set is empty and the target-resolution callback is skipped so no edge is added.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1868"
 ],
 "codeSnippet": "receiverVals = rhs[0].getValue(); ... IntIterator receiverIter = receiverVals.intIterator(); while (receiverIter.hasNext()) { ... CGNode target = getTargetForCall(node, call.getCallSite(), keys[0].getConcreteType(), keys); } // empty receiver set => loop body never runs => no edge added"
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/XmlWriter.java:517 — invokevirtual value.length() on the String formal parameter 'value' of isEmpty(String)
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/XmlWriter.java:182,235,375 — isEmpty(prefix/name) call sites; the argument Strings become the points-to source of 'value'
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:74 — name = context.getFieldNamingStrategy().translateName(field) (reflection-derived String)
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:78-120 — name/prefix assigned from attributeAnnotation.name()/.prefix() etc., i.e. Strings returned by JDK annotation dynamic proxies that WALA 0-CFA does not allocate
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/XmlWriter.java:515-520 — isEmpty body: the only virtual call whose receiver is the un-allocated String parameter
