# SOOT #26: `b129_ArgReflect.getStringArray__Method.invoke`

- member program: `url27db8982cd_leohinterlang_argFace_tgz-pJ8-com_fidelis_argface_ArgSampleJ8` (njr, cross-program)
- representative: `b24_Demo.caller__Method.invoke` (group of 14, stratum `b24_Demo.caller__Method.invoke`)
- draft verdict: strict **same**, realm **same**
- note: DefaultReflectionModel.methodInvoke no-op, types-for-invoke off

## Representative

- edge: `cats.tr2.tr.Demo.caller()` → `java.lang.reflect.Method.invoke(java.lang.Object, java.lang.Object[])`
- pattern_class: `reflection_method_invoke`
- full report: [unsoundness_report.json](../../../../results_soot_cats/TR2/Soot/SPARK/b24_Demo.caller__Method.invoke/unsoundness_report.json) · run dir: [b24_Demo.caller__Method.invoke](../../../../results_soot_cats/TR2/Soot/SPARK/b24_Demo.caller__Method.invoke)

**toolLimitation.reason**

SPARK is configured without the 'types-for-invoke' option (default false) and without a reflection log, so the DefaultReflectionModel is selected. Its methodInvoke() implementation (confirmed by annotation/trace at OnFlyCallGraphBuilder.java:1121, inside DefaultReflectionModel.methodInvoke at lines 1120-1128) emits only a warning and adds no call-graph edges at the Method.invoke() call site, leaving the edge Demo.caller -> Method.invoke (and all transitively reachable methods) absent from the call graph.

**toolLimitation.rootCause**

design_decision

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:233-238",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1120-1128"
 ],
 "codeSnippet": "if (options.reflection_log() == null || options.reflection_log().length() == 0) {\n  if (options.types_for_invoke() && new SparkOptions(...).enabled()) {\n    this.reflectionModel = new TypeBasedReflectionModel();\n  } else {\n    this.reflectionModel = new DefaultReflectionModel(); // selected when types-for-invoke=false (default)\n  }\n}\n// DefaultReflectionModel.methodInvoke:\npublic void methodInvoke(SootMethod container, Stmt invokeStmt) {\n  if (!warnedAlready(container)) {\n    logger.warn(\"Call to java.lang.reflect.Method: invoke() from \" + container + \"; graph will be incomplete!\");\n    markWarned(container);\n  }\n  // no edge is added\n}"
}
```

**evidence**

- /home/mohammad/projects/AgenticCGEval/programs/cats/TR2/src/main/java/cats/tr2/tr/Demo.java:14 — Demo.class.getDeclaredMethod("target").invoke(this) invokes Method.invoke() via a reflective call chain
- /home/mohammad/projects/AgenticCGEval/programs/cats/TR2/src/main/java/cats/tr2/tr/Demo.java:7 — Demo.target() is the concrete method dynamically dispatched to via Method.invoke()

## Group member

- edge: `com.fidelis.argface.ArgReflect.getStringArray(java.lang.reflect.Method, boolean)` → `java.lang.reflect.Method.invoke(java.lang.Object, java.lang.Object[])`
- pattern_class: `reflection`
- full report: [unsoundness_report.json](../../soot/runs/url27db8982cd_leohinterlang_argFace_tgz-pJ8-com_fidelis_argface_ArgSampleJ8/Soot/SPARK/b129_ArgReflect.getStringArray__Method.invoke/unsoundness_report.json) · run dir: [b129_ArgReflect.getStringArray__Method.invoke](../../soot/runs/url27db8982cd_leohinterlang_argFace_tgz-pJ8-com_fidelis_argface_ArgSampleJ8/Soot/SPARK/b129_ArgReflect.getStringArray__Method.invoke)

**toolLimitation.reason**

The SPARK configuration used (cg.spark enabled:true, rta:false, vta:false, simulate-natives:true) does not set the cg phase option 'types-for-invoke'. In OnFlyCallGraphBuilder the reflection model is chosen at construction: TypeBasedReflectionModel (which would use points-to/reachable-type information to resolve the real invoke targets via addInvokeCallSite) is only instantiated when options.types_for_invoke() is true AND spark is enabled; otherwise DefaultReflectionModel is used. While Soot analyzes the caller getStringArray and iterates its statements in getImplicitTargets, the statement getter.invoke(object) matches declaring class java.lang.reflect.Method with sub-signature 'java.lang.Object invoke(java.lang.Object,java.lang.Object[])', so it dispatches to reflectionModel.methodInvoke(source, s). DefaultReflectionModel.methodInvoke() is a no-op that merely emits a 'graph will be incomplete' warning and adds no call-graph edge. Consequently no edge is recorded at this call site at all — neither the edge to java.lang.reflect.Method.invoke itself nor the edges to the 39 methods reflectively reachable through it. The 'Object.<clinit>' seen statically is only an unrelated clinit edge, not the reflective dispatch. Annotation and trace instrumentation confirm this limitation at the DefaultReflectionModel.methodInvoke no-op in OnFlyCallGraphBuilder.java:1127, which is reached for the reflective call site and adds no call-graph edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:234",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:922-926",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1127 (confirmed: DefaultReflectionModel.methodInvoke no-op site)"
 ],
 "codeSnippet": "public void methodInvoke(SootMethod container, Stmt invokeStmt) {\n  if (!warnedAlready(container)) {\n    if (options.verbose()) { logger.warn(\"Call to java.lang.reflect.Method: invoke() from \" + container + \"; graph will be incomplete!\"); }\n    markWarned(container);\n  }\n} // DefaultReflectionModel: no edge added for Method.invoke"
}
```

**evidence**

- programs/njr/url27db8982cd_leohinterlang_argFace_tgz-pJ8-com_fidelis_argface_ArgSampleJ8/src/com/fidelis/argface/ArgReflect.java:154 — getStringArray(Method getter, boolean newlines) receives a java.lang.reflect.Method as a parameter
- programs/njr/url27db8982cd_leohinterlang_argFace_tgz-pJ8-com_fidelis_argface_ArgSampleJ8/src/com/fidelis/argface/ArgReflect.java:157 — String[] array = (String[]) getter.invoke(object); this is the reflective java.lang.reflect.Method.invoke call site (PC 11) and is itself the missed edge (caller -> Method.invoke), not merely the edge to the concrete reflective target
- programs/njr/url27db8982cd_leohinterlang_argFace_tgz-pJ8-com_fidelis_argface_ArgSampleJ8/src/com/fidelis/argface/ArgReflect.java:81-98 — getString(String name) obtains the Method object via reflective lookup and forwards it to getStringArray, so at the invoke site the receiver is a java.lang.reflect.Method value, which is exactly the shape Soot matches in getImplicitTargets before delegating to the reflection model
