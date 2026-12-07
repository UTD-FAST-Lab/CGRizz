# WALA #2: `b268_TypeAdapter$CharAdapter.set__Field.setChar`

- member program: `fitjava-1.1` (xcorpus, cross-program)
- representative: `b11_Excluder.excludeField__Field.getModifiers` (group of 53, stratum `b11_Excluder.excludeField__Field.getModifiers`)
- draft verdict: strict **different**, realm **same**
- note: Field.setChar summarized by natives.xml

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

- edge: `fit.TypeAdapter$CharAdapter.set(Ljava/lang/Object;)V` → `java.lang.reflect.Field.setChar(Ljava/lang/Object;C)V`
- pattern_class: `reflection_field_mutation`
- full report: [unsoundness_report.json](../../wala/runs/fitjava-1.1/WALA/0-CFA/b268_TypeAdapter%24CharAdapter.set__Field.setChar/unsoundness_report.json) · run dir: [b268_TypeAdapter$CharAdapter.set__Field.setChar](../../wala/runs/fitjava-1.1/WALA/0-CFA/b268_TypeAdapter%24CharAdapter.set__Field.setChar)

**toolLimitation.reason**

While analyzing the caller CharAdapter.set, WALA reaches the invokevirtual on java.lang.reflect.Field.setChar (PC 15). This call site is resolved in SSAPropagationCallGraphBuilder.visitInvokeInternal (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1163), which the annotation/trace confirmed as the site where the reflective Field.setChar target is handled. BypassMethodTargetSelector.getCalleeTarget intercepts this call site before normal CHA resolution and, because natives.xml contains a summary entry for Field.setChar, redirects the target to a synthetic SummarizedMethod. That summary (natives.xml lines 634-636) is an EMPTY stub with no statements, so it is effectively a no-op model of the reflective field write. The call site is therefore bound to a synthetic stub rather than to the real java.lang.reflect.Field.setChar method that the dynamic call graph records, so the edge to the concrete reflection-API target is never created, and downstream reachability that flows through real reflection semantics is lost (20 of 34 dynamically-reachable methods uncovered).

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1163",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:96",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:197",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/summaries/BypassMethodTargetSelector.java:273",
  "com.ibm.wala.core/src/main/resources/natives.xml:634",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/impl/Util.java:379"
 ],
 "codeSnippet": "// natives.xml (loaded via Util.addDefaultBypassLogic in makeZeroCFABuilder):\n<method name=\"setChar\" descriptor=\"(Ljava/lang/Object;C)V\"></method>  // empty summary => no-op stub\n// BypassMethodTargetSelector.findSummary(): return methodSummaries.get(m); // returns the empty summary, call site bound to synthetic stub, not the real Field.setChar"
}
```

**evidence**

- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:12 — instance field `public Field field;` of type java.lang.reflect.Field declared on TypeAdapter
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:187 — `static class CharAdapter extends ClassCharacterAdapter` inherits `field`
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:188 — `public void set(Object i)` override (the caller method)
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:189 — `field.setChar(target, ((Character)i).charValue());` is a direct invokevirtual on the java.lang.reflect.Field reflection API (PC 15), the missed edge
