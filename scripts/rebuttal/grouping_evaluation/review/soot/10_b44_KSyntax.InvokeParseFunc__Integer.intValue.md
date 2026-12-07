# SOOT #10: `b44_KSyntax.InvokeParseFunc__Integer.intValue`

- member program: `url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **different**
- note: Method.invoke return value not propagated to receiver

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

- edge: `org.KonohaScript.KSyntax.InvokeParseFunc(org.KonohaScript.UntypedNode, java.util.ArrayList, int, int, int)` → `java.lang.Integer.intValue()`
- pattern_class: `reflection_return_value_unmodeled`
- full report: [unsoundness_report.json](../../soot/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/Soot/SPARK/b44_KSyntax.InvokeParseFunc__Integer.intValue/unsoundness_report.json) · run dir: [b44_KSyntax.InvokeParseFunc__Integer.intValue](../../soot/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/Soot/SPARK/b44_KSyntax.InvokeParseFunc__Integer.intValue)

**toolLimitation.reason**

The missed callee's receiver (local 6 / NextId) is defined only by the return value of java.lang.reflect.Method.invoke(). SPARK's reflection models never propagate a points-to set to the return value of a reflective invoke: with no reflection log the DefaultReflectionModel.methodInvoke() merely emits an 'graph will be incomplete' warning and adds nothing, and even the TypeBasedReflectionModel only calls cm.addVirtualEdge(container, stmt, sm, Kind.REFL_INVOKE, null) to add call-graph edges to resolved targets without ever connecting the resolved method's return node to the invoke() result. Consequently the Integer receiver local has an empty points-to set, and the on-the-fly virtual-call resolver in OnFlyCallGraphBuilder, which iterates receiverToSites only per reaching type of the receiver, never fires for the intValue() site, so no edge to java.lang.Integer.intValue() is created. This root cause is CONFIRMED by annotation/trace: the instrumented probe at OnFlyCallGraphBuilder.java:1127 (DefaultReflectionModel.methodInvoke) fires for the KSyntax.InvokeParseFunc invoke() site, showing the model only warns and propagates no points-to set to the reflective return value. (The reflective LookupMethod/invoke also makes InvokeParseFunc's whole body under-modeled, but the specific intValue miss is caused by the unmodeled reflective return value.)

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1127 (DefaultReflectionModel.methodInvoke \u2014 CONFIRMED via annotation/trace: only warns, no edges, no return-value flow)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:416 (addVirtualEdge for REFL_INVOKE adds only call edges, never links the callee return to the invoke() result)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:583 (receiverToSites iterated per reaching receiver type; empty p2set for the intValue receiver means the site is never resolved)"
 ],
 "codeSnippet": "public void methodInvoke(SootMethod container, Stmt invokeStmt) {\n  if (!warnedAlready(container)) {\n    if (options.verbose()) { logger.warn(\"Call to java.lang.reflect.Method: invoke() from \" + container + \"; graph will be incomplete!\"); }\n    markWarned(container);\n  }\n} // no edge, no return-value points-to propagation"
}
```

**evidence**

- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KSyntax.java:101 — `Integer NextId = (Integer)ParseMethod.invoke(ParseObject, UNode, TokenList, BeginIdx, EndIdx, ParseOption);` — the receiver of the missed intValue() call comes entirely from the return value of a reflective java.lang.reflect.Method.invoke call.
- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KSyntax.java:102 — `return NextId.intValue();` — auto-unboxing invokevirtual on the Integer receiver whose points-to set is produced by invoke().
- KSyntax.class bytecode (javap) InvokeParseFunc: PC 71 `invokevirtual java/lang/reflect/Method.invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;`, PC 74 `checkcast java/lang/Integer`, PC 77 `astore 6`, PC 79 `aload 6`, PC 81 `invokevirtual java/lang/Integer.intValue:()I` — confirms the intValue receiver (local 6) is defined solely by the invoke() result.
- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KSyntax.java:74,80 — ParseMethod/TypeMethod are obtained reflectively via KFunc.LookupMethod(...) and later dispatched through Method.invoke(), so the concrete parse-function target and its Integer return are only known at runtime.
