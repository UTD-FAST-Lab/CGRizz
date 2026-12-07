# SOOT #42: `b473_MiniDnsRepl.<clinit>__Field.get`

- member program: `url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8` (njr, cross-program)
- representative: `b59_Demo.main__Field.get` (group of 2, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: Field.get on Field from getDeclaredField; no Field reflection model

## Representative

- edge: `cats.tr7.tr.Demo.main(java.lang.String[])` → `java.lang.reflect.Field.get(java.lang.Object)`
- pattern_class: `missing_model`
- full report: [unsoundness_report.json](../../../../results_soot_cats/TR7/Soot/SPARK/b59_Demo.main__Field.get/unsoundness_report.json) · run dir: [b59_Demo.main__Field.get](../../../../results_soot_cats/TR7/Soot/SPARK/b59_Demo.main__Field.get)

**toolLimitation.reason**

Soot's SPARK call-graph builder (OnFlyCallGraphBuilder.getImplicitTargets) has a switch statement that recognises only three reflective dispatch patterns — java.lang.reflect.Method.invoke, java.lang.Class.newInstance, and java.lang.reflect.Constructor.newInstance — and the separate classForName check. There is no case for java.lang.reflect.Field (neither Field.get nor Field.set), so the call to Field.get is treated as an ordinary virtual call to a library method and no edge is added. The ReflectionModel interface itself never defines a fieldGet callback, confirming the omission is architectural rather than incidental. CONFIRMED via instrumentation: a probe inserted into the dispatch switch in OnFlyCallGraphBuilder.getImplicitTargets (OnFlyCallGraphBuilder.java line 948) fired with the [UNSOUNDNESS] missing_model marker at the Field.get call site, proving control reaches the switch but falls through with no reflection-model callback and therefore no edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:921-952 (confirmed dispatch switch in getImplicitTargets; missing java.lang.reflect.Field case verified at line 948 of the annotated build)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/ReflectionModel.java:28-38",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangReflectFieldNative.java:80-83"
 ],
 "codeSnippet": "switch (methodRef.getDeclaringClass().getName()) {\n  case \"java.lang.reflect.Method\": ...reflectionModel.methodInvoke(source, s); break;\n  case \"java.lang.Class\": ...reflectionModel.classNewInstance(source, s); break;\n  case \"java.lang.reflect.Constructor\": ...reflectionModel.contructorNewInstance(source, s); break;\n  // no case for \"java.lang.reflect.Field\" \u2014 Field.get is silently skipped\n}"
}
```

**evidence**

- programs/cats/TR7/src/main/java/cats/tr7/tr/Demo.java:17 — Field field = Demo.class.getDeclaredField("field") obtains a reflective Field object representing the instance field 'field' of type Target
- programs/cats/TR7/src/main/java/cats/tr7/tr/Demo.java:18 — Target target = (Target) field.get(demo) invokes Field.get(Object) reflectively to read the field value at runtime

## Group member

- edge: `de.measite.minidns.minidnsrepl.MiniDnsRepl.<clinit>()` → `java.lang.reflect.Field.get(java.lang.Object)`
- pattern_class: `reflection_field_access`
- full report: [unsoundness_report.json](../../soot/runs/url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8/Soot/SPARK/b473_MiniDnsRepl.%3Cclinit%3E__Field.get/unsoundness_report.json) · run dir: [b473_MiniDnsRepl.<clinit>__Field.get](../../soot/runs/url3426a97ee4_rtreffer_minidns_tgz-pJ8-de_measite_minidns_minidnsrepl_MiniDnsReplJ8/Soot/SPARK/b473_MiniDnsRepl.%3Cclinit%3E__Field.get)

**toolLimitation.reason**

The missed call site is an ordinary virtual invoke (invokevirtual Field.get) whose receiver, defaultCacheField, is the return value of Class.getDeclaredField("DEFAULT_CACHE"). SPARK resolves instance invokes lazily: OnFlyCallGraphBuilder.findReceivers registers the receiver local via addVirtualCallSite and defers edge creation until the receiver's points-to set gains an AllocNode; OnFlyCallGraph.updatedNode then calls OnFlyCallGraphBuilder.addType, which materializes the virtual edge. SPARK's reflection support (ReflectionModel / getImplicitTargets) only models Method.invoke, Class.newInstance, Constructor.newInstance, and Class.forName — it has no model for Class.getDeclaredField or java.lang.reflect.Field.get, and the native-method simulator only models the private getField0/getFields0 (reached by getField), not the getDeclaredFields0 reached by getDeclaredField. Consequently no abstract java.lang.reflect.Field allocation ever flows into defaultCacheField, its points-to set stays empty, addType is never invoked for that site, and the <clinit> -> Field.get edge is never added. CONFIRMED via annotation at OnFlyCallGraphBuilder.getImplicitTargets line 938 (the switch over methodRef.getDeclaringClass().getName()): the java.lang.reflect.Field invocations reach this dispatch but fall through with no reflectionModel case, verifying there is no model for Field.get and the edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:938 (getImplicitTargets switch over methodRef.getDeclaringClass().getName(); CONFIRMED by annotation \u2014 only Method.invoke / Class.newInstance / Constructor.newInstance / Class.forName are modeled; no case for Class.getDeclaredField or Field.get, so Field.get invocations fall through unmodeled)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-812 (findReceivers/addVirtualCallSite: the Field.get call site is registered and its resolution deferred to receiver points-to flow)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582-640 (addType: builds the virtual edge only when invoked with an AllocNode-backed receiver type; never fired because the receiver p2set is empty)",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:157-173 (updatedNode: calls ofcgb.addType only for AllocNode members of the receiver's points-to set)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/ReflectionModel.java:28-38 (ReflectionModel interface exposes only methodInvoke/classNewInstance/contructorNewInstance/classForName)"
 ],
 "codeSnippet": "// OnFlyCallGraph.updatedNode -> only AllocNodes trigger edge resolution\nif (ofcgb.wantTypes(receiver)) { p2set.forall(n -> { if (n instanceof AllocNode) ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); }); }\n// receiver = result of Class.getDeclaredField(...) has an EMPTY p2set (no Field model) => addType never called => Field.get edge omitted"
}
```

**evidence**

- programs/njr/.../src/de/measite/minidns/minidnsrepl/MiniDnsRepl.java:32 — reflective field handle obtained: Field defaultCacheField = AbstractDNSClient.class.getDeclaredField("DEFAULT_CACHE")
- programs/njr/.../src/de/measite/minidns/minidnsrepl/MiniDnsRepl.java:33 — defaultCacheField.setAccessible(true)
- programs/njr/.../src/de/measite/minidns/minidnsrepl/MiniDnsRepl.java:34 — reflective read: cache = (LRUCache) defaultCacheField.get(null)  (the missed invokevirtual java.lang.reflect.Field.get)
- bytecode MiniDnsRepl.<clinit>() PC 36: invokevirtual java.lang.Class.getDeclaredField -> java.lang.reflect.Field (receiver source)
- bytecode MiniDnsRepl.<clinit>() PC 47: invokevirtual java.lang.reflect.Field.get:(Ljava/lang/Object;)Ljava/lang/Object; (the missed call site, source line 34)
