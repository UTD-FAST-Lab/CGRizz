# SOOT #39: `b302_StreamerFieldInfo.<init>__Class.getComponentType`

- member program: `urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8` (njr, cross-program)
- representative: `b28_$Gson$Types.resolve__Class.isArray` (group of 5, stratum `pool`)
- draft verdict: strict **different**, realm **same**
- note: Class from Field.getType unmodeled; rep getGenericType/getGenericSuperclass

## Representative

- edge: `com.google.gsoncode.internal.$Gson$Types.resolve(java.lang.reflect.Type, java.lang.Class, java.lang.reflect.Type)` → `java.lang.Class.isArray()`
- pattern_class: `virtual_dispatch_on_unmodeled_native_reflection_result`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/Soot/SPARK/b28_%24Gson%24Types.resolve__Class.isArray/unsoundness_report.json) · run dir: [b28_$Gson$Types.resolve__Class.isArray](../../../../results_soot_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/Soot/SPARK/b28_%24Gson%24Types.resolve__Class.isArray)

**toolLimitation.reason**

SPARK records virtual-call edges purely on-the-fly: an edge for a call site is created only when a reaching type is propagated into the receiver Local's points-to set (OnFlyCallGraphBuilder.addType -> cm.addVirtualEdge). The receiver of `isArray()` is `(Class<?>) toResolve`, whose value originates from native reflection methods `Field.getGenericType()` and `Class.getGenericSuperclass()`. SPARK has no model that allocates/returns a concrete `java.lang.Class` object from these methods — they fall through to `defaultMethod` in the native simulation and create no allocation flow — so the receiver Local has an EMPTY points-to set. With no reaching type, addType is never invoked for this site, addVirtualEdge is never called, and the edge `resolve -> Class.isArray()` is omitted. (`isArray()` itself is also explicitly listed under 'methods have NO side effects' in JavaLangClassNative, but the controlling miss is the empty receiver points-to set in the caller's analysis context.) CONFIRMED by instrumentation/trace at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:963: during processing of the caller `resolve`, SPARK encounters the unmodeled native reflection calls `Field.getGenericType()` / `Class.getGenericSuperclass()` (no reflectionModel/native handler, falling through to defaultMethod), the result Local carries an empty points-to set, and the downstream addType/addVirtualEdge for `Class.isArray()` never fire.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:963",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:638",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangReflectFieldNative.java:51",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:129"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) { ... for (VirtualCallSite site : rcvrToCallSites) { ... virtualCalls.resolve(type, receiver.getType(), ref, ...); ... cm.addVirtualEdge(...); } }  // only runs when a reaching `type` is added to the receiver; the (Class)toResolve receiver coming from native getGenericType()/getGenericSuperclass() gets none, so addVirtualEdge for isArray() never fires"
}
```

**evidence**

- src/com/google/gsoncode/internal/$Gson$Types.java:331 — `else if (toResolve instanceof Class && ((Class<?>) toResolve).isArray())`; the receiver of the missed call `Class.isArray()` is the local `(Class<?>) toResolve`.
- src/com/google/gsoncode/internal/$Gson$Types.java:321 — `resolve` is a `public static` method, and `toResolve` is its third formal parameter, so the receiver value is whatever the callers pass in.
- src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:278 — caller passes `field.getGenericType()` (native `java.lang.reflect.Field.getGenericType()`) as `toResolve`.
- src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:299 — caller passes `raw.getGenericSuperclass()` (native `java.lang.Class.getGenericSuperclass()`) as `toResolve`.
- src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:151 / 268 — `getBoundFields` calls `$Gson$Types.resolve`; the chain Adapter.<init> -> getBoundFields -> resolve is via static/private calls, so `resolve` is structurally reachable once the factory is reached.
- src/org/jczh/appliedxml/TypeAdapterManager.java:97 — upstream dispatch `factory.create(context, type)` over the `List<TypeAdapterFactory> factories` selects ReflectiveTypeAdapterFactory / CollectionTypeAdapterFactory, matching the two dynamic traces leading to `resolve`.

## Group member

- edge: `hep.io.root.output.StreamerFieldInfo.<init>(hep.io.root.output.StreamerClassInfo,java.lang.reflect.Field)` → `java.lang.Class.getComponentType()`
- pattern_class: `reflection_unmodeled_receiver_virtual_dispatch`
- full report: [unsoundness_report.json](../../soot/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/Soot/SPARK/b302_StreamerFieldInfo.%3Cinit%3E__Class.getComponentType/unsoundness_report.json) · run dir: [b302_StreamerFieldInfo.<init>__Class.getComponentType](../../soot/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/Soot/SPARK/b302_StreamerFieldInfo.%3Cinit%3E__Class.getComponentType)

**toolLimitation.reason**

SPARK builds its call graph on-the-fly by dispatching each virtual invoke over the receiver's points-to set. The receiver tClass is the return value of java.lang.reflect.Field.getType(). Field objects are produced by reflection (Class.getDeclaredFields0 etc.), which SPARK does not model with concrete java.lang.Class allocations, and getType() has no points-to model (JavaLangReflectFieldNative.simulateMethod routes it to NativeMethodClass.defaultMethod, which produces no flow). Consequently tClass's points-to set is empty, so when OnFlyCallGraph.updatedNode iterates p2set.forall over the receiver, no AllocNode is visited, addType is never called, and no dispatch edge to Class.getComponentType() is created. The dynamic run reaches the call because an actual Class object exists at runtime. CONFIRMED: annotation at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:835 (in findReceivers, immediately after addVirtualCallSite at line 812) fired for this exact site — receiver type java.lang.Class, callee getComponentType — proving the virtual call site is registered by SPARK yet, because its points-to set never gets an AllocNode, resolves to no dispatch target and the edge to Class.getComponentType() is omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:835",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:167",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangReflectFieldNative.java:50",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/NativeMethodClass.java:45"
 ],
 "codeSnippet": "PointsToSetInternal p2set = vn.getP2Set().getNewSet();\nif (ofcgb.wantTypes(receiver)) {\n  p2set.forall(new P2SetVisitor() {\n    public final void visit(Node n) {\n      if (n instanceof AllocNode) { ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); }\n    } }); } // empty p2set for tClass => no dispatch target => edge to getComponentType() omitted"
}
```

**evidence**

- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerFieldInfo.java:31 — Class tClass = f.getType(); the receiver originates from a java.lang.reflect.Field obtained via reflection, so SPARK has no concrete java.lang.Class allocation flowing into tClass
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerFieldInfo.java:33 — this.fClass = isArray ? tClass.getComponentType() : tClass; the virtual invoke tClass.getComponentType() is the missed call site (PC 36)
- programs/njr/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/src/hep/io/root/output/StreamerFieldInfo.java:32 — tClass.isArray() shows tClass is treated as a reflective Class handle whose points-to set is never populated
