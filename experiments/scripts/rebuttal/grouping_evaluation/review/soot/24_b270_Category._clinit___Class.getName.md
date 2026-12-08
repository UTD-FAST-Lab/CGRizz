# SOOT #24: `b270_Category.<clinit>__Class.getName`

- member program: `urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8` (njr, cross-program)
- representative: `b22_oader.getResource__Class.getClassLoader` (group of 16, stratum `b22_oader.getResource__Class.getClassLoader`)
- draft verdict: strict **same**, realm **same**
- note: Class.forName result in synthetic class$ gets no points-to object

## Representative

- edge: `org.apache.log4j.helpers.Loader.getResource(java.lang.String)` → `java.lang.Class.getClassLoader()`
- pattern_class: `virtual_dispatch_on_class_literal_via_synthetic_class_dollar`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/Soot/SPARK/b22_oader.getResource__Class.getClassLoader/unsoundness_report.json) · run dir: [b22_oader.getResource__Class.getClassLoader](../../../../results_soot_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/Soot/SPARK/b22_oader.getResource__Class.getClassLoader)

**toolLimitation.reason**

SPARK's PAG builder in MethodNodeFactory.handleStmt guards ALL invoke-containing statements behind a `types_for_invoke` option check. When `types_for_invoke` is false (the default, not set in the SPARK configuration used here), the method returns immediately for any statement that contains an invoke expression, including the assignment `$r = staticinvoke Class.forName(...)` inside the synthetic `class$` helper. Because no ClassConstantNode is ever created for the `java.lang.Class` object returned by `class$`, the points-to set of the receiver local in the `getClassLoader()` virtual call site remains empty throughout propagation. OnFlyCallGraph.updatedNode therefore never calls addType for that receiver, the VirtualCallSite registered by findReceivers for `Class.getClassLoader` is never dispatched, and the edge is never added to the call graph. CONFIRMED by annotation+trace: instrumentation placed at the early-return guard in MethodNodeFactory.handleStmt (MethodNodeFactory.java:150 in annotated_sa_tool) fired with the [UNSOUNDNESS] marker for the virtual_dispatch_on_class_literal_via_synthetic_class_dollar pattern, observing the skipped `<class literal>.getClassLoader()` virtual invoke in the caller exactly as the `types_for_invoke()`-off branch returns, verifying that this is the code site where the edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:150",
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:442"
 ],
 "codeSnippet": "if (s.containsInvokeExpr()) {\n  if (!pag.getCGOpts().types_for_invoke()) {\n    return;  // skips all invoke-containing stmts, incl. Class.forName inside class$\n  }\n  // only Class.forName(StringConstant) is then handled; class$(String) is not\n  if (v.getArgCount()==1 && v.getArg(0) instanceof StringConstant && ref.name().equals(\"forName\") ...)"
}
```

**evidence**

- programs/xcorpus/log4j-1.2.16/log4j-1.2.16-sources/apache-log4j-1.2.16/src/main/java/org/apache/log4j/helpers/Loader.java:106 — source-level expression `Loader.class.getClassLoader()` compiles (with Java target < 1.5) to the pre-Java5 class-literal idiom
- jar:org/apache/log4j/helpers/Loader.class PC 66-87 — bytecode emits a synthetic static field `class$org$apache$log4j$helpers$Loader:Ljava/lang/Class;` and a synthetic helper `class$(Ljava/lang/String;)Ljava/lang/Class;` that calls `Class.forName`; the field is lazily initialised at PC 72-78 via the helper, then the resulting `java.lang.Class` object (either from the helper or read back from the field at PC 84) is used as the receiver of `invokevirtual #23 java/lang/Class.getClassLoader` at PC 87
- jar:org/apache/log4j/helpers/Loader.class — constant pool entry #22 = Loader.class$, #23 = java/lang/Class.getClassLoader, confirming the two distinct call sites: a static invoke to `class$` (resolved by SA) and a virtual invoke to `Class.getClassLoader` (missed by SA)

## Group member

- edge: `org.apache.log4j.Category.<clinit>()` → `java.lang.Class.getName()`
- pattern_class: `reflection_class_object_virtual_dispatch`
- full report: [unsoundness_report.json](../../soot/runs/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/Soot/SPARK/b270_Category.%3Cclinit%3E__Class.getName/unsoundness_report.json) · run dir: [b270_Category.<clinit>__Class.getName](../../soot/runs/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/Soot/SPARK/b270_Category.%3Cclinit%3E__Class.getName)

**toolLimitation.reason**

The getName() receiver is the java.lang.Class object returned by Class.forName() (via the synthetic class$ bridge). SPARK/Soot's reflection model (DefaultReflectionModel.classForName) only adds CLINIT edges to the loaded class's static initializers; it never allocates a points-to object for the java.lang.Class instance returned by forName, nor binds that return value to the receiver local. Because this is a forName() result and not a bytecode ClassConstant (ldc class) literal, MethodNodeFactory.caseClassConstant is never triggered either. As a result the receiver local of the invokevirtual Class.getName() has an empty points-to set, so OnFlyCallGraphBuilder.addType is never invoked with a concrete type for that receiver and the virtual-call resolution loop never fires, omitting the edge to Class.getName(). Confirmed via annotation/trace at OnFlyCallGraphBuilder.getImplicitTargets, the java.lang.Class case (OnFlyCallGraphBuilder.java:943 in the instrumented tool): this switch has no reflection hook for java.lang.Class.getName (only Method.invoke, Class.newInstance, Constructor.newInstance, Class.forName are special-cased), so the else branch for virtual java.lang.Class.* methods falls through without synthesizing any edge, and no edge to Class.getName() is created directly.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:943 (confirmed: getImplicitTargets java.lang.Class case else-branch \u2014 no hook for virtual java.lang.Class.getName)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1044",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:616",
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:251"
 ],
 "codeSnippet": "public void classForName(SootMethod source, Stmt s) { ... if (className instanceof StringConstant) { constantForName(cls, source, s); } ... } // only adds CLINIT edges; no java.lang.Class points-to object created for the forName() return, so getName() receiver stays empty and its virtual edge is never resolved"
}
```

**evidence**

- programs/njr/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8.jar!org/apache/log4j/Category.class — <clinit> PC 21: invokevirtual java/lang/Class.getName()Ljava/lang/String; whose receiver is the Class object produced by the class$ bridge (or read from static field class$org$apache$log4j$Category)
- Category.<clinit> PC 6-12: ldc "org.apache.log4j.Category"; invokestatic class$(Ljava/lang/String;)Ljava/lang/Class; then putstatic class$org$apache$log4j$Category — the javac '.class' literal desugaring for pre-1.5 bytecode
- Category.class$(String) PC 1: invokestatic java/lang/Class.forName(Ljava/lang/String;)Ljava/lang/Class; — the receiver of getName() ultimately originates from a reflective Class.forName() return value, not from a bytecode ClassConstant (ldc class) literal
