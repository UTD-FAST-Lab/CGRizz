# SOOT #33: `b411_ConstructorConstructor.newDefaultConstructor__AccessibleObject.setAccessible`

- member program: `url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8` (njr, cross-program)
- representative: `b110_Demo.main__AccessibleObject.setAccessible` (group of 8, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: Constructor from getDeclaredConstructor not propagated to receiver

## Representative

- edge: `cats.unsafe1.unsafe.Demo.main([Ljava/lang/String;)` → `java.lang.reflect.AccessibleObject.setAccessible(boolean)`
- pattern_class: `virtual_dispatch_on_library_receiver_with_empty_pts`
- full report: [unsoundness_report.json](../../../../results_soot_cats/Unsafe1/Soot/SPARK/b110_Demo.main__AccessibleObject.setAccessible/unsoundness_report.json) · run dir: [b110_Demo.main__AccessibleObject.setAccessible](../../../../results_soot_cats/Unsafe1/Soot/SPARK/b110_Demo.main__AccessibleObject.setAccessible)

**toolLimitation.reason**

SPARK's points-to propagation leaves the local variable `unsafeConstructor` (type java.lang.reflect.Constructor) with an empty points-to set after analysis. The Constructor object is produced inside the JDK via the native method getDeclaredConstructors0, modeled by JavaLangClassNative.java_lang_Class_getDeclaredConstructors0 as an abstract object. However, to reach `unsafeConstructor` in Demo.main, this abstract object must propagate through the JDK's non-trivial getDeclaredConstructor wrapper (involving ReflectionData caching, array allocation, and element extraction). SPARK's PAG does not precisely track this multi-step inter-procedural flow from the native model result through JDK internals. The missed edge manifests concretely in OnFlyCallGraphBuilder.findReceivers (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:826, confirmed via instrumentation/trace): the setAccessible virtual call site on the java.lang.reflect.Constructor receiver is registered here via addVirtualCallSite, but because SPARK runs on-the-fly, a virtual target is only emitted when a type flows into the receiver local through addType(); with an empty points-to set for `unsafeConstructor`, addType() is never invoked for this site and it resolves to zero targets. The two-phase CG rebuilding step (CallGraphBuilder(pag).build() in SparkTransformer) therefore produces no virtual call targets for the setAccessible call site, resulting in the edge to AccessibleObject.setAccessible being entirely absent from the computed call graph.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:826",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:397-403",
  "tools/soot/src/main/java/soot/jimple/spark/SparkTransformer.java:164-167",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java:196-204"
 ],
 "codeSnippet": "// JavaLangClassNative.java:397-403 \u2014 native model only flows abstract Constructor into an array;\n// the downstream JDK wrapper (getDeclaredConstructor) must be traversed to reach the caller's lhs\npublic void java_lang_Class_getDeclaredConstructors0(...) {\n    AbstractObject array = Environment.v().getArrayConstructor();\n    AbstractObject cons = Environment.v().getConstructorObject();  // type = RefType(Constructor)\n    helper.assignObjectTo(returnVar, array);\n    helper.assignObjectTo(helper.arrayElementOf(returnVar), cons);  // element in array, not directly to lhs\n}"
}
```

**evidence**

- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:14 — Constructor<Unsafe> unsafeConstructor = Unsafe.class.getDeclaredConstructor(); — result of a JDK reflective API call stored in local variable
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:15 — unsafeConstructor.setAccessible(true); — virtual call on the Constructor receiver; setAccessible(boolean) is declared in AccessibleObject, not in Constructor
- programs/cats/Unsafe1/Unsafe1.jar bytecode offset 6 — invokevirtual java/lang/Class.getDeclaredConstructor:([Ljava/lang/Class;)Ljava/lang/reflect/Constructor; — returns Constructor object via JDK-internal chain involving native getDeclaredConstructors0
- programs/cats/Unsafe1/Unsafe1.jar bytecode offset 12 — invokevirtual java/lang/reflect/Constructor.setAccessible:(Z)V — virtual call site that SPARK produces no targets for; the constant pool uses the static receiver type Constructor even though the method is inherited from AccessibleObject

## Group member

- edge: `com.google.gsoncode.internal.ConstructorConstructor.newDefaultConstructor(java.lang.Class)` → `java.lang.reflect.AccessibleObject.setAccessible(boolean)`
- pattern_class: `reflection_virtual_dispatch_on_unmodeled_jdk_return_value`
- full report: [unsoundness_report.json](../../soot/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/Soot/SPARK/b411_ConstructorConstructor.newDefaultConstructor__AccessibleObject.setAccessible/unsoundness_report.json) · run dir: [b411_ConstructorConstructor.newDefaultConstructor__Accessibl](../../soot/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/Soot/SPARK/b411_ConstructorConstructor.newDefaultConstructor__AccessibleObject.setAccessible)

**toolLimitation.reason**

The receiver of the setAccessible call is the value returned by Class.getDeclaredConstructor(...). SPARK's on-fly call graph is driven entirely by points-to flow: the virtual call site for setAccessible is registered in OnFlyCallGraphBuilder.findReceivers (confirmed by annotation at OnFlyCallGraphBuilder.java:838, where the setAccessible invoke on a java.lang.reflect.Constructor receiver is observed), and VirtualCalls.resolve is then invoked only via OnFlyCallGraphBuilder.addType for each concrete type that reaches the receiver local. SPARK models reflection only through its native-method simulators; JavaLangClassNative models the raw native getDeclaredConstructors0(boolean) by assigning an abstract ConstructorObject, but it provides no model that propagates a java.lang.reflect.Constructor allocation back through the non-native library method Class.getDeclaredConstructor([Class[]) to the application local. Consequently the receiver 'constructor' has an empty points-to set, OnFlyCallGraphBuilder.addType is never called for it, VirtualCalls.resolve never fires for this site, and the inherited target AccessibleObject.setAccessible(boolean) is never added to the call graph.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:838",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:583",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:397"
 ],
 "codeSnippet": "final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\nif (rcvrToCallSites != null) { ... for (final VirtualCallSite site : rcvrToCallSites) { ... virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly); } }\n// addType runs once per reaching type; the Constructor returned by getDeclaredConstructor never flows here, so 'type' set is empty and resolve() never executes for this site"
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/com/google/gsoncode/internal/ConstructorConstructor.java:97 — local 'constructor' is obtained from rawType.getDeclaredConstructor(), a JDK reflection API returning java.lang.reflect.Constructor
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/com/google/gsoncode/internal/ConstructorConstructor.java:98-99 — guarded call constructor.setAccessible(true) on the reflection object
- bytecode ConstructorConstructor.newDefaultConstructor: PC 5 invokevirtual java/lang/Class.getDeclaredConstructor([Ljava/lang/Class;)Ljava/lang/reflect/Constructor; -> astore_2; PC 18 invokevirtual java/lang/reflect/Constructor.setAccessible(Z)V on aload_2
- JDK (openjdk 1.8.0_342): java.lang.reflect.Constructor does NOT declare setAccessible(boolean); it is inherited from the superclass java.lang.reflect.AccessibleObject, so invokevirtual Constructor.setAccessible resolves up the hierarchy to AccessibleObject.setAccessible(boolean)
