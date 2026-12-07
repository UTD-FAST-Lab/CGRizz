# SOOT #13: `b565_Assert.isEquals__Integer.equals`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **different**
- note: JUnit tests reached only via Method.invoke; Integer never reaches isEquals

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

- edge: `org.junit.Assert.isEquals(java.lang.Object, java.lang.Object)` → `java.lang.Integer.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_incomplete_pointsto_via_unmodeled_reflection`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b565_Assert.isEquals__Integer.equals/unsoundness_report.json) · run dir: [b565_Assert.isEquals__Integer.equals](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b565_Assert.isEquals__Integer.equals)

**toolLimitation.reason**

While analyzing the caller isEquals, SPARK resolves the polymorphic invokevirtual Object.equals at line 130 (PC 2) by enumerating the runtime types in the receiver 'expected' points-to set: OnFlyCallGraphBuilder.addType(receiver,...) iterates the receiver's call sites and, for each allocation type present, calls VirtualCalls.resolve(type,...) to add exactly one target method per type. The java.lang.Long type is in the set because its allocation (Long.valueOf inside Assert.assertEquals(String,long,long)) sits on a purely non-reflective, statically-reachable library path, so resolve(type=Long,...) fires and Long.equals is added. The java.lang.Integer type, by contrast, is only ever produced inside the JUnit @Test method bodies (TestMain.testOrderbookTable etc.), and those bodies are reached ONLY through JUnit's reflective dispatch (JUnitCore.runClasses -> Method.invoke -> NativeMethodAccessorImpl.invoke0). With the SPARK configuration used here (cg.spark enabled; rta:false; vta:false; no reflection-log; types-for-invoke off), OnFlyCallGraphBuilder installs DefaultReflectionModel, whose methodInvoke() only logs a warning and adds NO call edge for the Method.invoke() site. Consequently the @Test bodies are never analyzed, their Integer.valueOf/new Integer allocations never propagate into isEquals.expected, addType() is never invoked with type=Integer, VirtualCalls.resolve(type=Integer,...) never fires, and the edge isEquals -> Integer.equals is missed. CONFIRMED by annotation and trace: the limitation manifests in DefaultReflectionModel.methodInvoke() at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1132, where the Method.invoke() site feeding the JUnit @Test bodies is reached but no call edge is added. This is a caller-context limitation: it is the handling of the reflective Method.invoke reachability feeding isEquals (not any analysis of Integer.equals itself) that drops the type, and the Long.equals edge proves the virtual-call hierarchy resolution is not the problem.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1132",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:237",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:126"
 ],
 "codeSnippet": "public void methodInvoke(SootMethod container, Stmt invokeStmt) { if (!warnedAlready(container)) { if (options.verbose()) logger.warn(\"Call to java.lang.reflect.Method: invoke() from \" + container + \"; graph will be incomplete!\"); markWarned(container); } } // DefaultReflectionModel: no edge added -> JUnit @Test bodies never analyzed -> Integer never enters isEquals.expected points-to set, so addType()/617 never calls VirtualCalls.resolve(type=Integer,...) and Integer.equals is dropped"
}
```

**evidence**

- org/junit/Assert.class (in url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8.jar): private static boolean isEquals(Object,Object), line 130, bytecode PC 0-2 => aload_0 (expected); aload_1 (actual); invokevirtual java/lang/Object.equals(Ljava/lang/Object;)Z. The call site is a virtual call whose receiver 'expected' has declared type java.lang.Object, so the resolved target depends entirely on the concrete allocation types in the receiver's points-to set.
- org/junit/Assert.class: assertEquals(String,Object,Object) PC 13-15 => passes parameter 'expected' (declared Object) straight into isEquals(expected, actual); the receiver of the .equals() call therefore inherits the points-to set of 'expected' accumulated (context-insensitively) across EVERY assertEquals caller.
- org/junit/Assert.class: assertEquals(String,long,long) PC 1-9 => boxes both longs via Long.valueOf(J) (allocation sites INSIDE the statically-reachable JUnit library method) before calling assertEquals(String,Object,Object). This non-reflective library boxing path is exactly why SPARK DID resolve isEquals -> java.lang.Long.equals.
- Test/TestMain.class testOrderbookTable() PC 227-250 => Integer.valueOf(100) is created and compared as the 'expected' argument of assertEquals(String,Object,Object) (PC 239-250); likewise PC 66-72 'new Integer(13)' is stored into an Object[] and read back via gui.FinalOrderbookTable.getValueAt(II)Ljava/lang/Object; (PC 247). These Integer allocations live inside the @Test method bodies.
- Trading_Engine/Main.class main([String]) => JUnitCore.runClasses(AllTestSuite.class); the @Test methods (testOrderbookTable, testSignal, testMyBidListSameValue, testMyAskListSameValue, testSV) are NOT called directly — JUnit dispatches them reflectively through java.lang.reflect.Method.invoke -> sun.reflect.NativeMethodAccessorImpl.invoke0, exactly the prefix shown in every boundary trace. Because those bodies are never statically analyzed, their Integer allocations never flow into isEquals.expected, so Integer never enters the receiver points-to set and Integer.equals is omitted while the library-reachable Long.equals is kept.
