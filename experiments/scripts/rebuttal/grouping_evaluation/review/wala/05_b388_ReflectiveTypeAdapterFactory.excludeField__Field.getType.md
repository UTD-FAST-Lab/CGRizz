# WALA #5: `b388_ReflectiveTypeAdapterFactory.excludeField__Field.getType`

- member program: `url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8` (njr, cross-program)
- representative: `b11_Excluder.excludeField__Field.getModifiers` (group of 53, stratum `b11_Excluder.excludeField__Field.getModifiers`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `org.jczh.appliedxml.Excluder.excludeField(java.lang.reflect.Field, boolean)` → `java.lang.reflect.Field.getModifiers()`
- pattern_class: `reflection_unmodeled_native_factory`
- full report: [unsoundness_report.json](../../../../results_wala_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b11_Excluder.excludeField__Field.getModifiers/unsoundness_report.json) · run dir: [b11_Excluder.excludeField__Field.getModifiers](../../../../results_wala_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b11_Excluder.excludeField__Field.getModifiers)

**toolLimitation.reason**

The Field objects passed to excludeField come from Class.getDeclaredFields(), which bottoms out in the native method getDeclaredFields0. WALA's synthetic native model file (natives.xml) supplies a Field-allocating summary only for Class.getFields()/getField0(), NOT for getDeclaredFields/getDeclaredFields0. With no model, the unanalyzable native call returns an array containing no java.lang.reflect.Field InstanceKey, so under 0-CFA the receiver `field` in excludeField has an empty points-to set. The dropped edge manifests in SSAPropagationCallGraphBuilder.DispatchOperator.cpa (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java, confirmed by annotation logging at line 1833): with the receiver's points-to set empty, currentObjs.foreachExcluding (line 1847) iterates over no instances, so getTargetForCall (line 1860) is never invoked and no target is resolved at the invokevirtual Field.getModifiers() site, omitting the edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:236-243 (Class.getFields modeled, allocates Ljava/lang/reflect/Field)",
  "com.ibm.wala.core/src/main/resources/natives.xml:137-268 (java.lang.Class model block: no getDeclaredFields/getDeclaredFields0 entry)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:159-185 (findOrCreateSyntheticMethod: uses XML summary via findSummary, else generates a NoOp summary that allocates nothing)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1833 (DispatchOperator.cpa: confirmed dropped-edge site \u2014 annotation log fires here; empty receiver points-to set makes foreachExcluding iterate nothing so getTargetForCall is never invoked at the Field.getModifiers() call site)"
 ],
 "codeSnippet": "<method name=\"getFields\" descriptor=\"()[Ljava/lang/reflect/Field;\"> <new def=\"y\" class=\"Ljava/lang/reflect/Field\" /> ... </method>  <!-- getDeclaredFields/getDeclaredFields0 have no such Field-allocating model, so getDeclaredFields() yields no Field InstanceKey -->"
}
```

**evidence**

- programs/.../src/org/jczh/appliedxml/Excluder.java:77 — call site `(modifiers & field.getModifiers()) != 0`; invokevirtual on the `Field` parameter (bytecode PC 21, `invokevirtual java/lang/reflect/Field.getModifiers:()I`).
- programs/.../src/org/jczh/appliedxml/Excluder.java:72 — `field` is the formal parameter of excludeField; its receiver points-to set is the only source for dispatch at the getModifiers call site.
- programs/.../src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:275 — `Field[] fields = raw.getDeclaredFields();` is where the Field objects originate; they flow into checkFieldSerialialbe (line 279/280) and then into Excluder.excludeField.
- JDK java.lang.Class.getDeclaredFields() -> privateGetDeclaredFields(boolean) -> `private native Field[] getDeclaredFields0(boolean)`: the actual Field instances are allocated inside the native method getDeclaredFields0, which WALA cannot analyze.

## Group member

- edge: `com.google.gson.internal.bind.ReflectiveTypeAdapterFactory.excludeField(java.lang.reflect.Field, boolean)` → `java.lang.reflect.Field.getType()`
- pattern_class: `reflection_unmodeled_native_returns_empty_receiver`
- full report: [unsoundness_report.json](../../wala/runs/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/WALA/0-CFA/b388_ReflectiveTypeAdapterFactory.excludeField__Field.getType/unsoundness_report.json) · run dir: [b388_ReflectiveTypeAdapterFactory.excludeField__Field.getTyp](../../wala/runs/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/WALA/0-CFA/b388_ReflectiveTypeAdapterFactory.excludeField__Field.getType)

**toolLimitation.reason**

WALA's caller is reachable, but virtual dispatch in 0-CFA is points-to based, not CHA based. The Field receiver of Field.getType() flows only from Class.getDeclaredFields(), which bottoms out in the native method Class.getDeclaredFields0(boolean). WALA's default native summary spec natives.xml models Class.getFields()/getField0 (allocating a Field) but has NO summary for getDeclaredFields0/getDeclaredFields, so the native call returns an unmodeled array whose elements have an empty points-to set. When excludeField is analyzed, the receiver 'field' therefore has an empty points-to set, and the DispatchOperator side effect fires zero targets, so the edge excludeField -> Field.getType() is never added. Confirmed by annotation/trace: the empty-receiver dispatch branch in SSAPropagationCallGraphBuilder.DispatchOperator.cpa (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1855-1867, instrumented at line 1861) fires for this call site with rhsIndex==0 and an empty points-to set, resolving zero targets.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:236 (models Class.getFields but NOT getDeclaredFields0/getDeclaredFields, so getDeclaredFields() returns an unmodeled Field[] with no allocated Field instance keys)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/impl/Util.java:59 (nativeSpec = \"natives.xml\" is the default and only native summary spec applied)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1855-1867 (DispatchOperator.cpa; confirmed instrumentation site at line 1861: while analyzing excludeField, the virtual call to Field.getType reaches the rhsIndex==0 dispatch branch with an empty receiver points-to set, so no concrete type reaches the DispatchOperator and it evaluates to zero targets)"
 ],
 "codeSnippet": "// natives.xml only models getFields, not getDeclaredFields0:\n<method name=\"getFields\" descriptor=\"()[Ljava/lang/reflect/Field;\">\n  <new def=\"y\" class=\"Ljava/lang/reflect/Field\" /> ...\n// => Class.getDeclaredFields()->native getDeclaredFields0 returns an unmodeled Field[]; receiver of Field.getType() is empty; DispatchOperator fires no target."
}
```

**evidence**

- url088e9d87be...JPushClientExampleJ8.jar : com/google/gson/internal/bind/ReflectiveTypeAdapterFactory.excludeField — bytecode PC5 'invokevirtual java/lang/reflect/Field.getType:()Ljava/lang/Class;'; the receiver is the 'field' parameter (aload_1). getType is a concrete method on the final class java.lang.reflect.Field, so the miss is not a resolution ambiguity but an empty receiver points-to set.
- com/google/gson/internal/bind/ReflectiveTypeAdapterFactory.getBoundFields — bytecode PC33 'invokevirtual java/lang/Class.getDeclaredFields:()[Ljava/lang/reflect/Field;', then PC57-61 aaload of an element, then PC68/PC77 'invokevirtual excludeField(Field,Z)'. The Field values passed into excludeField originate solely from Class.getDeclaredFields().
- com/google/gson/Gson.getAdapter(TypeToken) — bytecode PC70-107 iterates the 'factories' java.util.List and calls TypeAdapterFactory.create via invokeinterface; the concrete ReflectiveTypeAdapterFactory is 'new'ed (Gson.<init> PC538) and List.add'ed (PC551), so ReflectiveTypeAdapterFactory.create/getBoundFields/excludeField are reachable via 0-CFA container flow.
- JDK8 (/opt/jdk8u342-b07) java.lang.Class.getDeclaredFields() -> privateGetDeclaredFields(false) -> native getDeclaredFields0(boolean):[Ljava/lang/reflect/Field; — the Field[] is produced by an unmodeled native method, so no java.lang.reflect.Field instance key is ever allocated.
