# SOOT #37: `b361_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, cross-program)
- representative: `b114_DOMConfigurator.doConfigure__DocumentBuilderFactory.setValidating` (group of 7, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: Class.newInstance in Spawner; dynamicClasses empty, no alloc

## Representative

- edge: `org.apache.log4j.xml.DOMConfigurator.doConfigure(org.apache.log4j.xml.DOMConfigurator$ParseAction, org.apache.log4j.spi.LoggerRepository)` → `javax.xml.parsers.DocumentBuilderFactory.setValidating(boolean)`
- pattern_class: `virtual_dispatch_empty_points_to_from_reflective_factory`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/Soot/SPARK/b114_DOMConfigurator.doConfigure__DocumentBuilderFactory.setValidating/unsoundness_report.json) · run dir: [b114_DOMConfigurator.doConfigure__DocumentBuilderFactory.set](../../../../results_soot_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/Soot/SPARK/b114_DOMConfigurator.doConfigure__DocumentBuilderFactory.setValidating)

**toolLimitation.reason**

SPARK's DefaultReflectionModel.classNewInstance() cannot determine that the Class.newInstance() call inside FactoryFinder.newInstance() will produce a DocumentBuilderFactoryImpl object. In the default (non-safe) mode it only adds edges for classes in Scene.dynamicClasses(), which does not include DocumentBuilderFactoryImpl. Consequently, no concrete type is allocated in the PAG for the return value of DocumentBuilderFactory.newInstance(), leaving the points-to set of the receiver local in doConfigure() empty and preventing any virtual dispatch resolution for the setValidating() call. Confirmed via annotation/trace at OnFlyCallGraphBuilder.java:1094, where the iteration over Scene.v().dynamicClasses() adds no <init> edge (addedAnyInit==false), proving DocumentBuilderFactoryImpl is never modeled at this site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078-1105 (confirmed manifestation at line 1094)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java:196-205"
 ],
 "codeSnippet": "// DefaultReflectionModel.classNewInstance (OnFlyCallGraphBuilder.java:1083-1095)\nif (options.safe_newinstance()) {\n  for (SootMethod tgt : EntryPoints.v().inits()) { addEdge(source, s, tgt, Kind.NEWINSTANCE); }\n} else {\n  for (SootClass cls : Scene.v().dynamicClasses()) { /* only registered dynamic classes */ }\n  // no allocation for DocumentBuilderFactoryImpl \u2014 points-to set of caller's receiver stays empty\n}"
}
```

**evidence**

- programs/njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/org/apache/log4j/xml/DOMConfigurator.class:bytecode-offset-34 — invokestatic DocumentBuilderFactory.newInstance() stores result (type: abstract DocumentBuilderFactory) in local $r3
- programs/njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/org/apache/log4j/xml/DOMConfigurator.class:bytecode-offset-95 — invokevirtual $r3.setValidating(true) on the local returned by newInstance()
- /opt/jdk8u342-b07/jre/lib/rt.jar:javax/xml/parsers/DocumentBuilderFactory.class — newInstance() delegates to FactoryFinder.find(DocumentBuilderFactory.class, "com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderFactoryImpl")
- /opt/jdk8u342-b07/jre/lib/rt.jar:javax/xml/parsers/FactoryFinder.class — find() calls newInstance() which calls getProviderClass() and then Class.newInstance() to reflectively instantiate DocumentBuilderFactoryImpl
- /opt/jdk8u342-b07/jre/lib/rt.jar:com/sun/org/apache/xerces/internal/jaxp/DocumentBuilderFactoryImpl.class — concrete subclass created at runtime; does NOT override setValidating(), so dispatch resolves to DocumentBuilderFactory.setValidating()

## Group member

- edge: `net.xeoh.plugins.base.impl.PluginManagerImpl.addPluginsFrom(java.net.URI, net.xeoh.plugins.base.options.AddPluginsFromOption[])` → `net.xeoh.plugins.diagnosis.local.impl.DiagnosisImpl.channel(java.lang.Class, net.xeoh.plugins.diagnosis.local.options.ChannelOption[])`
- pattern_class: `virtual_dispatch_on_reflectively_instantiated_receiver`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b361_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel/unsoundness_report.json) · run dir: [b361_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b361_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel)

**toolLimitation.reason**

The receiver 'diagnosis' is an interface-typed field whose concrete value is produced by Spawner.spawnPlugin, which creates the object via java.lang.reflect Class.newInstance(). With no reflection log (the default SPARK run), OnFlyCallGraphBuilder installs DefaultReflectionModel. Its classNewInstance() does NOT create an abstract allocation of the instantiated type for the pointer analysis: when safe_newinstance is off (default) it only adds <init> edges to classes in Scene.v().dynamicClasses() (empty by default), and it never introduces a points-to object of the newInstance result type that flows to the result local. Because no DiagnosisImpl allocation is ever modeled, the value returned by newInstance -> checkcast Plugin -> SpawnResult.plugin -> checkcast Diagnosis -> putfield diagnosis carries an empty points-to set. At the call site PC 99, the interface receiver's points-to set is therefore empty, VirtualCalls.resolve is never invoked with type=DiagnosisImpl, and the DiagnosisImpl.channel edge is omitted. The sibling OptionInfo.<init> is a SpecialInvokeExpr on an explicit 'new' and is resolved directly, so it is unaffected. (The earlier Field.set hypothesis was wrong: 'diagnosis' is set by a normal putfield; the unmodeled operation is the Class.newInstance() that produced the stored object.) CONFIRMED by annotation and trace: the instrumented OnFlyCallGraphBuilder.classNewInstance (declared at OnFlyCallGraphBuilder.java:1078) reaches the empty-model path and fires the [UNSOUNDNESS] marker at OnFlyCallGraphBuilder.java:1104, which is entered precisely when the Scene.v().dynamicClasses() loop at lines 1084-1091 models no <init> edge and adds no DiagnosisImpl points-to object, so the reflectively-created receiver stays empty-points-to and the DiagnosisImpl.channel edge is omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1104",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1084"
 ],
 "codeSnippet": "public void classNewInstance(SootMethod source, Stmt s) { if (options.safe_newinstance()) { ... } else { for (SootClass cls : Scene.v().dynamicClasses()) { SootMethod sm = cls.getMethodUnsafe(sigInit); if (sm != null) addEdge(source, s, sm, Kind.NEWINSTANCE); } } } // models Class.newInstance() only for registered dynamicClasses() (empty by default) and creates no DiagnosisImpl points-to object, so the result receiver stays empty-points-to"
}
```

**evidence**

- jar:net/xeoh/plugins/base/impl/PluginManagerImpl.class addPluginsFrom PC 99 (line 136) — invokeinterface net.xeoh.plugins.diagnosis.local.Diagnosis.channel(Class,ChannelOption[]) on the field 'diagnosis' (declared type is the interface net.xeoh.plugins.diagnosis.local.Diagnosis); the concrete runtime receiver is a DiagnosisImpl, so the missed edge is an interface/virtual dispatch whose target depends on the points-to set of 'diagnosis'.
- jar:net/xeoh/plugins/base/impl/PluginManagerImpl.class — CORRECTION to prior hypothesis: the 'diagnosis' field IS written with a normal putfield #20 (not reflectively). In the JSPF init path: PC 24 'ldc class DiagnosisImpl' -> PC 26 'invokevirtual Spawner.spawnPlugin(Class):SpawnResult' -> PC 29 'getfield SpawnResult.plugin:Plugin' -> PC 32 'checkcast Diagnosis' -> PC 35 'putfield diagnosis'. So the value stored into 'diagnosis' is whatever spawnPlugin returns.
- jar:net/xeoh/plugins/base/impl/spawning/Spawner.class spawnPlugin(Class) PC 61 — 'invokevirtual java.lang.Class.newInstance():java.lang.Object' then PC 64 'checkcast net.xeoh.plugins.base.Plugin': the plugin object (the actual DiagnosisImpl instance) is created ONLY via reflective Class.newInstance() on the Class literal passed in, never via a 'new DiagnosisImpl' bytecode.
- jar: whole program — there is NO 'new net/xeoh/plugins/diagnosis/local/impl/DiagnosisImpl' allocation instruction anywhere in the application; DiagnosisImpl is instantiated exclusively through Class.newInstance(), so no allocation site of type DiagnosisImpl ever enters SPARK's pointer-analysis.
- jar:net/xeoh/plugins/diagnosis/local/impl/DiagnosisImpl.class — 'public class DiagnosisImpl implements net.xeoh.plugins.diagnosis.local.Diagnosis' with 'public DiagnosisChannel channel(Class, ChannelOption...)': the concrete implementor and true runtime target of the missed interface call.
- static callee seen at the same site (OptionInfo.<init>) is the invokespecial on 'new OptionInfo(...)' at PCs 112/119 of source line 136; that is a direct SpecialInvokeExpr on an explicit 'new', which SPARK resolves trivially. Only the interface channel() dispatch, whose receiver was produced by Class.newInstance(), is missed.
