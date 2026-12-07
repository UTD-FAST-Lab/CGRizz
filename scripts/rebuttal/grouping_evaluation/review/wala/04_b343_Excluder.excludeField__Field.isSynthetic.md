# WALA #4: `b343_Excluder.excludeField__Field.isSynthetic`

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

- edge: `org.jczh.appliedxml.Excluder.excludeField(java.lang.reflect.Field, boolean)` → `java.lang.reflect.Field.isSynthetic()`
- pattern_class: `reflection_unmodeled_native_object_source`
- full report: [unsoundness_report.json](../../wala/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b343_Excluder.excludeField__Field.isSynthetic/unsoundness_report.json) · run dir: [b343_Excluder.excludeField__Field.isSynthetic](../../wala/runs/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b343_Excluder.excludeField__Field.isSynthetic)

**toolLimitation.reason**

The receiver of the invokevirtual at PC 31 (java.lang.reflect.Field.isSynthetic) is a Field object obtained from Class.getDeclaredFields(), a native JDK method. WALA's reflection modeling (JavaLangClassContextInterpreter) synthesizes concrete return objects only for Class.getConstructor(s)/getMethod(s)/getDeclaredConstructor(s)/getDeclaredMethod(s); it has NO model for getDeclaredFields()/getFields(). Because the native source of the Field objects is unmodeled, no InstanceKey/allocation site is ever created for any java.lang.reflect.Field. Under 0-CFA, when the tool analyzes the caller Excluder.excludeField and processes the virtual call at line 81, the points-to set of the receiver is empty, so the dispatch resolves to no concrete target and the edge to Field.isSynthetic() is never added to the call graph. This was CONFIRMED by annotating the dispatch handling in com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java at line 1241 (the non-invariant-receiver branch, code region ~1213-1262): while analyzing the caller Excluder.excludeField, the Field.isSynthetic() call reaches this dispatch branch, target resolution is deferred to a DispatchOperator side-effect that fires only per receiver InstanceKey, but since the receiver's points-to set remains empty (no Field InstanceKey ever flows in), the DispatchOperator never resolves any target and the edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1241 (CONFIRMED via annotation: non-invariant-receiver dispatch branch where the empty points-to set of the java.lang.reflect.Field receiver causes the DispatchOperator to resolve no target and the Field.isSynthetic() edge to be dropped)",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/JavaLangClassContextInterpreter.java:53-64",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/JavaLangClassContextInterpreter.java:251-272"
 ],
 "codeSnippet": "Currently supported methods: getConstructor, getConstructors, getMethod, getMethods, getDeclaredConstructor(s), getDeclaredMethod(s) -- getDeclaredFields()/getFields() are absent, so Class.getDeclaredFields() returns an unmodeled value and its Field elements have an empty points-to set; the invokevirtual Field.isSynthetic() in the caller then dispatches to nothing."
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/Excluder.java:81 — 'if (field.isSynthetic())' — virtual call on receiver of declared type java.lang.reflect.Field (bytecode PC 31: invokevirtual java/lang/reflect/Field.isSynthetic:()Z)
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/Excluder.java:72 — method signature 'excludeField(Field field, boolean serialize)'; the Field parameter is the receiver used at line 81
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:275 — 'Field[] fields = raw.getDeclaredFields();' — the Field objects originate from the native JDK method java.lang.Class.getDeclaredFields()
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:276-280 — the Field elements flow through checkFieldSerialialbe(field,...) into Excluder.excludeField; there is no user-code allocation of any java.lang.reflect.Field instance
