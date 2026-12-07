# SOOT #5: `b245_BlockJUnit4ClassRunner.getExpectedException__$Proxy6.expected`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **different**
- note: annotation dynamic proxy $Proxy6 for Test.expected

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

- edge: `org.junit.runners.BlockJUnit4ClassRunner.getExpectedException(org.junit.Test)` → `com.sun.proxy.$Proxy6.expected()`
- pattern_class: `dynamic_proxy_annotation_invocation`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b245_BlockJUnit4ClassRunner.getExpectedException__%24Proxy6.expected/unsoundness_report.json) · run dir: [b245_BlockJUnit4ClassRunner.getExpectedException__$Proxy6.ex](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b245_BlockJUnit4ClassRunner.getExpectedException__%24Proxy6.expected)

**toolLimitation.reason**

SPARK resolves the invokeinterface Test.expected() at the caller by propagating the receiver local's points-to set and, for each concrete Type added, calling VirtualCalls.resolve to find a target. Points-to types come only from AllocNodes, which SPARK creates from explicit NewExpr/NewArrayExpr bytecode and a small hardcoded set of library stubs. The com.sun.proxy.$Proxy6 class is synthesized at runtime by Proxy.newProxyInstance and has no allocation site or bytecode on the classpath, and SPARK has no model for Proxy.newProxyInstance. Therefore no proxy type ever enters the Test receiver's points-to set, OnFlyCallGraphBuilder.addType is never invoked with a proxy type, VirtualCalls.resolve is never asked to resolve against $Proxy6, and the edge to $Proxy6.expected is omitted. Confirmed by instrumentation at OnFlyCallGraphBuilder.findReceivers (soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:831): the annotation-interface receiver (org.junit.Test, which extends java.lang.annotation.Annotation) is observed at the call site, but no proxy AllocNode/type is ever propagated into its points-to set, so the $Proxy6.expected edge is never added.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tool-src/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:831",
  "tool-src/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803",
  "tool-src/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:364"
 ],
 "codeSnippet": "// addType(receiver, ...) fires once per concrete Type in the receiver's points-to set:\nvirtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly);\n// but types come only from AllocNodes of explicit NewExpr bytecode:\nfinal public void caseNewExpr(NewExpr ne) { setResult(pag.makeAllocNode(ne, ne.getType(), method)); }\n// no NewExpr/AllocNode exists for the runtime-generated com.sun.proxy.$Proxy6, so addType is never called with the proxy type"
}
```

**evidence**

- jar:org/junit/runners/BlockJUnit4ClassRunner.class getExpectedException(org.junit.Test):PC5 — invokeinterface org/junit/Test.expected:()Ljava/lang/Class; on an org.junit.Test interface receiver (also at PC19)
- jar:org/junit/Test.class — 'public interface org.junit.Test extends java.lang.annotation.Annotation' with abstract method 'Class<? extends Throwable> expected()'; annotation interfaces are never implemented by a classpath class
- JDK runtime behavior — FrameworkMethod.getAnnotation(Test.class) returns a java.lang.reflect.Proxy instance (com.sun.proxy.$Proxy6) created by sun.reflect.annotation.AnnotationParser via Proxy.newProxyInstance, backed by sun.reflect.annotation.AnnotationInvocationHandler; test.expected() dispatches through that proxy, so the concrete runtime receiver type is $Proxy6, which has no bytecode on the analysis classpath
