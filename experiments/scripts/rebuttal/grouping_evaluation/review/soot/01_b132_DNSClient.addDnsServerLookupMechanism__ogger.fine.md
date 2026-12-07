# SOOT #1: `b132_DNSClient.addDnsServerLookupMechanism__ogger.fine`

- member program: `url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **same**, realm **same**
- note: JUL Logger.getLogger static field receiver, Logger.fine missed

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

- edge: `de.measite.minidns.DNSClient.addDnsServerLookupMechanism(de.measite.minidns.dnsserverlookup.DNSServerLookupMechanism)` → `java.util.logging.Logger.fine(java.lang.String)`
- pattern_class: `virtual_dispatch_on_jdk_factory_return_empty_points_to`
- full report: [unsoundness_report.json](../../soot/runs/url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8/Soot/SPARK/b132_DNSClient.addDnsServerLookupMechanism__ogger.fine/unsoundness_report.json) · run dir: [b132_DNSClient.addDnsServerLookupMechanism__ogger.fine](../../soot/runs/url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8/Soot/SPARK/b132_DNSClient.addDnsServerLookupMechanism__ogger.fine)

**toolLimitation.reason**

SPARK resolves a virtual call site only for the allocation types in the receiver's points-to set: OnFlyCallGraphBuilder.addType(receiver,...,type,...) is invoked once per abstract object flowing to the receiver and is the sole place that adds virtual edges. The LOGGER receiver is a static field whose value comes from java.util.logging.Logger.getLogger(String); SPARK has no model/summary for this JDK factory and the real 'new Logger(...)' allocation happens inside unmodeled JDK library code (LogManager.demandLogger, reached via Reflection.getCallerClass()). Consequently the return node of getLogger, and thus the static field LOGGER, receives no allocation node, its points-to set is empty, addType never fires for that call site, and no edge to Logger.fine is created. The only hard-coded JDK field allocations in the PAG builder are special cases such as Collections.EMPTY_SET/EMPTY_MAP (empties_as_allocs), nothing for Logger.getLogger. CONFIRMED by annotation/trace: the instrumentation added in OnFlyCallGraphBuilder.processCallSite (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:860) fires exactly at the virtual call site where the receiver is a static-field read of a JDK reference type (LOGGER) invoking a JDK method (Logger.fine); at this site SPARK registers the virtual call via addVirtualCallSite but addType is never driven for the empty-points-to LOGGER receiver, so the edge to Logger.fine is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:860",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582-642",
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:171-179"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) {\n  final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\n  if (rcvrToCallSites != null) { ... virtualCalls.resolve(type, receiver.getType(), ref, ...); cm.addVirtualEdge(...); } }\n// addType is only driven by the receiver's points-to set; LOGGER (from Logger.getLogger) has an empty p2set, so it never runs and Logger.fine is never added."
}
```

**evidence**

- programs/njr/.../src/de/measite/minidns/DNSClient.java:152 — virtual call LOGGER.fine("...") whose receiver is the inherited static field LOGGER (java.util.logging.Logger)
- programs/njr/.../src/de/measite/minidns/AbstractDNSClient.java:42 — LOGGER is defined as 'protected static final Logger LOGGER = Logger.getLogger(AbstractDNSClient.class.getName())', so the receiver object is produced only by the JDK factory Logger.getLogger(String)
- JDK java/util/logging/Logger.java:491-502 — getLogger(String) returns demandLogger(name,null,Reflection.getCallerClass()); the concrete Logger instance is allocated deep inside LogManager.demandLogger (new Logger(...)) and stored/returned through LoggerContext maps and weak references
- DNSClient.java:152 also resolves the sibling calls (StringBuilder.<init>/append/toString and AbstractDNSServerLookupMechanism.getName) because those receivers are a freshly new-ed StringBuilder and the directly-passed dnsServerLookup parameter, which carry concrete allocation nodes; only the LOGGER receiver has an empty points-to set, so only Logger.fine is dropped
