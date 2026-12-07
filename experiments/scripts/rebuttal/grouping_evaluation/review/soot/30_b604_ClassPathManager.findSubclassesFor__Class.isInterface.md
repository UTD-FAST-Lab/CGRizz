# SOOT #30: `b604_ClassPathManager.findSubclassesFor__Class.isInterface`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, same program as representative)
- representative: `b281_PluginManagerImpl.addPluginsFrom__DiagnosisChannelDummyImpl.status` (group of 10, stratum `pool`)
- draft verdict: strict **different**, realm **different** Same
- note: forName0 Java 8 signature mismatch in native model, not newInstance

## Representative

- edge: `net.xeoh.plugins.base.impl.PluginManagerImpl.addPluginsFrom(java.net.URI, net.xeoh.plugins.base.options.AddPluginsFromOption[])` → `net.xeoh.plugins.diagnosis.local.impl.DiagnosisChannelDummyImpl.status(java.lang.Object, net.xeoh.plugins.diagnosis.local.options.StatusOption[])`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b281_PluginManagerImpl.addPluginsFrom__DiagnosisChannelDummyImpl.status/unsoundness_report.json) · run dir: [b281_PluginManagerImpl.addPluginsFrom__DiagnosisChannelDummy](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b281_PluginManagerImpl.addPluginsFrom__DiagnosisChannelDummyImpl.status)

**toolLimitation.reason**

While analyzing the caller addPluginsFrom, SPARK must resolve the interface call DiagnosisChannel.status(...) whose receiver flows from this.diagnosis.channel(...). The this.diagnosis field is only ever assigned the result of Spawner.spawnPlugin(DiagnosisImpl.class), which instantiates the plugin via Class.newInstance(). With the default SPARK reflection model, Class.newInstance() is resolved in OnFlyCallGraphBuilder.classNewInstance() (src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java, method starting at line 1078), whose else branch iterates Scene.v().dynamicClasses() (loop at line 1085) and only adds a NEWINSTANCE <init> edge for classes registered there (populated by -dynamic-class/-dynamic-package/-dynamic-dir), which is empty in this run. This was confirmed by annotation/trace instrumentation at OnFlyCallGraphBuilder.java:1103, where the [UNSOUNDNESS] reflection_indirect_instantiation log fired for this caller/site because no <init> edge was added (addedNewInstanceEdge == false). Consequently no DiagnosisImpl object is created in the points-to graph, the diagnosis field has an empty points-to set, the channel() return value (a DiagnosisChannelDummyImpl) is never modeled, and the receiver of the status() interface call has no concrete allocation site — so SPARK cannot add the edge to DiagnosisChannelDummyImpl.status. The direct allocation OptionInfo.<init> at the same site is still seen because it is a literal 'new' in the caller body and does not depend on the reflective chain.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1085",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1103",
  "src/main/java/soot/Scene.java:1935"
 ],
 "codeSnippet": "public void classNewInstance(SootMethod source, Stmt s) { if (options.safe_newinstance()) { ... } else { for (SootClass cls : Scene.v().dynamicClasses()) { SootMethod sm = cls.getMethodUnsafe(sigInit); if (sm != null) addEdge(source, s, sm, Kind.NEWINSTANCE); } } } // dynamicClasses() is empty by default => no <init> edge, no object created"
}
```

**evidence**

- src/net/xeoh/plugins/base/impl/PluginManagerImpl.java:125 — call site: this.diagnosis.channel(PluginManagerTracer.class).status("add/start", new OptionInfo(...)); the status() target is an interface DiagnosisChannel call (PC 34 = invokeinterface DiagnosisChannel.status), whose receiver is the return value of diagnosis.channel(...)
- src/net/xeoh/plugins/base/impl/PluginManagerImpl.java:96 — field 'Diagnosis diagnosis' declared at the interface type Diagnosis, so its concrete type is only known through points-to information
- src/net/xeoh/plugins/base/impl/PluginManagerImpl.java:341 — this.diagnosis = (Diagnosis) this.spawner.spawnPlugin(DiagnosisImpl.class).plugin; the diagnosis object is produced reflectively through the plugin spawner, not by a direct 'new'
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:211 — final Plugin spawnedPlugin = (Plugin) c.newInstance(); the plugin (DiagnosisImpl) is instantiated via Class.newInstance() reflection
- src/net/xeoh/plugins/diagnosis/local/impl/DiagnosisImpl.java:79,92,97 — DiagnosisImpl.channel() returns 'new DiagnosisChannelDummyImpl(this, channel)' (when disabled or serializer fails); this is the concrete object whose status() is the dynamically observed callee
- src/net/xeoh/plugins/diagnosis/local/impl/DiagnosisChannelDummyImpl.java:34 — DiagnosisChannelDummyImpl implements DiagnosisChannel<Object> and provides the missed status(Object, StatusOption[]) method

## Group member

- edge: `net.xeoh.plugins.base.impl.classpath.ClassPathManager.findSubclassesFor(net.xeoh.plugins.base.impl.classpath.locator.AbstractClassPathLocation, java.lang.Class)` → `java.lang.Class.isInterface()`
- pattern_class: `reflection_unmodeled_native_return`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b604_ClassPathManager.findSubclassesFor__Class.isInterface/unsoundness_report.json) · run dir: [b604_ClassPathManager.findSubclassesFor__Class.isInterface](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b604_ClassPathManager.findSubclassesFor__Class.isInterface)

**toolLimitation.reason**

The receiver 'c' of the missed call c.isInterface() is the return value of Class.forName -> native forName0. SPARK models native returns via the NativeMethodDriver, and JavaLangClassNative.simulateMethod only matches the pre-Java-8 subsignature 'java.lang.Class forName0(java.lang.String,boolean,java.lang.ClassLoader)'. Under Java 8 the native method is 'forName0(java.lang.String,boolean,java.lang.ClassLoader,java.lang.Class)' (4 args), so the dispatch falls through to NativeMethodClass.defaultMethod, which performs NO assignment to the return variable. Consequently 'c' receives an empty points-to set, and SPARK's on-the-fly call graph resolves the virtual call c.isInterface() to zero targets (matching the empty staticCalleesAtSite), dropping the edge to java.lang.Class.isInterface(). Confirmed via annotation/trace: the boundary is reached at the Class.forName site with a runtime-computed (non-StringConstant) name argument detected in soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:954, where SPARK's on-the-fly reflection handling routes the Class result solely through the unmatched native forName0 model, leaving the receiver's points-to set empty.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:954",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:44",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:129",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45",
  "tools/soot/src/main/java/soot/jimple/spark/internal/SparkNativeHelper.java:52"
 ],
 "codeSnippet": "if (subSignature.equals(\"java.lang.Class forName0(java.lang.String,boolean,java.lang.ClassLoader)\")) { java_lang_Class_forName0(...); return; } ... } else { defaultMethod(...); return; } // Java-8 forName0 has 4 args -> falls to defaultMethod which assigns nothing, leaving the Class result (receiver of isInterface) with an empty points-to set"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/ClassPathManager.java:212 — final Class<?> c = Class.forName(name, false, classLoader); the receiver 'c' of the missed call is produced entirely by a reflective Class.forName lookup with a runtime-computed name
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/ClassPathManager.java:215 — if (c.isInterface()) continue; virtual invoke of the JDK native java.lang.Class.isInterface() on 'c' (PC 135), the exact missed edge
- JDK8 /opt/jdk8u342-b07/jre/lib/rt.jar java.lang.Class — forName(String,boolean,ClassLoader) delegates to the native forName0(java.lang.String,boolean,java.lang.ClassLoader,java.lang.Class) which in Java 8 has a FOURTH parameter (the caller Class), differing from the pre-Java-8 3-argument signature
