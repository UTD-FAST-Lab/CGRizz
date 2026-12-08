# SOOT #8: `b38_ConfigDrums.initMapPhaseShiftToEof__AbstractLogger.info`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **same**
- note: log4j LogManager.getLogger reflectively created factory, not JUL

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

- edge: `com.my.config.ConfigDrums.initMapPhaseShiftToEof()` → `org.apache.logging.log4j.spi.AbstractLogger.info(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_pointsto_reflective_receiver`
- full report: [unsoundness_report.json](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b38_ConfigDrums.initMapPhaseShiftToEof__AbstractLogger.info/unsoundness_report.json) · run dir: [b38_ConfigDrums.initMapPhaseShiftToEof__AbstractLogger.info](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b38_ConfigDrums.initMapPhaseShiftToEof__AbstractLogger.info)

**toolLimitation.reason**

SPARK builds the call graph on-the-fly purely from points-to sets: a virtual/interface call is only resolved to a target when an AllocNode flows into the receiver's points-to set. The LOG receiver's concrete logger is produced deep inside log4j's reflectively-instantiated LoggerContextFactory/LoggerContext (Class.newInstance in LogManager.<clinit>), so no concrete AbstractLogger-subclass allocation ever reaches LOG. The receiver's points-to set is therefore empty, OnFlyCallGraph.updatedNode never invokes ofcgb.addType for it, VirtualCalls.resolve is never called for this site, and no edge to AbstractLogger.info is created. SPARK provides no CHA fallback for receivers with an empty points-to set. Confirmed by annotation/trace: the interface-invoke call site LOG.info(...) is registered in OnFlyCallGraphBuilder.findReceivers (src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:837, the instrumentation point inside findReceivers) via addVirtualCallSite, but because the receiver's points-to set never gains an AllocNode, resolution of this site to AbstractLogger.info never fires.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165-174",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-839 (findReceivers; confirmed instrumentation site at line 837)"
 ],
 "codeSnippet": "p2set.forall(new P2SetVisitor() { public void visit(Node n) { if (n instanceof AllocNode) { ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } } }); // empty p2set => addType/VirtualCalls.resolve never run => no edge"
}
```

**evidence**

- src/com/my/config/ConfigDrums.java:13 — static field 'LOG' declared with interface type org.apache.logging.log4j.Logger, initialized via LogManager.getLogger(ConfigDrums.class)
- src/com/my/config/ConfigDrums.java:85 — LOG.info("mapPhaseShiftToEof initialized") is an interface-invoke on receiver LOG whose runtime object is a concrete subclass of org.apache.logging.log4j.spi.AbstractLogger
- jar:org/apache/logging/log4j/LogManager.class — getLogger(Class) obtains a LoggerContext via getContext() then calls LoggerContext.getLogger(String) returning ExtendedLogger; the concrete logger object is never allocated by a 'new' in reachable application code
- jar:org/apache/logging/log4j/LogManager.class <clinit> (bytecode PC 31/52) — the static 'factory' field (type LoggerContextFactory) is populated reflectively via LoaderUtil.loadClass(String) + Class.newInstance(), so the context factory, the LoggerContext, and the concrete AbstractLogger subclass are all created reflectively
- jar:org/apache/logging/log4j/spi/AbstractLogger.class — info(String) has a concrete body here (it is abstract in the Logger interface); resolving the edge requires knowing the receiver is an AbstractLogger subclass, information SPARK never obtains
