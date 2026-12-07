# OPAL #3: `b31_Spawner.callInitMethods__Object.getClass`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, same program as representative)
- representative: `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` (group of 103, stratum `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`)
- draft verdict: strict **different**, realm **different** Same
- note: Class.newInstance on unresolvable plugin Class; empty receiver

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

- edge: `net.xeoh.plugins.base.impl.spawning.Spawner.callInitMethods(net.xeoh.plugins.base.Plugin, java.lang.reflect.Method[])` → `java.lang.Object.getClass()`
- pattern_class: `virtual_dispatch_on_reflectively_allocated_receiver`
- full report: [unsoundness_report.json](../../opal/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b31_Spawner.callInitMethods__Object.getClass/unsoundness_report.json) · run dir: [b31_Spawner.callInitMethods__Object.getClass](../../opal/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b31_Spawner.callInitMethods__Object.getClass)

**toolLimitation.reason**

OPAL 0-CFA (TypeBasedPointsToCallGraphKey) resolves a virtual call like plugin.getClass() by iterating the concrete types in the receiver variable's points-to set. The receiver (the Plugin parameter) is produced only by java.lang.Class.newInstance(). OPAL's NewInstanceMethodAnalysis introduces an allocation type for newInstance ONLY when the reflection analysis has already resolved an indirect <init> callee at that site, which in turn requires the target Class to be statically known (e.g. a constant class name). JSPF loads plugin classes dynamically, so the Class value is unresolvable, no <init> indirect callee is produced, and handleCallees returns an empty points-to set. The Plugin parameter therefore has an empty points-to set, so foreachType yields zero types and the closure in doHandleVirtualCall that calls addCall for getClass never fires. The getClass edge is dropped because the receiver type set is empty, not because getClass itself is unmodeled. CONFIRMED by instrumentation: the trace check added at CallGraphAnalysis.scala:180 (the '[UNSOUNDNESS]' probe guarded by 'if (opalUnsoundnessTypesSeen == 0 && cbsTargets.isEmpty)') fired for this call site, proving the typeIterator.foreachType loop at CallGraphAnalysis.scala:157 iterated zero receiver types and handleCall (and thus addCall for getClass) was never invoked.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:180",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:182"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => val tgtR = project.instanceCall(...); handleCall(... possibleTgtType, pc, tgtR, calleesAndCallers) } // in foreachType: typesProperty.forNewestNTypes(typesProperty.numTypes){...} iterates zero types when the receiver points-to set is empty, so handleCall (which calls addCall for getClass) is never invoked"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/url5a01f2c1d9...BootstrapFrameworkJ8.jar!net/xeoh/plugins/base/impl/spawning/Spawner.class callInitMethods PC 15-16 — 'aload_1; invokevirtual java/lang/Object.getClass:()Ljava/lang/Class;' is a virtual call whose receiver is the Plugin formal parameter (line 295, maps to bytecode offset 0-28, PC 16 inside this range)
- Spawner.class spawnPlugin PC 61 — 'invokevirtual java/lang/Class.newInstance:()Ljava/lang/Object;' followed by 'checkcast net/xeoh/plugins/base/Plugin' (PC 64): the plugin object is created by reflection, not a bytecode 'new'
- Spawner.class spawnPlugin PC 110-114 — the reflectively created Plugin ('astore 6') is passed as the receiver argument into callInitMethods, so the getClass receiver's only producer is Class.newInstance()
- The declared type of the getClass receiver is the interface net.xeoh.plugins.base.Plugin and the concrete runtime class is a JSPF plugin loaded dynamically, so no statically known allocation type flows to it under 0-CFA
