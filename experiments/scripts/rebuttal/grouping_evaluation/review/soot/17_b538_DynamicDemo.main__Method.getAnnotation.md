# SOOT #17: `b538_DynamicDemo.main__Method.getAnnotation`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b95_Striped64$1.run__Field.get` (group of 38, stratum `b95_Striped64$1.run__Field.get`)
- draft verdict: strict **different**, realm **same**
- note: getDeclaredMethods0 native unmodeled (rep: getDeclaredFields0); Method receiver empty

## Representative

- edge: `com.google.common.cache.Striped64$1.run()sun.misc.Unsafe` → `java.lang.reflect.Field.get(java.lang.Object)java.lang.Object`
- pattern_class: `reflection_via_unmodeled_native_getDeclaredFields`
- full report: [unsoundness_report.json](../../../../results_soot_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b95_Striped64%241.run__Field.get/unsoundness_report.json) · run dir: [b95_Striped64$1.run__Field.get](../../../../results_soot_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/Soot/SPARK/b95_Striped64%241.run__Field.get)

**toolLimitation.reason**

SPARK resolves the virtual invoke 'Field.get' on-the-fly from the points-to set of the receiver f. The receiver f is an element of the Field[] array returned by Class.getDeclaredFields(), which in JDK 8 is backed by the native method getDeclaredFields0(boolean). SPARK simulates JDK natives through NativeMethodDriver/JavaLangClassNative, but that simulation only models getFields0(int), getField0(String,int), getMethods0(int), getConstructors0(int), getDeclaredClasses0() and getDeclaredConstructors0(boolean); it has NO model for getDeclaredFields0(boolean). The unmodeled native therefore falls through JavaLangClassNative's else-branch to NativeMethodClass.defaultMethod(), which performs no side effect. Consequently the returned Field[] and its elements receive no abstract allocation node and the receiver f has an empty points-to set. The reflective virtual call site is recorded by SPARK in OnFlyCallGraphBuilder.addVirtualCallSite (src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:793, confirmed by annotation/trace), but because the receiver's points-to set stays empty, OnFlyCallGraph.updatedNode -> addType is never driven for this site: addType is invoked only for AllocNodes in the receiver's p2set, and with an empty p2set no type is ever fed, so VirtualCalls.resolve never runs and no java.lang.reflect.Field.get target edge is added while analyzing Striped64$1.run().

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:793",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:128",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45",
  "src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165"
 ],
 "codeSnippet": "} else { defaultMethod(method, thisVar, returnVar, params); return; }  // JavaLangClassNative: getDeclaredFields0(boolean) is not in the dispatch chain, so the returned Field[] gets no abstract object -> receiver f has empty p2set -> in OnFlyCallGraph.updatedNode 'p2set.forall(... ofcgb.addType(...))' never fires -> Field.get edge omitted"
}
```

**evidence**

- extracted_jar/com/google/common/cache/Striped64$1.class:333 (LineNumberTable line 333, PC 4) — k.getDeclaredFields() : invokevirtual java/lang/Class.getDeclaredFields:()[Ljava/lang/reflect/Field; ; this is Guava's Striped64.getUnsafe() PrivilegedExceptionAction that iterates over sun.misc.Unsafe.class fields to obtain the Unsafe singleton
- extracted_jar/com/google/common/cache/Striped64$1.class:334 (PC 27..30) — f.setAccessible(true): invokevirtual java/lang/reflect/Field.setAccessible:(Z)V on each array element f, where f is loaded via aaload from the Field[] returned by getDeclaredFields()
- extracted_jar/com/google/common/cache/Striped64$1.class:335 (PC 33..36) — the missed call site: 'aload 5; aconst_null; invokevirtual #5 java/lang/reflect/Field.get:(Ljava/lang/Object;)Ljava/lang/Object;' — a virtual invoke whose receiver f is an element of the Field[] array from the native getDeclaredFields()
- JDK /opt/jdk8u342-b07 java.lang.Class.getDeclaredFields() is backed by the native method 'private native java.lang.reflect.Field[] getDeclaredFields0(boolean)', so the Field[] (and its elements) are produced entirely inside an unmodeled JNI native method

## Group member

- edge: `net.madz.test.stochastic.core.impl.DynamicDemo.main(java.lang.String[])` → `java.lang.reflect.Method.getAnnotation(java.lang.Class)`
- pattern_class: `reflection_unmodeled_api_empty_points_to`
- full report: [unsoundness_report.json](../../soot/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/Soot/SPARK/b538_DynamicDemo.main__Method.getAnnotation/unsoundness_report.json) · run dir: [b538_DynamicDemo.main__Method.getAnnotation](../../soot/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/Soot/SPARK/b538_DynamicDemo.main__Method.getAnnotation)

**toolLimitation.reason**

The Method objects returned by Class.getDeclaredMethods() are created inside the native method java.lang.reflect.Method[] getDeclaredMethods0(boolean), which has no bytecode body for SPARK to analyze. SPARK's native-method simulation (JavaLangClassNative) has NO case for getDeclaredMethods0; its dispatch switch only models getMethods0(int), so the call falls through to defaultMethod() and allocates no java.lang.reflect.Method object. Consequently the array local declaredMethods and the loop variable m receive an empty points-to set. In the on-the-fly call graph builder, OnFlyCallGraphBuilder.findReceivers (OnFlyCallGraphBuilder.java:838, confirmed by annotation+trace) registers the instance-invoke on the Method receiver as a virtual call site (addVirtualCallSite), and OnFlyCallGraphBuilder.addType(receiver, ..., type, ...) — which resolves and adds virtual edges — is invoked once per concrete allocation type in the receiver's points-to set. With m's points-to set empty, addType never fires for the Method.getAnnotation call site registered at OnFlyCallGraphBuilder.java:838, so the virtual call resolves to zero targets and the edge main -> Method.getAnnotation is omitted. (Even the modeled sibling getMethods0 would be insufficient here: unlike getDeclaredConstructors0, its model assigns only the array object to the return var and never assigns a Method object to the array element via arrayElementOf, so array elements would still be empty.)

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:128",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:324",
  "tools/soot/src/main/java/soot/jimple/spark/pag/MethodPAG.java:252",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:838"
 ],
 "codeSnippet": "} else { defaultMethod(method, thisVar, returnVar, params); return; } // JavaLangClassNative: no case for getDeclaredMethods0(boolean) -> no Method object allocated -> receiver m has empty points-to set -> addType() never resolves getAnnotation"
}
```

**evidence**

- programs/njr/.../src/net/madz/test/stochastic/core/impl/DynamicDemo.java:19 — Method[] declaredMethods = DynamicDemo.class.getDeclaredMethods(); the Method[] originates from a reflective JDK API
- programs/njr/.../src/net/madz/test/stochastic/core/impl/DynamicDemo.java:20 — for(final Method m : declaredMethods) iterates the reflectively-obtained array; m has static declared type java.lang.reflect.Method
- programs/njr/.../src/net/madz/test/stochastic/core/impl/DynamicDemo.java:21 — m.getAnnotation(DynamicCase.class) is an invokevirtual on the Method receiver m (the missed edge)
- DynamicDemo.class main() bytecode PC 2 invokevirtual java/lang/Class.getDeclaredMethods:()[Ljava/lang/reflect/Method; ; PC 30 invokevirtual java/lang/reflect/Method.getAnnotation:(Ljava/lang/Class;)Ljava/lang/annotation/Annotation; — receiver local 5 (m) is loaded from the array element at PC 23 (aaload)
- JDK8 java.lang.Class.getDeclaredMethods() -> privateGetDeclaredMethods(boolean) -> native getDeclaredMethods0(boolean) : the concrete java.lang.reflect.Method instances are created inside this native method, so no bytecode allocation site exists for the analysis to observe
