# SOOT #15: `b417_FrameworkMethod.validatePublicVoid__Method.getModifiers`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b95_Striped64$1.run__Field.get` (group of 38, stratum `b95_Striped64$1.run__Field.get`)
- draft verdict: strict **different**, realm **same**
- note: Method from unmodeled getDeclaredMethods native, not getDeclaredFields0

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

- edge: `org.junit.runners.model.FrameworkMethod.validatePublicVoid(boolean, java.util.List)` → `java.lang.reflect.Method.getModifiers()`
- pattern_class: `virtual_dispatch_empty_points_to_on_reflective_object`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b417_FrameworkMethod.validatePublicVoid__Method.getModifiers/unsoundness_report.json) · run dir: [b417_FrameworkMethod.validatePublicVoid__Method.getModifiers](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b417_FrameworkMethod.validatePublicVoid__Method.getModifiers)

**toolLimitation.reason**

The missed call is an invokevirtual on a java.lang.reflect.Method receiver (fMethod). SPARK resolves virtual-call targets on demand: an edge is only materialized when the receiver's points-to set contains an AllocNode, from which a concrete type is extracted and passed to OnFlyCallGraphBuilder.addType(). The Method object stored in fMethod is produced by the native reflection method Class.getDeclaredMethods(), which Soot does not model with any allocation site; therefore fMethod's points-to set is empty. In OnFlyCallGraph.updatedNode the `p2set.forall` loop never visits an AllocNode for this receiver, addType() is never called, and cm.addVirtualEdge() for Method.getModifiers is never reached. This was confirmed by instrumentation at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:829 (inside findReceivers): the annotated trace fires at the native reflective-factory call site (java.lang.Class.getDeclaredMethods/getMethods/getDeclaredMethod/getMethod), confirming the Method receiver originates from an unmodeled native source and is only recorded as a deferred VirtualCallSite via addVirtualCallSite (OnFlyCallGraphBuilder.java:833) with no AllocNode ever flowing in. The sibling call Modifier.isPublic is an invokestatic, which OnFlyCallGraphBuilder.processCallSite resolves eagerly via ie.getMethod()/addEdge() with no points-to requirement — which is exactly why that static target was resolved while the virtual getModifiers target was dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165-174 (updatedNode: only AllocNodes in the receiver p2set trigger ofcgb.addType; an empty set adds nothing)",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582-642 (addType: cm.addVirtualEdge is reached only per supplied allocation type for the receiver)",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:807-833 (findReceivers: InstanceInvokeExpr only registers a deferred VirtualCallSite via addVirtualCallSite at line 833; CONFIRMED by instrumentation at line 829, which fires at the unmodeled native reflective-factory call java.lang.Class.getDeclaredMethods feeding the Method receiver)",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:824-827 (static branch: addEdge(m, s, ie.getMethod()) resolves Modifier.isPublic eagerly, no points-to needed)"
 ],
 "codeSnippet": "p2set.forall(new P2SetVisitor() { public final void visit(Node n) { if (n instanceof AllocNode) { ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } } }); // empty p2set for the reflective Method receiver => addType never called => no Method.getModifiers edge"
}
```

**evidence**

- url4df616fce9_...Trading_Engine_MainJ8.jar!org/junit/runners/model/FrameworkMethod.class — field `final java.lang.reflect.Method fMethod;` is the receiver of the missed call.
- FrameworkMethod.validatePublicVoid bytecode PC 146: `invokevirtual java/lang/reflect/Method.getModifiers:()I` with receiver `this.fMethod` (getfield #2) — this is the missed virtual call site (line 87 / PC 146).
- FrameworkMethod.validatePublicVoid bytecode PC 89 and PC 149: `invokestatic java/lang/reflect/Modifier.isPublic:(I)Z` — a STATIC call in the same method; this is the callee the tool DID resolve, confirming the body was analyzed.
- FrameworkMethod.<init>(java.lang.reflect.Method) PC 6: `putfield fMethod` — fMethod is only ever assigned from the constructor parameter.
- org/junit/runners/model/TestClass.class PC 88: `invokevirtual java/lang/Class.getDeclaredMethods:()[Ljava/lang/reflect/Method;` then PC 122 `new FrameworkMethod` / `invokespecial FrameworkMethod.<init>(Method)` — the Method object flowing into fMethod originates from the native/JVM-internal reflection call Class.getDeclaredMethods(), which has no Soot allocation model, so no AllocNode flows to fMethod.
