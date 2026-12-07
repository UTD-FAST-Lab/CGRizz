# SOOT #20: `b397_ClassPathManager.findSubclassesFor__ClassRealmAdapter.getClassLoader`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, same program as representative)
- representative: `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` (group of 24, stratum `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`)
- draft verdict: strict **different**, realm **different** Same
- note: doPrivileged callback side effects on enclosing field not propagated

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

- edge: `net.xeoh.plugins.base.impl.classpath.ClassPathManager.findSubclassesFor(net.xeoh.plugins.base.impl.classpath.locator.AbstractClassPathLocation, java.lang.Class)` → `org.codehaus.classworlds.ClassRealmAdapter.getClassLoader()`
- pattern_class: `privileged_callback_field_init_native_model_gap`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b397_ClassPathManager.findSubclassesFor__ClassRealmAdapter.getClassLoader/unsoundness_report.json) · run dir: [b397_ClassPathManager.findSubclassesFor__ClassRealmAdapter.g](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b397_ClassPathManager.findSubclassesFor__ClassRealmAdapter.getClassLoader)

**toolLimitation.reason**

The receiver-provider object for the missed call (the ClassWorld stored in the ClassPathManager.classWorld field) is created and assigned to the enclosing instance's field inside a java.security.PrivilegedAction.run() callback invoked through AccessController.doPrivileged(). SPARK handles doPrivileged with a synthetic PRIVILEGED virtual edge: it adds the run() call edge and, in PAG.addCallTarget (Kind.PRIVILEGED), only flows the PrivilegedAction argument into run()'s 'this' and the run() return back to the doPrivileged result; its native model JavaSecurityAccessControllerNative.java_security_AccessController_doPrivileged is effectively empty (it merely throws PrivilegedActionException). This model does not faithfully carry the callback body's side effects on the captured enclosing object back into the analysis, so the 'new ClassWorld()' written to ClassPathManager.this.classWorld inside ClassPathManager$1.run() never enters the points-to set of the classWorld field. With an empty receiver, OnFlyCallGraphBuilder never adds a type for the classWorld.getRealm() site, the getRealm/newRealm virtual calls are never resolved, the interface ClassRealm receiver of getClassLoader() stays empty, and the edge to ClassRealmAdapter.getClassLoader() is omitted. The AbstractClassPathLocation.getRealm the tool did resolve is the independent location.getRealm() argument expression, not the classWorld.getRealm() receiver chain. Annotation and trace confirm this root cause fires at OnFlyCallGraphBuilder.java:853, inside the Kind.PRIVILEGED branch of processCallSite where SPARK handles the AccessController.doPrivileged virtual-edge summary: the instrumented trace shows the PRIVILEGED edge for the ClassPathManager.<init> doPrivileged site being processed, confirming that only the PrivilegedAction object is wired into run()'s 'this' and the callback's field write on the captured enclosing object is never modeled, leaving the classWorld field points-to set empty.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/pag/PAG.java:1121",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaSecurityAccessControllerNative.java:90",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:853"
 ],
 "codeSnippet": "} else if (e.kind() == Kind.PRIVILEGED) {\n  Node parm = srcmpag.nodeFactory().getNode(ie.getArg(0));\n  Node thiz = tgtmpag.nodeFactory().caseThis();\n  addEdge(parm, thiz); // only PrivilegedAction-arg -> run().this; callback field writes on the captured enclosing object are not modeled, so classWorld stays empty"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/ClassPathManager.java:79 — field 'ClassWorld classWorld;' (the provider whose chain ends at the missed getClassLoader())
- ClassPathManager.<init> bytecode line 100 — 'new ClassPathManager$1(this)' followed by 'invokestatic AccessController.doPrivileged(PrivilegedAction)'; the field is initialized ONLY through this privileged callback, never directly in the constructor
- ClassPathManager$1.run() bytecode: 'getfield this$0:ClassPathManager; new ClassWorld; invokespecial ClassWorld.<init>; putfield ClassPathManager.classWorld' — the 'new ClassWorld()' is stored into the enclosing instance's field via the synthetic outer reference inside the doPrivileged callback (ClassPathManager.java:104)
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/ClassPathManager.java:207 — 'this.classWorld.getRealm(location.getRealm()).getClassLoader()': invokevirtual ClassWorld.getRealm returns interface org.codehaus.classworlds.ClassRealm; getClassLoader() is invokeinterface on that ClassRealm receiver
- jar:org/codehaus/classworlds/ClassWorldAdapter.class:getRealm — delegates to plexus ClassWorld.getRealm then 'invokestatic ClassRealmAdapter.getInstance(...)' which allocates 'new ClassRealmAdapter', the concrete runtime type of the getClassLoader() receiver
- jar:org/codehaus/classworlds/ClassRealmAdapter.class — 'public class ClassRealmAdapter implements ClassRealm' overrides getClassLoader() (the missed target)
- SPARK cg.json for this program: 'org.codehaus.classworlds.ClassWorld.<init>' IS reachable (the alloc inside the doPrivileged callback), yet there is NOT a single resolved call site anywhere targeting ClassWorld.getRealm or ClassWorld.newRealm, and ClassRealmAdapter never appears at all — proving the 'classWorld' field points-to set is empty program-wide so the whole chain is unresolved
