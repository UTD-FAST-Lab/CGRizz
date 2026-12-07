# SOOT #25: `b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b252_ocalCache.<init>__CacheBuilder$2.get` (group of 15, stratum `b252_ocalCache.<init>__CacheBuilder$2.get`)
- draft verdict: strict **different**, realm **different**
- note: Class.newInstance receiver empty, not bridge method narrowing

## Representative

- edge: `com.google.common.cache.LocalCache.<init>(com.google.common.cache.CacheBuilder,com.google.common.cache.CacheLoader)` → `com.google.common.cache.CacheBuilder$2.get()java.lang.Object`
- pattern_class: `virtual_dispatch_synthetic_bridge_method`
- full report: [unsoundness_report.json](../../../../results_soot_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b252_ocalCache.%3Cinit%3E__CacheBuilder%242.get/unsoundness_report.json) · run dir: [b252_ocalCache.<init>__CacheBuilder$2.get](../../../../results_soot_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b252_ocalCache.%3Cinit%3E__CacheBuilder%242.get)

**toolLimitation.reason**

When SPARK resolves the invokeinterface Supplier.get():java.lang.Object call inside LocalCache.<init>, FastHierarchy.resolveMethod dispatches the receiver type CacheBuilder$2 via getSignaturePolymorphicMethod(name='get', params=[], returnType=java.lang.Object). That routine iterates every get() method of CacheBuilder$2 and, on each name/param match, accepts it when canStoreType(method.getReturnType(), returnType) holds AND then NARROWS the accepted returnType to that method's return type. The covariant method 'get():AbstractCache$StatsCounter' satisfies canStoreType(StatsCounter, Object) and narrows the working returnType to StatsCounter; the synthetic bridge 'get():Object' then no longer satisfies canStoreType(Object, StatsCounter). Consequently resolveMethod returns a SINGLE most-specific concrete target (the covariant get():StatsCounter) and silently discards the synthetic bridge get():Object. Soot collapses the bridge/covariant pair into the one most-specific method, but at the JVM/runtime level the invokeinterface dispatches to the bridge method first, so the dynamic call graph records the bridge as a distinct reachable method that the static graph never adds. CONFIRMED via annotation/trace: the drop manifests in VirtualCalls.resolve at src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:169, where resolveNonSpecial((RefType) t, callee, appOnly) (line 143) returns the single most-specific target and the synthetic bridge whose return type equals the callee's declared return type is never added to the targets set.

**toolLimitation.rootCause**

unsound_approximation

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/FastHierarchy.java:983",
  "src/main/java/soot/FastHierarchy.java:984",
  "src/main/java/soot/FastHierarchy.java:985",
  "src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:143",
  "src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:169"
 ],
 "codeSnippet": "if (method.getParameterTypes().equals(parameterTypes) && canStoreType(method.getReturnType(), returnType)) {\n  candidate = method;\n  returnType = method.getReturnType(); // narrows to covariant return; keeps only the most-specific method, drops the synthetic bridge"
}
```

**evidence**

- extracted_jar/com/google/common/cache/LocalCache.class : LocalCache.<init> PC 157 invokevirtual CacheBuilder.getStatsCounterSupplier():Supplier, PC 160 invokeinterface com.google.common.base.Supplier.get():java.lang.Object — the missed call site; the receiver static type is the interface Supplier and the declared/return signature is get()Ljava/lang/Object;
- extracted_jar/com/google/common/cache/CacheBuilder$2.class : declares TWO get() methods — the synthetic bridge 'public java.lang.Object get()' (which the JVM dispatches to from invokeinterface Supplier.get()Object) and the real covariant 'public AbstractCache$StatsCounter get()'; the bridge body just calls invokevirtual get():StatsCounter
- extracted_jar/com/google/common/cache/CacheBuilder.class : recordStats() sets statsCounterSupplier = CACHE_STATS_COUNTER, and <clinit> allocates 'new CacheBuilder$2()' and stores it into the static field CACHE_STATS_COUNTER, so the points-to set of statsCounterSupplier contains a CacheBuilder$2 object at this site
- extracted_jar/com/strategy/havannah/logic/BddCacheHavannah.class : <init> calls CacheBuilder.newBuilder().recordStats().removalListener(..).build(), enabling stats recording so the live receiver at the Supplier.get() site is the CacheBuilder$2 instance
- missedCallee = CacheBuilder$2.get()Ljava/lang/Object; (the synthetic bridge) while staticCalleesAtSite already contains CacheBuilder$2.get()Lcom/google/common/cache/AbstractCache$StatsCounter; (the covariant typed method) — i.e. SPARK resolved the covariant target but dropped the bridge

## Group member

- edge: `net.madz.test.stochastic.core.AbsScriptEngine.executeScript(net.madz.test.stochastic.core.TestContext, java.lang.annotation.Annotation)` → `net.madz.stochastic.demo.processor.ActionProcessor.doProcess(net.madz.test.stochastic.core.TestContext, net.madz.stochastic.demo.annotations.Action)`
- pattern_class: `reflective_newInstance_then_virtual_dispatch`
- full report: [unsoundness_report.json](../../soot/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/Soot/SPARK/b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess/unsoundness_report.json) · run dir: [b504_AbsScriptEngine.executeScript__ActionProcessor.doProces](../../soot/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/Soot/SPARK/b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess)

**toolLimitation.reason**

SPARK with the default (no reflection log) resolves Class.newInstance() through DefaultReflectionModel.classNewInstance (inherited by TypeBasedReflectionModel), confirmed at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078. That method only iterates Scene.v().dynamicClasses() and, for each, adds an edge to its <init> constructor — it never creates an allocation node for the newInstance() result nor assigns any concrete type to the result local. Scene.v().dynamicClasses() is empty because no reflection log / dynamic-class list is supplied and the concrete class flows from the annotation value() accessor (not a modeled string/class constant). Consequently the receiver local produced by newInstance() (processInstance at AbsScriptEngine.java:36, and iDimension at GlobalDimensionBasedDynamicCase.java:64) has an EMPTY points-to set. SPARK's on-the-fly virtual dispatch at the subsequent invokevirtual/invokeinterface therefore iterates over an empty receiver points-to set and resolves no target, so ActionProcessor.doProcess (and DefaultDimension.setAlias/setEnumType/setPriority) is never added to the call graph. This is the code that runs while SPARK analyzes the CALLER's newInstance() call instruction, not the callee. Confirmed by annotation+trace: the instrumentation at OnFlyCallGraphBuilder.java:1103, placed on the `if (!addedDynamicInit)` empty-dynamicClasses path inside classNewInstance, fired for caller=AbsScriptEngine.executeScript at the newInstance() site, proving the result local is left with no concrete type and the dispatch edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1103"
 ],
 "codeSnippet": "public void classNewInstance(SootMethod source, Stmt s) {\n  if (options.safe_newinstance()) { for (SootMethod tgt : EntryPoints.v().inits()) addEdge(source, s, tgt, Kind.NEWINSTANCE); }\n  else { for (SootClass cls : Scene.v().dynamicClasses()) { SootMethod sm = cls.getMethodUnsafe(sigInit); if (sm != null) addEdge(source, s, sm, Kind.NEWINSTANCE); } }\n  // only adds <init> edges for dynamicClasses(); never assigns a concrete type/allocation to the newInstance() result, so the receiver's points-to set stays empty"
}
```

**evidence**

- src/net/madz/test/stochastic/core/AbsScriptEngine.java:34-35 — processorClass = (Class<? extends AbsScriptEngine>) processor.value(): the concrete processor Class object is obtained reflectively from the Processor annotation accessor, not from a `new` expression
- src/net/madz/test/stochastic/core/AbsScriptEngine.java:36 — processInstance = processorClass.newInstance(): the receiver is created by Class.newInstance(); at runtime its type is ActionProcessor but there is no `new ActionProcessor()` allocation anywhere in the program
- src/net/madz/test/stochastic/core/AbsScriptEngine.java:37 — processInstance.doProcess(context, script): virtual call whose receiver `processInstance` is declared as the abstract AbsScriptEngine and originates solely from the newInstance() result
- bytecode AbsScriptEngine.executeScript PC 82/94 — `invokevirtual java.lang.Class.newInstance()` at PC 82, result stored and checkcast to AbsScriptEngine, then `invokevirtual AbsScriptEngine.doProcess(TestContext, Object)` at PC 94: the dispatch target is driven entirely by the newInstance() result local
- src/net/madz/stochastic/demo/annotations/Action.java:13 — @Processor(ActionProcessor.class) ties the Action annotation to ActionProcessor only inside annotation metadata, which is the sole compile-time link to the concrete class and is never a bytecode allocation
- src/net/madz/stochastic/demo/processor/ActionProcessor.java:8,11 — ActionProcessor extends AbsScriptEngine<Action> and overrides doProcess(TestContext, Action), the dynamically-observed target that is only ever reached via the reflectively-created receiver
- src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:64-67 — the same oracle-grouped pattern: iDimension = dimension.dimensionClass().newInstance() followed by interface calls iDimension.setAlias/setEnumType/setPriority on the reflectively-created receiver (concrete type DefaultDimension), all missed for the identical reason
