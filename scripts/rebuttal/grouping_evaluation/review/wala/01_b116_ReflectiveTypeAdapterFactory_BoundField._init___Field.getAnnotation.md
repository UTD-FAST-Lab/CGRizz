# WALA #1: `b116_ReflectiveTypeAdapterFactory$BoundField.<init>__Field.getAnnotation`

- member program: `url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8` (njr, same program as representative)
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

- edge: `org.jczh.appliedxml.ReflectiveTypeAdapterFactory$BoundField.<init>(Lorg/jczh/appliedxml/Serializer;Ljava/lang/reflect/Field;Lcom/google/gsoncode/internal/TypeToken;ZZ)V` → `java.lang.reflect.Field.getAnnotation(Ljava/lang/Class;)Ljava/lang/annotation/Annotation;`
- pattern_class: `reflection_unmodeled_field_enumeration`
- full report: [unsoundness_report.json](../../wala/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b116_ReflectiveTypeAdapterFactory%24BoundField.%3Cinit%3E__Field.getAnnotation/unsoundness_report.json) · run dir: [b116_ReflectiveTypeAdapterFactory$BoundField.<init>__Field.g](../../wala/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b116_ReflectiveTypeAdapterFactory%24BoundField.%3Cinit%3E__Field.getAnnotation)

**toolLimitation.reason**

The receiver 'field' at the call site flows from Class.getDeclaredFields(). WALA's native model (natives.xml) models Class.getFields() and the reflection context interpreters model getDeclaredMethods/getDeclaredConstructors, but there is NO model for Class.getDeclaredFields(). With no summary, BypassMethodTargetSelector.getCalleeTarget resolves the getDeclaredFields site via findOrCreateSyntheticMethod, which returns null (no synthetic Field allocation is created and the native has no analyzable body). This was confirmed by annotation at BypassMethodTargetSelector.java:133, where the instrumented [UNSOUNDNESS] probe fires for the Class.getDeclaredFields() site when target == null, so the returned Field[] and every 'field' element have an empty points-to set. Under 0-CFA the virtual dispatch field.getAnnotation(...) has no concrete receiver type, so no call target is resolved and the edge to java.lang.reflect.Field.getAnnotation is omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/resources/natives.xml:236 (models Class.getFields() but no getDeclaredFields())",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/JavaLangClassContextInterpreter.java:55 (interpreter covers constructors/methods only, no field enumeration)",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:133 (confirmed: getCalleeTarget returns null for the Class.getDeclaredFields() site \u2014 no synthetic Field allocation)"
 ],
 "codeSnippet": "summ = findSummary(m); ... if (summ != null) { ... } else { syntheticMethods.put(m, null); return null; } // getDeclaredFields has no summary -> no synthetic Field allocation -> empty points-to set for 'field'"
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:275 — Field[] fields = raw.getDeclaredFields(); the Field objects that reach the call site originate from a reflective Class.getDeclaredFields() call
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:276 — for (Field field : fields) iterates the reflectively-obtained array
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:284 — new BoundField(context, field, ...) passes the reflective Field into the constructor
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:88 — ElementArray elementArray = field.getAnnotation(ElementArray.class); virtual call whose receiver 'field' has an empty points-to set
