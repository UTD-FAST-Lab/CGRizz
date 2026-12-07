# SOOT #11: `b456_PluginConfigurationImpl.getConfiguration__ogger.fine`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, same program as representative)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **same**, realm **same**
- note: JUL Logger.getLogger field receiver, empty points-to for Logger.fine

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

- edge: `net.xeoh.plugins.base.impl.PluginConfigurationImpl.getConfiguration(java.lang.Class, java.lang.String)` → `java.util.logging.Logger.fine(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_pointsto_from_library_factory_return`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b456_PluginConfigurationImpl.getConfiguration__ogger.fine/unsoundness_report.json) · run dir: [b456_PluginConfigurationImpl.getConfiguration__ogger.fine](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b456_PluginConfigurationImpl.getConfiguration__ogger.fine)

**toolLimitation.reason**

SPARK builds the call graph on-the-fly purely from points-to sets: a virtual-call edge is created only when a concrete allocation-site type flows into the receiver local's points-to set, triggering OnFlyCallGraphBuilder.addType. The receiver 'this.logger' gets its type only from the return value of the JDK factory java.util.logging.Logger.getLogger(String); SPARK does not model/propagate the Logger allocation created inside that JDK method back through its return edge into the field, so the field's points-to set stays empty. With no type in the set, addType is never invoked for that receiver and no edge to Logger.fine is generated. StringBuilder at the same site resolved because its 'new StringBuilder' allocation is local and populates its points-to set. There is no CHA/declared-type fallback when the set is empty. Confirmed via annotation/trace: the root cause manifests in OnFlyCallGraphBuilder.findReceivers at OnFlyCallGraphBuilder.java:845, where SPARK processes the static invoke of java.util.logging.Logger.getLogger and merely calls addEdge for that factory without modeling/propagating its returned Logger allocation into the field, leaving the receiver's points-to set empty so the downstream Logger.fine virtual call is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:845"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) { ... for (final VirtualCallSite site : rcvrToCallSites) { ... virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly); } } // edges are added only per concrete 'type' in the receiver's points-to set; an empty set (field fed only by Logger.getLogger's unmodeled return) yields no call to addType and hence no Logger.fine edge"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/PluginConfigurationImpl.java:53 — field 'private final Logger logger = Logger.getLogger(this.getClass().getName())' is the only writer of the receiver; its concrete type comes solely from the return value of the JDK factory java.util.logging.Logger.getLogger(String)
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/PluginConfigurationImpl.java:72 — 'this.logger.fine(...)' is a virtual invoke whose receiver is the field 'logger'
- bytecode PluginConfigurationImpl.getConfiguration PC 17-18 'getfield #5 Field logger:Ljava/util/logging/Logger;' loads the receiver; PC 55 'invokevirtual #16 java/util/logging/Logger.fine' is the missed call
- bytecode PluginConfigurationImpl.<init> PC 12-15 'invokestatic java/util/logging/Logger.getLogger' then 'putfield #5 logger' — the field is assigned the return of a JDK factory, not a local 'new' allocation
- bytecode same site PC 21 'new java/lang/StringBuilder' — StringBuilder is allocated locally, giving it a non-empty points-to set, which is why StringBuilder.append/toString resolved while Logger.fine did not
