# SOOT #16: `b527_Spawner.obtainPluginLoadedMethods__AccessibleObject.setAccessible`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, cross-program)
- representative: `b95_Striped64$1.run__Field.get` (group of 38, stratum `b95_Striped64$1.run__Field.get`)
- draft verdict: strict **different**, realm **same**
- note: Method from getMethods->getDeclaredMethods0 unmodeled, not getDeclaredFields0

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

- edge: `net.xeoh.plugins.base.impl.spawning.Spawner.obtainPluginLoadedMethods(net.xeoh.plugins.base.impl.spawning.SpawnResult, java.lang.reflect.Method[])` → `java.lang.reflect.AccessibleObject.setAccessible(boolean)`
- pattern_class: `reflection_array_element_unmodeled_native`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b527_Spawner.obtainPluginLoadedMethods__AccessibleObject.setAccessible/unsoundness_report.json) · run dir: [b527_Spawner.obtainPluginLoadedMethods__AccessibleObject.set](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b527_Spawner.obtainPluginLoadedMethods__AccessibleObject.setAccessible)

**toolLimitation.reason**

SPARK resolves the virtual call 'method.setAccessible(true)' from the points-to set of the receiver local 'method'. That local holds array elements produced by Class.getMethods(). In JDK 8, Class.getMethods() -> privateGetPublicMethods() -> privateGetDeclaredMethods() bottoms out in the native method 'getDeclaredMethods0(boolean)'. SPARK's native model JavaLangClassNative.simulateMethod only recognizes the legacy signatures getMethods0(int)/getMethod0(...)/getFields0(int)/getConstructors0(int)/getDeclaredConstructors0(boolean); it has no case for getDeclaredMethods0(boolean), so the call falls through to defaultMethod, which is a no-op and assigns nothing to the return variable. Consequently no abstract java.lang.reflect.Method object ever flows into the array, the receiver local 'method' has an empty points-to set, OnFlyCallGraphBuilder.addType is never invoked for it, virtualCalls.resolve is never called, and the edge to AccessibleObject.setAccessible is omitted. This was confirmed by instrumenting OnFlyCallGraphBuilder.findReceivers at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:838, where the 'method.setAccessible(true)' call site is discovered but its receiver's points-to set stays empty so VirtualCalls.resolve never fires for it.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:128",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:838",
  "src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:126"
 ],
 "codeSnippet": "} else if (subSignature.equals(\"java.lang.reflect.Method[] getMethods0(int)\")) { java_lang_Class_getMethods0(...); } ... else { defaultMethod(method, thisVar, returnVar, params); return; } // no case for getDeclaredMethods0(boolean) -> returns empty, receiver p2set stays empty, virtualCalls.resolve never fires"
}
```

**evidence**

- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:389 — getMethods(Class) returns 'c.getMethods()', a JDK reflective call whose result array is the source of the Method[] passed to obtainPluginLoadedMethods
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:226 — 'final Method[] methods = getMethods(c)' obtains the Method array
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:245 — obtainPluginLoadedMethods(spawnResult, methods) receives the reflectively obtained array
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:445 — 'for (final Method method : methods)' reads each element into local 'method'
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:446 — 'method.setAccessible(true)' virtualinvoke on a java.lang.reflect.Method receiver; setAccessible is declared on the superclass java.lang.reflect.AccessibleObject so dispatch must flow through the receiver points-to set
