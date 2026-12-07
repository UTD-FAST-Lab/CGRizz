# SOOT #9: `b391_oaderUtil.findUrlResources__CompoundEnumeration.hasMoreElements`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **same**
- note: JVM-bootstrap ClassLoader empty points-to; getResources body never analyzed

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

- edge: `org.apache.logging.log4j.util.LoaderUtil.findUrlResources(java.lang.String)` → `sun.misc.CompoundEnumeration.hasMoreElements()`
- pattern_class: `virtual_dispatch_empty_pointsto_jdk_internal_type`
- full report: [unsoundness_report.json](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b391_oaderUtil.findUrlResources__CompoundEnumeration.hasMoreElements/unsoundness_report.json) · run dir: [b391_oaderUtil.findUrlResources__CompoundEnumeration.hasMore](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b391_oaderUtil.findUrlResources__CompoundEnumeration.hasMoreElements)

**toolLimitation.reason**

SPARK resolves instance calls strictly from the receiver's points-to set. The ClassLoader returned by getSystemClassLoader()/Class.getClassLoader() is never allocated anywhere SPARK can see (the real AppClassLoader is built by native/reflective JVM bootstrap in sun.misc.Launcher, which SPARK does not model), so the ClassLoader receiver's points-to set is empty. Consequently the invokevirtual ClassLoader.getResources call is never resolved on-the-fly, so getResources' body — the only place that executes 'new sun/misc/CompoundEnumeration' — is never added to the PAG. With no CompoundEnumeration AllocNode flowing into the Enumeration local, the receiver of hasMoreElements() at line 202 has an empty points-to set, and OnFlyCallGraphBuilder.addType is never fired for that receiver, so no edge to CompoundEnumeration.hasMoreElements() is ever added. SPARK provides no CHA fallback for empty points-to receivers. Confirmed by annotation at OnFlyCallGraphBuilder.findReceivers (src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:836): the JDK-interface (java.util.Enumeration) virtual call site at LoaderUtil.findUrlResources is registered here via addVirtualCallSite, but because the receiver's points-to set stays empty, addType is never fired for this site and no virtual edge to CompoundEnumeration.hasMoreElements() is ever created.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:836",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "src/main/java/soot/jimple/spark/builder/GlobalNodeFactory.java:64",
  "src/main/java/soot/jimple/spark/pag/MethodPAG.java:184"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) {\n  final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\n  if (rcvrToCallSites != null) { ... virtualCalls.resolve(type, ...); cm.addVirtualEdge(...); } }\n// addType is only ever called per concrete type in the receiver's points-to set; an empty set => no virtual edge, no CHA fallback"
}
```

**evidence**

- LoaderUtil.findUrlResources (jar org/apache/logging/log4j/util/LoaderUtil.class, PC 64, line 201) — invokevirtual java/lang/ClassLoader.getResources(Ljava/lang/String;)Ljava/util/Enumeration; stores the result into local slot 7, typed as the interface java.util.Enumeration
- LoaderUtil.findUrlResources (PC 71, line 202) — invokeinterface java/util/Enumeration.hasMoreElements()Z on local slot 7; this is the missed virtual call, resolved at runtime to sun.misc.CompoundEnumeration.hasMoreElements()
- java.lang.ClassLoader.getResources (rt.jar, PC 44-52) — new sun/misc/CompoundEnumeration; invokespecial CompoundEnumeration.<init>([Ljava/util/Enumeration;)V; areturn — the ONLY allocation of the concrete sun.misc.CompoundEnumeration lives inside getResources' body, so its concrete type only reaches slot 7 if SPARK analyzes getResources
- LoaderUtil.findUrlResources (PC 6/15/21) — the three ClassLoader receivers come from getThreadContextClassLoader(), Class.getClassLoader() and ClassLoader.getSystemClassLoader(); the real system/app ClassLoader object is created by the JVM bootstrap (sun.misc.Launcher$AppClassLoader via reflective/privileged construction) which SPARK does not model, so the ClassLoader receiver has an empty points-to set
