# SOOT #44: `b103_FrameworkMethod.isShadowedBy__String.equals`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b72_JSONObject.populateMap__String.equals` (group of 1, stratum `pool`)
- draft verdict: strict **different**, realm **same**
- note: name String from getDeclaredMethods0/getName0 natives; rep getMethods0 elements

## Representative

- edge: `org.json.JSONObject.populateMap(java.lang.Object)` → `java.lang.String.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_on_string_result_of_unmapped_native_reflection_chain`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/Soot/SPARK/b72_JSONObject.populateMap__String.equals/unsoundness_report.json) · run dir: [b72_JSONObject.populateMap__String.equals](../../../../results_soot_njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/Soot/SPARK/b72_JSONObject.populateMap__String.equals)

**toolLimitation.reason**

SPARK's native-method simulation for java.lang.Class.getMethods0() (the model backing getMethods()/getDeclaredMethods()) uses helper.assignObjectTo(returnVar, Environment.v().getArrayMethods()) which allocates only the Method[] container object but does NOT call helper.assignObjectTo(helper.arrayElementOf(returnVar), Environment.v().getMethodObject()) to also allocate Method elements inside the array. As a result, when populateMap loads an element from the Method[] array (Method method = methods[i]), the ArrayElement field-ref of the array has an empty points-to set and no concrete Method type ever flows to the method local. With an empty P2Set for method, OnFlyCallGraphBuilder.addType() is never invoked for it, so the virtual call method.getName() is never resolved and no inter-procedural PAG edge is created from getName()'s return node to the local name. Consequently, name also has an empty points-to set, and the virtual call name.equals("getClass") (the site where String.equals should be a callee) is likewise never resolved. This was confirmed by instrumentation in OnFlyCallGraphBuilder.findReceivers() (src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java, call-site registration block at lines 803-838, trace print at line 834): the name.equals("getClass") site is registered as a VirtualCallSite for the caller, but because its receiver local 'name' has an empty points-to set, addType() never fires for it and String.equals(Object) is never added to the call graph.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:324-327",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-838 (findReceivers \u2014 confirmed unsoundness site, trace print at line 834)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582-647 (addType \u2014 never fires for the empty-P2Set receiver)"
 ],
 "codeSnippet": "// JavaLangClassNative.java:324-327 \u2014 only the array is allocated, not its Method elements\npublic void java_lang_Class_getMethods0(SootMethod method, ReferenceVariable thisVar,\n    ReferenceVariable returnVar, ReferenceVariable params[]) {\n  helper.assignObjectTo(returnVar, Environment.v().getArrayMethods()); // NO arrayElementOf call\n}\n// OnFlyCallGraphBuilder.java:582-584 \u2014 addType only fires when receiver P2Set is non-empty\npublic void addType(Local receiver, Context srcContext, Type type, Context typeContext) {\n  final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\n  if (rcvrToCallSites != null) { // never reached for 'method' or 'name' with empty P2Set"
}
```

**evidence**

- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:903-910 — populateMap calls klass.getMethods() or klass.getDeclaredMethods(), whose underlying native implementation (getDeclaredMethods0(boolean) in JDK8) is not modeled by SPARK; the returned Method[] array has no concrete Method element objects in the PAG
- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:911-913 — Method method = methods[i] loads an array element; because no Method objects were allocated as elements of the array in the native simulation, method's points-to set is empty
- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:915 — String name = method.getName() is a virtual call on method, which has empty points-to set; no call-graph edge to Method.getName() is ever added, so no inter-procedural PAG edge flows from getName()'s return node to name
- programs/njr/url0d084b4168_zhourui392_BaiduPicDown_tgz-pJ8-org_json_TestJ8/src/org/json/JSONObject.java:918 — name.equals("getClass") is a virtual call on name of declared type String; because name's points-to set is empty (no return value flowed from getName()), String.equals is never resolved

## Group member

- edge: `org.junit.runners.model.FrameworkMethod.isShadowedBy(org.junit.runners.model.FrameworkMethod)` → `java.lang.String.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_empty_points_to_from_native_return`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b103_FrameworkMethod.isShadowedBy__String.equals/unsoundness_report.json) · run dir: [b103_FrameworkMethod.isShadowedBy__String.equals](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b103_FrameworkMethod.isShadowedBy__String.equals)

**toolLimitation.reason**

SPARK resolves instance (virtual) calls on-the-fly: a target is added to the call graph for an InstanceInvokeExpr only when a concrete type (allocation site) is propagated into the receiver local's points-to set, which triggers OnFlyCallGraphBuilder.addType() -> VirtualCalls.resolve(). The receiver of String.equals at PC 8 is the return value of FrameworkMethod.getName(), which forwards java.lang.reflect.Method.getName(). That String originates from the 'name' field of a reflectively created Method object that is populated inside native code (getDeclaredMethods0/getName0). SPARK's native method models (JavaLangClassNative, JavaLangReflectMethodNative, SparkNativeHelper) do not synthesize a String allocation node for the Method name, so the return value of getName() has an empty points-to set. With no type ever reaching the receiver local, addType() is never invoked for that call site and String.equals is never dispatched. SPARK still saw FrameworkMethod.getName() at the same line because those calls' receivers (aload_1/aload_0, the FrameworkMethod objects) do have non-empty points-to sets. Annotation confirmed this at OnFlyCallGraphBuilder.findReceivers (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:829): the instrumented trace fired for the String.equals InstanceInvokeExpr call site, proving the site is registered via addVirtualCallSite() there, yet addType()/VirtualCalls.resolve() (lines 582/617) never ran for it because no concrete type ever reached the receiver local.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:829",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/spark/internal/SparkNativeHelper.java:50"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) { final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver); if (rcvrToCallSites != null) { ... virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly); } } // only runs once a concrete 'type' is propagated to the receiver; the return of native Method.getName() has an empty points-to set, so this never fires for the String.equals site"
}
```

**evidence**

- org/junit/runners/model/FrameworkMethod.class:isShadowedBy(FrameworkMethod) PC 8 — invokevirtual java/lang/String.equals(Ljava/lang/Object;)Z; the receiver is the return value of getName() (PC 1) and the argument is the return value of getName() (PC 5)
- org/junit/runners/model/FrameworkMethod.class:getName() — returns this.fMethod.getName(), i.e. invokevirtual java/lang/reflect/Method.getName()Ljava/lang/String; (PC 4)
- jdk8u342 rt.jar java/lang/reflect/Method.getName() — body is 'getfield name:Ljava/lang/String; areturn'; the String returned is the Method object's 'name' field, which is populated by native reflection machinery (Class.getDeclaredMethods0 / getName0) rather than by any Java allocation site
- FrameworkMethod field 'final java.lang.reflect.Method fMethod' is itself obtained via reflection (TestClass scans java.lang.reflect.Method objects), so no concrete String allocation site for the method name ever reaches the equals() receiver
