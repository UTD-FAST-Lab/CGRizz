# SOOT #21: `b63_StatusLogger.getStackTraceElement__StackTraceElement.getClassName`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, cross-program)
- representative: `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` (group of 24, stratum `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`)
- draft verdict: strict **different**, realm **different** Same
- note: StackTraceElement[] from unmodeled native Thread.dumpThreads

## Representative

- edge: `net.xeoh.plugins.base.impl.spawning.Spawner.processOtherPluginLoadedAnnotation(net.xeoh.plugins.base.Plugin)` → `java.util.ArrayList.iterator()`
- pattern_class: `virtual_dispatch_empty_pointsto_via_reflective_object_flow`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator/unsoundness_report.json) · run dir: [b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator)

**toolLimitation.reason**

SPARK adds an interface/virtual edge on-the-fly only when its points-to solver propagates a concrete allocation type into the receiver local and calls OnFlyCallGraphBuilder.addType(), which then runs VirtualCalls.resolve() and cm.addVirtualEdge(). For the iterator receiver at line 162, the ArrayList allocation must reach `pmi.pluginLoadedInformation` along the path: Class.newInstance() (reflective spawn) -> SpawnResult.<init> -> PluginMetaInformation.<init> (ArrayList allocated) -> ConcurrentHashMap.put -> ConcurrentHashMap.get -> field-load. SPARK breaks this path in two places: (1) it has no reflection model, so `c.newInstance()` at Spawner:211 yields no concrete types and the spawn->register code is treated as operating on phantom/unknown objects, so the PluginMetaInformation never actually flows into the registry as a tracked object; (2) it does not correlate ConcurrentHashMap.put with get because the value is routed through the container's transient Node[] table manipulated by sun.misc.Unsafe intrinsics (tabAt/casTabAt/putObjectVolatile), which SPARK does not model and which are only touched by the fixed SparkNativeHelper/NativeMethodDriver table when simulate-natives is enabled. As a result the receiver local for the iterator() site has an EMPTY points-to set, addType() is never invoked with an ArrayList type for this site, VirtualCalls.resolve never binds java.util.ArrayList.iterator(), and the edge is omitted. CONFIRMED by annotation/trace: the root-cause point is OnFlyCallGraphBuilder.DefaultReflectionModel.classNewInstance(SootMethod, Stmt) in tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java (method body lines 1077-1114; instrumentation site line 1106). When safe_newinstance is off and the target class is not registered as a Scene dynamicClass, classNewInstance binds NO concrete <init>/allocation edge for the object returned by Class.newInstance() (boundConcreteType stays false), so the reflectively-spawned PluginMetaInformation -- and the ArrayList it carries -- never enters the points-to graph, leaving the line-162 iterator receiver empty.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1077-1114 (CONFIRMED root-cause site via annotation/trace; instrumentation at line 1106 \u2014 DefaultReflectionModel.classNewInstance: when safe_newinstance is off and the target class is not a registered Scene dynamicClass, no concrete <init>/allocation edge is bound for the object returned by Class.newInstance() (boundConcreteType stays false), so the reflectively-created object has an empty points-to set and never flows downstream to the line-162 iterator receiver)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582-642 (addType: the per-call-site resolution loop only runs once a concrete `type` is propagated into the receiver local; for an empty points-to set the loop never executes, so no ArrayList.iterator() edge is created for the line-162 site)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617 (virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly): the binding point that requires a concrete receiver type which never arrives)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:639 (cm.addVirtualEdge(...): the edge-creation call, gated by the loop above)",
  "tools/soot/src/main/java/soot/jimple/spark/internal/SparkNativeHelper.java (native effect models are a fixed hardcoded set; none model reflective Class.newInstance nor ConcurrentHashMap put/get value flow)",
  "tools/soot/src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java (native/reflective bodies are skipped during pointer-assignment-graph construction; reflective newInstance produces no concrete allocation, leaving downstream receivers with empty points-to sets)"
 ],
 "codeSnippet": "// OnFlyCallGraphBuilder.addType -- edge added only per concrete type in the receiver pts:\nfor (final VirtualCallSite site : rcvrToCallSites) {\n  ... virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly);\n  while (targets.hasNext()) { cm.addVirtualEdge(MethodContext.v(site.getContainer(), srcContext), site.getStmt(), targets.next(), site.kind(), typeContext); }\n}\n// The iterator receiver's pts is empty (the ArrayList never flows out of the reflective-spawn + ConcurrentHashMap path), so this loop never runs for the line-162 site."
}
```

**evidence**

- programs/.../net/xeoh/plugins/base/impl/spawning/Spawner.java:162 — enhanced for-loop `for (PluginLoadedInformation pli : pmi.pluginLoadedInformation)` compiles (PC ~50-53) to a field-load of `pmi.pluginLoadedInformation` (declared static type java.util.List) followed by `invokeinterface java/util/List.iterator()`. The concrete target ArrayList.iterator() can only be bound if the receiver local's points-to set contains the ArrayList allocation.
- programs/.../net/xeoh/plugins/base/impl/spawning/Spawner.java:159-160 — the receiver `pmi` is the return value of `this.pluginManager.getPluginRegistry().getMetaInformationFor(plugin)`.
- programs/.../net/xeoh/plugins/base/impl/registry/PluginRegistry.java:80-81 — `getMetaInformationFor` returns `this.pluginMetaInformation.get(plugin)`, i.e. the value comes out of a java.util.concurrent.ConcurrentHashMap (field allocated at PluginRegistry.java:61).
- programs/.../net/xeoh/plugins/base/impl/registry/PluginRegistry.java:108-109 — the only put into that map is `registerPlugin(plugin, metaInformation) { this.pluginMetaInformation.put(plugin, metaInformation); }`; the stored PluginMetaInformation carries the ArrayList field.
- programs/.../net/xeoh/plugins/base/impl/registry/PluginMetaInformation.java:99 — the ONLY allocation site of the receiver collection: `public final List<PluginLoadedInformation> pluginLoadedInformation = new ArrayList<PluginLoadedInformation>();`. This ArrayList AllocNode exists only if SPARK marks PluginMetaInformation.<init> reachable.
- programs/.../net/xeoh/plugins/base/impl/spawning/SpawnResult.java:27 — PluginMetaInformation is constructed only inside SpawnResult.<init>: `this.metaInformation = new PluginMetaInformation();`.
- programs/.../net/xeoh/plugins/base/impl/spawning/Spawner.java:211 — SpawnResult/PluginMetaInformation objects are produced by Spawner.spawnPlugin(Class c) which begins with `final Plugin spawnedPlugin = (Plugin) c.newInstance();` — a reflective instantiation. The whole spawn->register data path (and the SpawnResult that flows into PluginManagerImpl line 373 registerPlugin -> ConcurrentHashMap.put) is driven by this reflective newInstance, whose result type SPARK cannot resolve.
- programs/.../net/xeoh/plugins/base/impl/PluginManagerImpl.java:373,376 — `this.pluginRegistry.registerPlugin(p.plugin, p.metaInformation)` stores the meta into the map, then `processOtherPluginLoadedAnnotation` reads it back; the put-side object `p` originates from the reflective spawn path.

## Group member

- edge: `org.apache.logging.log4j.status.StatusLogger.getStackTraceElement(java.lang.String, java.lang.StackTraceElement[])` → `java.lang.StackTraceElement.getClassName()`
- pattern_class: `array_element_dispatch_native_allocated`
- full report: [unsoundness_report.json](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b63_StatusLogger.getStackTraceElement__StackTraceElement.getClassName/unsoundness_report.json) · run dir: [b63_StatusLogger.getStackTraceElement__StackTraceElement.get](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b63_StatusLogger.getStackTraceElement__StackTraceElement.getClassName)

**toolLimitation.reason**

SPARK resolves the virtual call element.getClassName() only by adding types to the receiver local's points-to set (OnFlyCallGraphBuilder.addType -> VirtualCalls.resolve). The receiver 'element' is an array element of the StackTraceElement[] returned, transitively, by the native method Thread.dumpThreads. SPARK models native methods via NativeMethodDriver, but the only Thread native modeled in JavaLangThreadNative is currentThread(); dumpThreads falls through to NativeMethodClass.defaultMethod, which is an explicit no-op ('No side effects') and allocates nothing for the return node. A synthetic return allocation is created only when CG library mode is enabled (SparkLibraryHelper in MethodPAG.buildNative), which is off in default SPARK. Consequently the native return's points-to set is empty, the array element stays empty, and no type is ever added to the receiver of getClassName(), so addType never fires and the edge StatusLogger.getStackTraceElement -> StackTraceElement.getClassName is never created. CONFIRMED via annotation and trace: the missed-dispatch site is OnFlyCallGraphBuilder.findReceivers at OnFlyCallGraphBuilder.java:839, where the virtual call element.getClassName() is processed with an array-element (aaload) receiver whose points-to set is empty; the instrumentation at this line fires for this caller/site, verifying that the receiver originates from an array element and that no type/edge is ever resolved for it.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangThreadNative.java:38",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45",
  "src/main/java/soot/jimple/spark/pag/MethodPAG.java:228",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:839"
 ],
 "codeSnippet": "if (subSignature.equals(\"java.lang.Thread currentThread()\")) { java_lang_Thread_currentThread(...); return; } else { defaultMethod(...); return; } // dumpThreads -> defaultMethod == no-op: native-allocated StackTraceElement[] return gets no AllocNode, so receiver p2set stays empty and addType()/VirtualCalls.resolve() never fire for getClassName()"
}
```

**evidence**

- StatusLogger.class getStackTraceElement bytecode PC 35 (line 232): the receiver 'element' is loaded via 'aaload' from the StackTraceElement[] parameter 'stackTraceElements' (slot 4), then invokevirtual java/lang/StackTraceElement.getClassName()Ljava/lang/String;
- StatusLogger.class logMessage bytecode PC 9-15: the array argument passed to getStackTraceElement is the result of Thread.currentThread().getStackTrace(), i.e. Thread.getStackTrace()[Ljava/lang/StackTraceElement; (the only caller of getStackTraceElement)
- java.lang.Thread.getStackTrace() bytecode PC 41: the returned array originates from the static call invokestatic java/lang/Thread.dumpThreads([Ljava/lang/Thread;)[[Ljava/lang/StackTraceElement;
- javap -p java.lang.Thread: 'private static native java.lang.StackTraceElement[][] dumpThreads(java.lang.Thread[])' — the StackTraceElement objects/array are allocated inside JVM native code with no Java-visible allocation site
