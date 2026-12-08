# OPAL #5: `b325_OCPLinkManager.<init>__Class.getSimpleName`

- member program: `url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8` (njr, cross-program)
- representative: `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` (group of 103, stratum `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`)
- draft verdict: strict **different**, realm **same**
- note: Iterator.next over EnumSet; unmodeled JDK collection contents (unsure)

## Representative

- edge: `net.xeoh.plugins.base.impl.classpath.locator.locations.JARClasspathLocation.listToplevelClassNamesForURI(Ljava/net/URI;)` → `java.util.jar.JarFile.entries()`
- pattern_class: `virtual_dispatch_empty_points_to`
- full report: [unsoundness_report.json](../../../../results_opal_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries/unsoundness_report.json) · run dir: [b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi](../../../../results_opal_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries)

**toolLimitation.reason**

OPAL's ConfiguredMethodsPointsToAnalysis handles body-empty JDK methods by creating a fake allocation of the declared return type, but guards this with filterNonInstantiableTypes=true and a canBeInstantiated check that rejects any type whose class file is abstract or an interface. URL.openConnection() is body-empty and its declared return type is the abstract class java.net.URLConnection. Because canBeInstantiated(URLConnection) returns false (the class file is marked abstract), no type is added to the points-to set of the return variable. This empty set cascades: the cast to JarURLConnection preserves the empty set; the virtual dispatch on connection (empty set) resolves no callee for getJarFile(); getJarFile() is therefore never marked reachable; and because getJarFile() is never analyzed, no type is contributed to jarFile's points-to set either. When CallGraphAnalysis.handleVirtualCall processes the jarFile.entries() site, it calls typeIterator.foreachType on an empty points-to set, the loop body never executes, and no edge is added for JarFile.entries(). CONFIRMED: instrumentation added to the handleVirtualCall method in CallGraphAnalysis.scala fired the 'virtual_dispatch_empty_points_to' marker for this exact call site. The confirmed code site is the foreachType loop at CallGraphAnalysis.scala:157 — because the receiver's points-to set is empty, the loop body never executes, resolvedAnyType remains false (with cbsTargets also empty), and the no-edge condition detected by the trace probe at CallGraphAnalysis.scala:185 holds, so no callee edge for JarFile.entries() is ever added.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:86-101",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:159-165",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:234-235",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156-186 (CONFIRMED via annotation: handleVirtualCall foreachType loop at line 157 iterates zero times on the empty points-to set; no-edge condition observed by the trace probe at line 185)"
 ],
 "codeSnippet": "// ConfiguredMethodsPointsToAnalysis.scala:234-235 \u2014 filter that drops abstract return types:\nif (!filterNonInstantiableTypes || canBeInstantiated(theInstantiatedType))\n    state.includeSharedPointsToSet(...)\n// canBeInstantiated (lines 159-165): returns false when cf.isAbstract || cf.isInterfaceDeclaration\n// CallGraphAnalysis.scala:156 \u2014 virtual dispatch with empty PTS produces no edge:\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... }"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/locations/JARClasspathLocation.java:217-218 — connection is obtained by casting the return of new URI(...).toURL().openConnection() to JarURLConnection; URL.openConnection() is a body-empty JDK method whose declared return type is the abstract class java.net.URLConnection
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/locations/JARClasspathLocation.java:219 — jarFile is assigned from connection.getJarFile(); since OPAL's ConfiguredMethodsPointsToAnalysis models URL.openConnection() by attempting to create a fake allocation of its return type (URLConnection) but the canBeInstantiated check rejects abstract URLConnection, the points-to set of connection is empty; therefore the virtual dispatch on connection produces no callee for getJarFile(), which is never added as reachable
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/locations/JARClasspathLocation.java:221 — jarFile.entries() is a virtual call at PC 55 (line 221); with getJarFile() never reachable, nothing contributes any type to jarFile's points-to set; OPAL's foreachType iterates over zero types and adds no callee edge, producing the observed boundary

## Group member

- edge: `com.telsis.jocp.OCPLinkManager.<init>(java.util.Properties, int)` → `java.lang.Class.getSimpleName()`
- pattern_class: `virtual_dispatch_on_unmodeled_library_collection_element`
- full report: [unsoundness_report.json](../../opal/runs/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/OPAL/0-CFA/b325_OCPLinkManager.%3Cinit%3E__Class.getSimpleName/unsoundness_report.json) · run dir: [b325_OCPLinkManager.<init>__Class.getSimpleName](../../opal/runs/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/OPAL/0-CFA/b325_OCPLinkManager.%3Cinit%3E__Class.getSimpleName)

**toolLimitation.reason**

The virtual call Class.getSimpleName() at PC 302 is resolved by iterating the receiver's points-to type set. The receiver comes from getImplementation(), which is only dispatched if its own receiver `type` has a non-empty points-to set. `type` is the return value of java.util.Iterator.next() over an EnumSet obtained from EnumSet.allOf(...). OPAL's TypeBasedPointsTo (0-CFA) does not model the contents of JDK collections: it computes the points-to set of a FunctionCall return value only from the return values of RESOLVED callees, and there is no configured/native model that makes Iterator.next() return the enum constants. Consequently Iterator.next() yields an empty points-to set, `type` has no concrete types, getImplementation() is never dispatched, its returned Class object never enters the points-to graph, and the getSimpleName call site sees an empty receiver type set. Confirmed by annotation and trace: in CallGraphAnalysis.handleVirtualCall the typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) loop (body ending at CallGraphAnalysis.scala:174) never executes for this call site because actualTypes is empty (resolvedTargetTypeCount == 0), so no target type is resolved and the edge is omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:174",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:195",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:705"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... } // empty actualTypes => no target: actualTypes come from targets.collect { case t => currentPointsTo(t) } over RESOLVED callees only, and Iterator.next()/EnumSet have no model, so the receiver type set is empty"
}
```

**evidence**

- src/com/telsis/jocp/OCPLinkManager.java:425-426 — EnumSet<LegacyOCPMessageTypes> typeSet = EnumSet.allOf(LegacyOCPMessageTypes.class); the receiver chain originates from a JDK collection
- src/com/telsis/jocp/OCPLinkManager.java:428 — for (LegacyOCPMessageTypes type : typeSet) desugars to Iterator.next() (bytecode PC 257: invokeinterface java/util/Iterator.next()Ljava/lang/Object;, checkcast LegacyOCPMessageTypes)
- src/com/telsis/jocp/OCPLinkManager.java:431 — type.getImplementation().getSimpleName(); receiver of getSimpleName (PC 302) is the return of getImplementation (PC 299), whose receiver `type` is the unmodeled Iterator.next() result
- src/com/telsis/jocp/LegacyOCPMessageTypes.java:375-377 — getImplementation() returns the Class<? extends LegacyOCPMessage> field, which is only dispatched if `type` has a non-empty points-to set
- src/com/telsis/jocp/LegacyOCPMessageTypes.java:40,47,54 — enum constants store class literals (Heartbeat.class, etc.) into the `implementation` field; these Class objects are the true runtime receivers of getSimpleName
