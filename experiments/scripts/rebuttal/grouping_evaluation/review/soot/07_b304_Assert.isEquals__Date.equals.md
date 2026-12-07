# SOOT #7: `b304_Assert.isEquals__Date.equals`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **different** Same
- note: JUnit @Test methods reached only via Method.invoke; default reflection no-op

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

- edge: `org.junit.Assert.isEquals(java.lang.Object, java.lang.Object)` → `java.util.Date.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_missing_receiver_type_via_unmodeled_reflective_invoke`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b304_Assert.isEquals__Date.equals/unsoundness_report.json) · run dir: [b304_Assert.isEquals__Date.equals](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b304_Assert.isEquals__Date.equals)

**toolLimitation.reason**

The test methods that construct java.sql.Time expected values are invoked only reflectively by JUnit via java.lang.reflect.Method.invoke(Object,Object[]). Under SPARK with the default reflection model, OnFlyCallGraphBuilder.getImplicitTargets detects the Method.invoke call and delegates to DefaultReflectionModel.methodInvoke (OnFlyCallGraphBuilder.java:1120), which adds NO call-graph edges (it only emits a 'graph will be incomplete' warning). This no-op path is confirmed by annotation/trace: the instrumentation at OnFlyCallGraphBuilder.java:1131 fired for the reflective Method.invoke call site, proving methodInvoke is reached but returns without adding any edge. Consequently the Time.valueOf(...) allocation sites inside the reflectively-reached JUnit tests are not connected through the reflective dispatch, no java.sql.Time/java.util.Date abstract object is propagated into the 'expected' parameter of isEquals, and the Object.equals receiver points-to set at PC 2 never contains a Date-subtype. SPARK resolves the virtual call only to the receiver types it did track (e.g., autoboxed Long), so Date.equals is omitted while Long.equals is kept.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1120",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1131"
 ],
 "codeSnippet": "public void methodInvoke(SootMethod container, Stmt invokeStmt) {\n  if (!warnedAlready(container)) { ... logger.warn(\"Call to java.lang.reflect.Method: invoke()...graph will be incomplete!\"); }\n}  // DefaultReflectionModel adds NO edge for Method.invoke"
}
```

**evidence**

- org/junit/Assert.class (isEquals): PC 2 — invokevirtual java/lang/Object.equals(Ljava/lang/Object;)Z on aload_0 (the 'expected' argument); the concrete callee is decided by the runtime type flowing into isEquals' first parameter.
- target-program/src/Test/MyListTest.java:43,49,50 — testMyBidListSameValue passes Time.valueOf("12:00:00") (a java.sql.Time) as the 'expected' argument to Assert.assertEquals, which forwards it to isEquals.
- target-program/src/Test/MyListTest.java:85,91,92 — testMyAskListSameValue likewise passes java.sql.Time expected values; these are the receivers of Object.equals at the boundary.
- JDK java.sql.Time extends java.util.Date and does NOT override equals(Object); therefore the virtual dispatch on a Time receiver resolves to java.util.Date.equals — the dynamically observed target.
- target-program/src/Trading_Engine/Main.java:13 — main() only calls JUnitCore.runClasses(AllTestSuite.class); the test methods containing the Time.valueOf(...) allocations are never called directly.
- org/junit/runners/model/FrameworkMethod$1.runReflectiveCall (jar): PC 15 — invokevirtual java/lang/reflect/Method.invoke(Object,Object[]) is how JUnit actually invokes each @Test method (matching the reflective-invoke pattern in all five traces: ... -> Method.invoke -> Test.*Same*Value -> Assert.assertEquals -> Assert.isEquals).
- Contrast at the same site: int/long literals in other assertEquals calls are autoboxed to Long/Integer (modeled), so SPARK populates the Object.equals receiver with Long and resolves Long.equals; the java.sql.Time objects produced by the Time.valueOf library factory inside the reflectively-reached tests never reach that receiver's points-to set, so Date.equals is missed.
