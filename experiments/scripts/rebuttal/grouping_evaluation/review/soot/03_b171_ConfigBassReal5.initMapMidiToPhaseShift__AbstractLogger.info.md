# SOOT #3: `b171_ConfigBassReal5.initMapMidiToPhaseShift__AbstractLogger.info`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **same**
- note: log4j LogManager.getLogger via ServiceLoader/reflective provider, not JUL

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

- edge: `com.my.config.ConfigBassReal5.initMapMidiToPhaseShift()` → `org.apache.logging.log4j.spi.AbstractLogger.info(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_points_to_set_library_factory_receiver`
- full report: [unsoundness_report.json](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b171_ConfigBassReal5.initMapMidiToPhaseShift__AbstractLogger.info/unsoundness_report.json) · run dir: [b171_ConfigBassReal5.initMapMidiToPhaseShift__AbstractLogger](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b171_ConfigBassReal5.initMapMidiToPhaseShift__AbstractLogger.info)

**toolLimitation.reason**

SPARK is an on-the-fly, allocation-site (SPARK/Andersen) points-to call-graph builder: a virtual/interface edge at a call site is created ONLY by OnFlyCallGraphBuilder.addType(receiver, ...), which is invoked once per concrete AllocNode that flows into the receiver's points-to set. The LOG receiver is assigned the result of LogManager.getLogger(), whose concrete AbstractLogger-subtype object is created inside log4j through a LoggerContext provider resolved via ServiceLoader/reflection (ProviderUtil). SPARK builds no allocation edge from that hidden instantiation to the LOG field, so LOG's points-to set is empty. In OnFlyCallGraph.updatedNode(), 'p2set.forall(...)' visits no AllocNode for LOG, addType is never called for this receiver, and no virtual edge to AbstractLogger.info is emitted. The <clinit> targets SPARK did record at this statement come from the class-reference / static-initializer edge mechanism, not from the receiver points-to set, which is why the clinits are present but the concrete info() target is missed. SPARK has no CHA fallback for empty-points-to-set virtual calls. Confirmed via annotation/trace at the interface-invoke call site registered in OnFlyCallGraphBuilder.findReceivers() (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:835, where the site is added via addVirtualCallSite at line 817): the [UNSOUNDNESS] trace fires here for LOG.info(...), proving the call site is seen and recorded in receiverToSites, yet updatedNode()/addType() never run for this empty-points-to-set receiver so VirtualCalls.resolve() is never invoked and no virtual edge to AbstractLogger.info is emitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:167",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:808",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:817",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:835"
 ],
 "codeSnippet": "PointsToSetInternal p2set = vn.getP2Set().getNewSet();\nif (ofcgb.wantTypes(receiver)) {\n  p2set.forall(new P2SetVisitor() { public void visit(Node n) {\n    if (n instanceof AllocNode) ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } }); }\n// LOG's p2set is empty (logger built via log4j ServiceLoader/reflection factory),\n// so addType()->virtualCalls.resolve() never runs and AbstractLogger.info is never added."
}
```

**evidence**

- programs/njr/.../src/com/my/config/ConfigBassReal5.java:13 — static field 'private static Logger LOG = LogManager.getLogger(ConfigBassReal5.class)' declares LOG as the log4j interface type org.apache.logging.log4j.Logger; the concrete logger object is produced inside log4j, not by any 'new' in application code.
- programs/njr/.../src/com/my/config/ConfigBassReal5.java:89 — call site 'LOG.info("mapMidiToPhaseShift initialized")' is an interface invoke on org.apache.logging.log4j.Logger; the runtime receiver is an AbstractLogger subtype whose concrete info(String) target is AbstractLogger.info.
- jar: org/apache/logging/log4j/Logger.class — Logger is an interface; info(...) is abstract, so the call must be resolved via the receiver's runtime type.
- jar: org/apache/logging/log4j/spi/AbstractLogger.class — 'public abstract class AbstractLogger implements ExtendedLogger' provides the concrete 'public void info(String)' body that is the missed dynamic target.
- jar: org/apache/logging/log4j/LogManager.class — getLogger(Class) returns Logger by calling getContext(...).getLogger(name) through the LoggerContext interface (ReflectionUtil.getCallerClass / ProviderUtil / ServiceLoader provider path); the actual AbstractLogger subtype is instantiated deep inside log4j via indirect/reflective/service-loader logic that SPARK cannot connect to the LOG field, leaving LOG's points-to set empty.
