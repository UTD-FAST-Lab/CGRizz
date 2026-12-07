# SOOT #2: `b152_FileLoader.loadFrom__ogger.warning`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, same program as representative)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **same**, realm **same**
- note: JUL Logger.getLogger field receiver, Logger.warning missed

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

- edge: `net.xeoh.plugins.base.impl.classpath.loader.FileLoader.loadFrom(java.net.URI)` → `java.util.logging.Logger.warning(java.lang.String)`
- pattern_class: `virtual_dispatch_on_empty_points_to_set_from_unmodeled_jdk_factory`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b152_FileLoader.loadFrom__ogger.warning/unsoundness_report.json) · run dir: [b152_FileLoader.loadFrom__ogger.warning](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b152_FileLoader.loadFrom__ogger.warning)

**toolLimitation.reason**

SPARK resolves a virtual call ONLY for each concrete type that propagation adds to the receiver local's points-to set (OnFlyCallGraphBuilder.addType -> VirtualCalls.resolve). The receiver of this.logger.warning() is the 'logger' field whose value flows from java.util.logging.Logger.getLogger(). The concrete Logger object is allocated deep inside the JDK logging factory chain (Logger.getLogger -> demandLogger -> LogManager.getLogManager() singleton created via AccessController.doPrivileged + reflective Class.newInstance in LogManager.<clinit>/LogManager$1.run, then new Logger inside LogManager.demandLogger). SPARK never materializes a java.util.logging.Logger object into the receiver's points-to set: the privileged/reflective singleton-bootstrap chain and the map-based logger cache in LogManager are not modeled to completion, so the points-to set stays empty. With an empty receiver points-to set, addType is never invoked for this call site and no target is ever added, whereas StringBuilder/File calls at the same site succeed because those receivers have local allocation sites. CONFIRMED via annotation/trace at OnFlyCallGraphBuilder.findReceivers (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:840): the instrumentation fires exactly when the under-approximated call site whose receiver's declared type is java.util.logging.Logger is registered via addVirtualCallSite, yet because propagation never materializes a concrete Logger object into that receiver's points-to set, VirtualCalls.resolve is never reached for the site and the edge FileLoader.loadFrom -> Logger.warning is silently dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:840",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:588",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/spark/pag/MethodPAG.java:239"
 ],
 "codeSnippet": "// OnFlyCallGraphBuilder.addType \u2014 only runs per type added to the receiver's P2 set\nfor (final VirtualCallSite site : rcvrToCallSites) {\n  ...\n  virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly); // never reached when the Logger field's P2 set is empty"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/loader/FileLoader.java:99 — virtual call this.logger.warning(...) on receiver of declared type java.util.logging.Logger (bytecode PC 134: invokevirtual Logger.warning; receiver loaded from field 'logger' at PC 103-104)
- AbstractLoader.<init> (bytecode): field 'logger' is initialized by this.logger = Logger.getLogger(getClass().getName()) — invokestatic java.util.logging.Logger.getLogger(String), so the receiver's concrete object is allocated inside the JDK, not at an app allocation site
- FileLoader.loadFrom bytecode PC 65/87: the StringBuilder and File objects at the SAME call site ARE allocated locally (new StringBuilder / new File), so SPARK resolves StringBuilder.append/.toString and File.getPath — the only difference for Logger.warning is that its receiver has no modeled allocation site
- JDK rt.jar java/util/logging/Logger.getLogger -> demandLogger -> java/util/logging/LogManager.getLogManager() returns the static 'manager' singleton, which is created in LogManager.<clinit> via java.security.AccessController.doPrivileged(new LogManager$1())
- JDK rt.jar java/util/logging/LogManager$1.run(): obtains the manager class reflectively via System.getProperty("java.util.logging.manager") + ClassLoader.loadClass + Class.newInstance (fallback: new LogManager()) — the Logger object itself is later created at 'new java/util/logging/Logger' inside LogManager.demandLogger, reachable only if the 'manager' singleton points-to is non-empty
- Sibling boundary b456 (PluginConfigurationImpl.getConfiguration -> java.util.logging.Logger.fine) in the same run shows the SAME class of miss, confirming SPARK systematically assigns an empty points-to set to every java.util.logging.Logger receiver in this program
