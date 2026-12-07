# SOOT #29: `b33_Demo.main__Constructor.newInstance`

- member program: `Unsafe6` (cats, cross-program)
- representative: `b24_Demo.main__Constructor.newInstance` (group of 10, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: Constructor.newInstance with empty dynamicClasses adds no edge

## Representative

- edge: `cats.tr6.tr.Demo.main([Ljava/lang/String;)` → `java.lang.reflect.Constructor.newInstance([Ljava/lang/Object;)`
- pattern_class: `reflection_constructor_newinstance`
- full report: [unsoundness_report.json](../../../../results_soot_cats/TR6/Soot/SPARK/b24_Demo.main__Constructor.newInstance/unsoundness_report.json) · run dir: [b24_Demo.main__Constructor.newInstance](../../../../results_soot_cats/TR6/Soot/SPARK/b24_Demo.main__Constructor.newInstance)

**toolLimitation.reason**

SPARK uses DefaultReflectionModel.contructorNewInstance() when no reflection log is provided and types-for-invoke is disabled. That method adds edges only when safe-newinstance:true (adds all constructors) or when dynamic classes are explicitly specified via -dynamic-class/-dynamic-dir options. The JCG adapter sets safe-newinstance:false and specifies no dynamic classes, so Scene.dynamicClasses() returns an empty collection and the for-loop over it produces zero edges — the Constructor.newInstance call site is silently left without any callee. Confirmed by annotation/trace at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1121, where the [UNSOUNDNESS] marker fires inside the else-branch of contructorNewInstance() because the for-loop over Scene.v().dynamicClasses() (lines 1104-1113) added no edge for this site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "/home/mohammad/projects/AgenticCGEval/tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:933-935",
  "/home/mohammad/projects/AgenticCGEval/tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1098-1128"
 ],
 "codeSnippet": "case \"java.lang.reflect.Constructor\":\n  if (\"java.lang.Object newInstance(java.lang.Object[])\".equals(methodRef.getSubSignature().getString())) {\n    reflectionModel.contructorNewInstance(source, s);\n  }\n// In DefaultReflectionModel.contructorNewInstance():\n// if (options.safe_newinstance()) { ... allInits() ... }\n// else { for (SootClass cls : Scene.v().dynamicClasses()) { ... } } // empty when no -dynamic-class set"
}
```

**evidence**

- ../programs/cats/TR6/src/main/java/cats/tr6/tr/Demo.java:13 — Demo.class.getConstructor(String.class).newInstance("42") invokes Constructor.newInstance() reflectively on the Demo constructor
- ../programs/cats/TR6/src/main/java/cats/tr6/tr/Demo.java:10 — Demo(String s) constructor is the reflectively instantiated target at runtime

## Group member

- edge: `cats.unsafe6.unsafe.Demo.main(java.lang.String[])` → `java.lang.reflect.Constructor.newInstance(java.lang.Object[])`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../soot/runs/Unsafe6/Soot/SPARK/b33_Demo.main__Constructor.newInstance/unsoundness_report.json) · run dir: [b33_Demo.main__Constructor.newInstance](../../soot/runs/Unsafe6/Soot/SPARK/b33_Demo.main__Constructor.newInstance)

**toolLimitation.reason**

With default SPARK configuration and no reflection trace log, OnFlyCallGraphBuilder installs the TypeBasedReflectionModel, which overrides only methodInvoke and leaves contructorNewInstance delegating to DefaultReflectionModel. DefaultReflectionModel.contructorNewInstance (with safe-newinstance off, the default) creates edges to <init> methods ONLY for classes in Scene.v().dynamicClasses(). That set is populated exclusively from the explicit -dynamic-class/-dynamic-dir/-dynamic-package options (Scene.loadDynamicClasses), which are empty here, so the loop iterates over nothing and no edge to sun.misc.Unsafe.<init>() is ever added. Soot never relates the reflective newInstance call to the concrete sun.misc.Unsafe type requested at Unsafe.class.getDeclaredConstructor(), so the receiver type is not recovered. Confirmed via annotation and trace: the instrumentation inside DefaultReflectionModel.contructorNewInstance (OnFlyCallGraphBuilder.java, method body lines 1098-1130, no-edge-added path confirmed firing at line 1118) emits the [UNSOUNDNESS] marker for this call site, proving the else branch iterates the empty Scene.v().dynamicClasses() set and adds no NEWINSTANCE edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1098-1130 (DefaultReflectionModel.contructorNewInstance; confirmed via annotation/trace \u2014 no-edge-added else branch over empty Scene.v().dynamicClasses() at line 1118)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1138-1156 (TypeBasedReflectionModel does not override contructorNewInstance)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:933-937 (dispatch of Constructor.newInstance to reflectionModel.contructorNewInstance)",
  "tools/soot/src/main/java/soot/Scene.java:1980-2010 (loadDynamicClasses populates dynamicClasses only from -dynamic-class/-dir/-package options)"
 ],
 "codeSnippet": "} else {\n  for (SootClass cls : Scene.v().dynamicClasses()) {   // empty set with default SPARK config\n    for (SootMethod m : cls.getMethods()) {\n      if (\"<init>\".equals(m.getName())) { addEdge(source, s, m, Kind.NEWINSTANCE); }\n    }\n  }  // no reasoning over the reflectively requested sun.misc.Unsafe type => no edge created"
}
```

**evidence**

- programs/cats/Unsafe6/src/main/java/cats/unsafe6/unsafe/Demo.java:14 — Constructor<Unsafe> obtained reflectively via Unsafe.class.getDeclaredConstructor()
- programs/cats/Unsafe6/src/main/java/cats/unsafe6/unsafe/Demo.java:16 — unsafeConstructor.newInstance() reflectively instantiates sun.misc.Unsafe via its private no-arg constructor (bytecode PC 20: invokevirtual java/lang/reflect/Constructor.newInstance([Ljava/lang/Object;)Ljava/lang/Object;)
- programs/cats/Unsafe6/src/main/java/cats/unsafe6/unsafe/Demo.java:20,23 — the reflectively-created Unsafe instance then drives unsafe.objectFieldOffset(...) and unsafe.getObjectVolatile(...), the heap read that aliases the SafeTarget object and feeds target.targetMethod()
- The concrete runtime callee of Constructor.newInstance is sun.misc.Unsafe.<init>(); missing it collapses the whole downstream chain (50 of 86 reachable methods uncovered)
