# WALA #18: `b372_MiniDnsRepl.<clinit>__Field.get`

- member program: `url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8` (njr, cross-program)
- representative: `b22_Demo.main__Field.get` (group of 2, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `cats.tr7.tr.Demo.main([Ljava/lang/String;)` → `java.lang.reflect.Field.get(Ljava/lang/Object;)Ljava/lang/Object;`
- pattern_class: `reflection_field_access`
- full report: [unsoundness_report.json](../../../../results_wala_cats/TR7/WALA/0-CFA/b22_Demo.main__Field.get/unsoundness_report.json) · run dir: [b22_Demo.main__Field.get](../../../../results_wala_cats/TR7/WALA/0-CFA/b22_Demo.main__Field.get)

**toolLimitation.reason**

WALA's natives.xml provides a stub for java.lang.reflect.Field.get marked as a factory method returning com.ibm.wala.Malleable, but the FactoryBypassInterpreter that would synthesize this model only activates when type information has been propagated into the factory context (getTypesForContext returns non-null). Under 0-CFA with ZeroXInstanceKeys.NONE, the Field instance key is not treated as a ConstantKey because isReflectiveType() only recognizes JavaLangReflectConstructor and JavaLangReflectMethod — java.lang.reflect.Field is absent from this list. Without a ConstantKey for the Field receiver, no context-sensitive specialization is attempted, the factory model is never applied, and no callee edge is recorded for the Field.get call site in Demo.main. This was confirmed by annotation: the missed edge manifests in SSAPropagationCallGraphBuilder.visitInvokeInternal (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1157), where the Field.get call site is processed for caller Demo.main but, lacking a points-to value / ConstantKey for the Field receiver, resolves to no targets.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1157",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/cfa/ZeroXInstanceKeys.java:250-253",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/FactoryBypassInterpreter.java:135-146",
  "tools/wala/com.ibm.wala.core/src/main/resources/natives.xml:591-600"
 ],
 "codeSnippet": "private static boolean isReflectiveType(TypeReference type) {\n  return type.equals(TypeReference.JavaLangReflectConstructor)\n      || type.equals(TypeReference.JavaLangReflectMethod);\n  // java.lang.reflect.Field is NOT included here\n}"
}
```

**evidence**

- programs/cats/TR7/src/main/java/cats/tr7/tr/Demo.java:17 — Field field = Demo.class.getDeclaredField("field") obtains a java.lang.reflect.Field object for the private instance field
- programs/cats/TR7/src/main/java/cats/tr7/tr/Demo.java:18 — Target target = (Target) field.get(demo) invokes Field.get(Object) reflectively to retrieve the value of the instance field from the demo object
- programs/cats/TR7/src/main/java/cats/tr7/tr/Demo.java:15 — demo.field = new CallTarget() assigns a CallTarget instance to the field at runtime, making Field.get return a CallTarget at line 18

## Group member

- edge: `de.measite.minidns.minidnsrepl.MiniDnsRepl.<clinit>()V` → `java.lang.reflect.Field.get(java.lang.Object)`
- pattern_class: `reflection_field_access`
- full report: [unsoundness_report.json](../../wala/runs/url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8/WALA/0-CFA/b372_MiniDnsRepl.%3Cclinit%3E__Field.get/unsoundness_report.json) · run dir: [b372_MiniDnsRepl.<clinit>__Field.get](../../wala/runs/url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8/WALA/0-CFA/b372_MiniDnsRepl.%3Cclinit%3E__Field.get)

**toolLimitation.reason**

WALA's reflection subsystem models only a fixed set of reflective APIs (Class.forName, Class.newInstance, Constructor.newInstance, Method.invoke, Class.getMethod, Object.getClass). It has no interpreter/synthetic model for Class.getDeclaredField / java.lang.reflect.Field. Consequently the SSA value holding the Field object returned by getDeclaredField at PC 36 receives no allocation site and no InstanceKey. When the caller's <clinit> is analyzed at the PC-47 invokevirtual on Field.get, the receiver pointer key has an empty points-to set, so the cross-product dispatch loop in SSAPropagationCallGraphBuilder.DispatchOperator.cpa (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1833, confirmed by annotation at line 1813) iterates zero times, getTargetForCall (line 1852) is never invoked, and no call edge to Field.get is added to the call graph. This was confirmed at runtime: the instrumented builder printed the [UNSOUNDNESS] reflection_field_access marker for the MiniDnsRepl.<clinit> Field.get call site with an empty receiver points-to set.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ReflectionContextInterpreter.java:115-135",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1813 (annotation site; DispatchOperator.cpa cross-product dispatch loop at lines 1833-1861, getTargetForCall at line 1852)"
 ],
 "codeSnippet": "IntIterator receiverIter = receiverVals.intIterator();\nwhile (receiverIter.hasNext()) {  // empty for the un-modeled Field receiver -> loop body never runs\n  keys[0] = system.getInstanceKey(receiverIter.next());\n  CGNode target = getTargetForCall(node, call.getCallSite(), keys[0].getConcreteType(), keys);"
}
```

**evidence**

- programs/njr/url3426a97ee4_.../src/de/measite/minidns/minidnsrepl/MiniDnsRepl.java:32 — Field defaultCacheField = AbstractDNSClient.class.getDeclaredField("DEFAULT_CACHE"); obtains the reflective Field object
- programs/njr/url3426a97ee4_.../src/de/measite/minidns/minidnsrepl/MiniDnsRepl.java:33 — defaultCacheField.setAccessible(true); on the reflective Field object
- programs/njr/url3426a97ee4_.../src/de/measite/minidns/minidnsrepl/MiniDnsRepl.java:34 — cache = (LRUCache) defaultCacheField.get(null); the missed reflective call to java.lang.reflect.Field.get
- bytecode <clinit> PC 36 — invokevirtual java/lang/Class.getDeclaredField:(Ljava/lang/String;)Ljava/lang/reflect/Field; produces the Field receiver (astore_1)
- bytecode <clinit> PC 47 — invokevirtual java/lang/reflect/Field.get:(Ljava/lang/Object;)Ljava/lang/Object; on aload_1, the boundary call site the SA tool missed
