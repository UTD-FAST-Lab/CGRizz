# SOOT #4: `b195_StreamerFieldInfo.<init>__$Proxy5.value`

- member program: `urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **different**
- note: annotation dynamic proxy from Field.getAnnotation

## Representative

- edge: `net.xeoh.plugins.base.impl.classpath.locator.ClassPathLocator.findInCurrentClassPath()` → `java.util.logging.Logger.fine(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_points_to_via_jdk_factory`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b50_ClassPathLocator.findInCurrentClassPath__ogger.fine/unsoundness_report.json) · run dir: [b50_ClassPathLocator.findInCurrentClassPath__ogger.fine](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b50_ClassPathLocator.findInCurrentClassPath__ogger.fine)

**toolLimitation.reason**

SPARK builds the call graph on-the-fly from the points-to graph: a virtual edge is created only when an AllocNode reaches the receiver's points-to set (OnFlyCallGraph.updatedNode -> OnFlyCallGraphBuilder.addType -> cm.addVirtualEdge). The receiver 'this.logger' is loaded from a field initialized by the JDK factory Logger.getLogger(), whose concrete 'new Logger(...)' allocation lives inside java.util.logging.LogManager. Those JDK logging bodies are not modeled (the methods are not built: MethodPAG.build only runs buildNormal for concrete, non-phantom methods, and the LogManager allocation/return chain is not reproduced), so no AllocNode propagates through getLogger's return into the field. The field's points-to set stays empty, addType is never called for this receiver, and Logger.fine is never added. In the very same statement the StringBuilder calls resolve because 'new StringBuilder()' is allocated directly in the application method, producing a concrete AllocNode whose points-to set immediately drives addType/addVirtualEdge. This was confirmed by annotation and trace: the pattern fires at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:880, where the static-factory assignment whose return value is stored into a same-class field (the empty-points-to receiver born in <init>) is detected, identifying this as the root-cause site of the missed virtual edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:167",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:880",
  "tools/soot/src/main/java/soot/jimple/spark/pag/MethodPAG.java:185"
 ],
 "codeSnippet": "p2set.forall(new P2SetVisitor() { public void visit(Node n) { if (n instanceof AllocNode) { ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } } }); // no AllocNode in this.logger's p2set => addType never fires for fine()"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/ClassPathLocator.java:55 — field 'protected final Logger logger' is initialized in <init> via the JDK factory 'Logger.getLogger(this.getClass().getName())'; the receiver of the missed call is this heap-typed field.
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/ClassPathLocator.java:148 — 'this.logger.fine("... '" + pathSep + "': " + classpath)' : a virtual invoke on receiver this.logger (declared type java.util.logging.Logger), interleaved with StringBuilder.append/toString for the argument concatenation.
- java.util.logging.Logger.getLogger(String) (rt.jar) — returns the result of demandLogger(...); the concrete 'new Logger(...)' allocation occurs deep inside java.util.logging.LogManager (factory/registry), not at the call site, so no allocation flows back to the application unless the JDK logging bodies are modeled.

## Group member

- edge: `hep.io.root.output.StreamerFieldInfo.<init>(hep.io.root.output.StreamerClassInfo, java.lang.reflect.Field)` → `com.sun.proxy.$Proxy5.value()`
- pattern_class: `reflection_dynamic_proxy_annotation_dispatch`
- full report: [unsoundness_report.json](../../soot/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/Soot/SPARK/b195_StreamerFieldInfo.%3Cinit%3E__%24Proxy5.value/unsoundness_report.json) · run dir: [b195_StreamerFieldInfo.<init>__$Proxy5.value](../../soot/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/Soot/SPARK/b195_StreamerFieldInfo.%3Cinit%3E__%24Proxy5.value)

**toolLimitation.reason**

The missed call is an interface invoke Counter.value() whose receiver local is the result of the reflective call f.getAnnotation(Counter.class). SPARK produces a virtual-call edge only when a concrete allocation type flows into the receiver local's points-to set, which triggers OnFlyCallGraphBuilder.addType(receiver, ...). Soot has no model for Field.getAnnotation / Proxy.newProxyInstance (its ReflectionModel interface only covers classForName, classNewInstance, contructorNewInstance, and methodInvoke), so no com.sun.proxy.$Proxy5 allocation is ever injected into the scene. The receiver's points-to set is therefore empty, addType is never invoked for that receiver, VirtualCalls.resolve is never called for the call site, and no edge to $Proxy5.value() is added. The $Proxy5 class itself is generated at runtime and is not present in Soot's class scene, so even hierarchy-based fallback cannot find it. Confirmed by annotation + trace: the instrumentation placed at OnFlyCallGraphBuilder.java:847 (immediately before the addVirtualCallSite call that records this interface invoke) fired for the annotation-interface invoke Counter.value() in StreamerFieldInfo.<init>, proving the call site is reached and registered as a virtual call site, yet no outgoing edge is ever materialized because the receiver's points-to set stays empty for the entire analysis.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:847",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/ReflectionModel.java:28"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) {\n  final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\n  if (rcvrToCallSites != null) { ... virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly); ... } }\n// addType is driven by the receiver's points-to set; with an empty p2set (no $Proxy5 alloc modeled) it never fires and no edge is created."
}
```

**evidence**

- programs/njr/.../src/hep/io/root/output/StreamerFieldInfo.java:38 — Counter counterAnnotation = f.getAnnotation(Counter.class); obtains the annotation instance reflectively from a java.lang.reflect.Field
- programs/njr/.../src/hep/io/root/output/StreamerFieldInfo.java:39 — counter = counterAnnotation == null ? null : counterAnnotation.value(); this is an invokeinterface Counter.value() (PC 126) whose runtime receiver is the JDK-generated dynamic proxy com.sun.proxy.$Proxy5
- programs/njr/.../src/hep/io/root/output/annotations/Counter.java:14-20 — @interface Counter is @Retention(RUNTIME) with a value() method; at runtime f.getAnnotation(Counter.class) returns a Proxy created by java.lang.reflect.Proxy.newProxyInstance that implements Counter and dispatches value() through sun.reflect.annotation.AnnotationInvocationHandler
- StreamerFieldInfo.<init> is reached from HistogramDemo.main via TFile.close -> flush -> ... -> StreamerUtilities.getStreamerInfo -> StreamerClassInfo.resolveDependencies -> StreamerFieldInfo.<init>, confirming the caller is reachable in both call graphs
