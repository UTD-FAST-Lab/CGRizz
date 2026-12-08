# SOOT #43: `b111_KFunc.EqualsMethod__Method.equals`

- member program: `url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8` (njr, cross-program)
- representative: `b67_JSONObject.populateMap__Method.getName` (group of 2, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: Method elements of getMethods array unmodeled

## Representative

- edge: `org.json.JSONObject.populateMap(java.lang.Object)` → `java.lang.reflect.Method.getName()`
- pattern_class: `virtual_dispatch_on_jdk_type_with_empty_points_to`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/Soot/SPARK/b67_JSONObject.populateMap__Method.getName/unsoundness_report.json) · run dir: [b67_JSONObject.populateMap__Method.getName](../../../../results_soot_njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/Soot/SPARK/b67_JSONObject.populateMap__Method.getName)

**toolLimitation.reason**

SPARK's native-method simulation for java.lang.Class.getMethods0() (invoked via getMethods() / getDeclaredMethods()) allocates only the Method[] container object (type ArrayType(java.lang.reflect.Method, 1)) but does NOT allocate any concrete java.lang.reflect.Method element objects inside that array. Consequently, when the PAG propagates points-to information for the array-element load 'Method method = methods[i]', the ArrayElement field-ref of the allocated Method[] array has an empty points-to set. No concrete type of java.lang.reflect.Method ever flows to the 'method' local variable, so the OnFlyCallGraphBuilder virtual call site for 'method.getName()' is never resolved and no call-graph edge is added. The getImplicitTargets() method only generates special handling for the Method.invoke() sub-signature; all other java.lang.reflect.Method calls, including getName(), are left to the on-the-fly virtual dispatch mechanism which depends on a non-empty points-to set that never materialises for array-element reads of native-simulated Method arrays. CONFIRMED via annotation/trace: the limitation manifests in OnFlyCallGraphBuilder.getImplicitTargets(), inside the 'case "java.lang.reflect.Method"' switch branch, where any sub-signature other than invoke(Object,Object[]) falls into the else branch and is left unhandled (no implicit target generated, no edge added) — confirmed at the annotated site src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:932.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:324-327",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:922-940 (case \"java.lang.reflect.Method\" switch branch; getName() falls into the else branch and is left unresolved \u2014 confirmed at annotated OnFlyCallGraphBuilder.java:932)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-812"
 ],
 "codeSnippet": "// JavaLangClassNative.java:324-327 \u2014 native simulation allocates only the array, no Method elements\npublic void java_lang_Class_getMethods0(...) {\n    helper.assignObjectTo(returnVar, Environment.v().getArrayMethods()); // Method[] array only\n}\n// OnFlyCallGraphBuilder.java:921-927 \u2014 only Method.invoke() gets special treatment; getName() does not\ncase \"java.lang.reflect.Method\":\n    if (\"java.lang.Object invoke(java.lang.Object,java.lang.Object[])\".equals(methodRef.getSubSignature().getString())) {\n        reflectionModel.methodInvoke(source, s);\n    }\n    break; // getName() falls through with no action; relies on points-to which is empty"
}
```

**evidence**

- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:903-910 — populateMap calls klass.getMethods() / klass.getDeclaredMethods(), storing result in a Method[] array
- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:911-913 — loop over methods array: Method method = methods[i] (array element load)
- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:915 — method.getName() is a virtual call on receiver typed java.lang.reflect.Method, which is a JDK class whose instances are produced exclusively by the native method java.lang.Class.getMethods0(int)

## Group member

- edge: `org.KonohaScript.KFunc.EqualsMethod(java.lang.reflect.Method, java.lang.reflect.Method)` → `java.lang.reflect.Method.equals(java.lang.Object)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../soot/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/Soot/SPARK/b111_KFunc.EqualsMethod__Method.equals/unsoundness_report.json) · run dir: [b111_KFunc.EqualsMethod__Method.equals](../../soot/runs/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/Soot/SPARK/b111_KFunc.EqualsMethod__Method.equals)

**toolLimitation.reason**

SPARK resolves virtual/instance calls on-the-fly: a dispatch edge is created only when OnFlyCallGraphBuilder.addType() fires for the receiver local, i.e. when the points-to solver reports a concrete allocation type reaching that receiver. The receiver m1 of m1.equals(m2) obtains its value exclusively from Class.getMethods() (java.lang.reflect). Soot models only a fixed set of reflective APIs (Class.forName, Class.newInstance, Constructor.newInstance, Method.invoke) and has no allocation model for Class.getMethods()/getDeclaredMethods(). Consequently no Method allocation object is ever inserted into the points-to set of m1, addType() is never invoked for that receiver, virtualCalls.resolve() is never called for this site, and the edge to java.lang.reflect.Method.equals is never added. CONFIRMED by annotation and trace check: the instrumentation placed in findReceivers at OnFlyCallGraphBuilder.java:828 fired for caller org.KonohaScript.KFunc.EqualsMethod on the m1.equals(m2) instance invoke, demonstrating that this instance-invoke site is only registered via addVirtualCallSite and its resolution deferred to addType(), which never fires because no allocation type reaches the final java.lang.reflect.Method receiver.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:828",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:922"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) {\n  final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\n  ...\n    virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly);\n  // only invoked once a concrete allocation type reaches the receiver's points-to set;\n  // Class.getMethods() is not modeled, so no type ever reaches m1 and resolve() never runs for this site"
}
```

**evidence**

- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KFunc.java:37 — Method[] methods = Callee.getClass().getMethods(); the only source of Method objects in this class is the reflective/native call java.lang.Class.getMethods(), which SPARK does not model as an allocation site
- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KFunc.java:40 — return methods[i]; the Method object returned by LookupMethod flows (via NewFunc at line 67-68) into the m1/m2 parameters of EqualsMethod
- programs/njr/url901cc5721b_shidasan_KonohaCoffee_tgz-pJ8-org_KonohaScript_KonohaJ8/src/org/KonohaScript/KFunc.java:62 — return (m2 == null) ? false : m1.equals(m2); virtual (instance) invoke on receiver m1 whose declared type is final class java.lang.reflect.Method, but whose SPARK points-to set is empty because its value originates purely from unmodeled reflection
