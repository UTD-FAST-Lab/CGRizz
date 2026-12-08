# WALA #16: `b530_GlobalDimensionBasedDynamicCase.newDimension__DefaultDimension.setPriority`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b8_Conn.<init>__NestedDB.shared_cache` (group of 14, stratum `b8_Conn.<init>__NestedDB.shared_cache`)
- draft verdict: strict **same**, realm **same**
- note: newInstance on Class from annotation value

## Representative

- edge: `org.sqlite.Conn.<init>(java.lang.String, java.lang.String, java.util.Properties)` → `org.sqlite.NestedDB.shared_cache(boolean)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../../../results_wala_njr/urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8/WALA/0-CFA/b8_Conn.%3Cinit%3E__NestedDB.shared_cache/unsoundness_report.json) · run dir: [b8_Conn.<init>__NestedDB.shared_cache](../../../../results_wala_njr/urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8/WALA/0-CFA/b8_Conn.%3Cinit%3E__NestedDB.shared_cache)

**toolLimitation.reason**

While analyzing the caller Conn (Conn.open, which is the sole producer of field 'db'), WALA's reflection model never adds a NestedDB allocation to the points-to set of the Class.newInstance() result. WALA only synthesizes an allocation for Class.newInstance() when (a) the newInstance receiver is a propagated type-constant flowing from a Class.forName(constantString) call, and (b) the target class exposes a PUBLIC no-arg constructor. NestedDB is instantiated via Class.forName("org.sqlite.NestedDB").newInstance(), and its no-arg constructor is package-private (no ACC_PUBLIC), so ClassNewInstanceContextInterpreter.getPublicDefaultCtor returns null and the interpreter synthesizes an IllegalAccessException throw instead of a 'new NestedDB'. Consequently field 'db' (abstract declared type org.sqlite.DB) receives no concrete pointer target, and the virtual call db.shared_cache(boolean) at Conn.<init> line 61 / PC 79 resolves to an empty target set — exactly matching the empty staticCalleesAtSite. No CHA fallback is applied because 0-CFA resolves virtual calls strictly over the receiver's points-to set. Confirmed by annotation/trace: the unsoundness is logged at ClassNewInstanceContextSelector.java:55, reached via the constructor-publicity guard at ClassNewInstanceContextSelector.java:52-54 (defaultCtor == null || !defaultCtor.isPublic() || defaultCtor.getDeclaringClass() != c), which fires for NestedDB's package-private no-arg constructor and prevents a concrete NestedDB allocation from being modeled for the Class.newInstance() result.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassNewInstanceContextSelector.java:55",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassNewInstanceContextSelector.java:52",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassNewInstanceContextInterpreter.java:155",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassNewInstanceContextInterpreter.java:200"
 ],
 "codeSnippet": "if (callee...equals(CLASS_NEW_INSTANCE_REF) && isTypeConstant(receiver[0])) { IClass c = ...; if (!c.isAbstract() && !c.isInterface()) return new JavaTypeContext(new PointType(c)); } return null;   // and later: IMethod publicDefaultCtor = getPublicDefaultCtor(klass); if (publicDefaultCtor != null) m.addStatementsForConcreteSimpleType(tr); else /* throw IllegalAccessException, no allocation */   // getPublicDefaultCtor requires ctorMethod.isPublic()"
}
```

**evidence**

- org/sqlite/Conn.class:Conn.<init>(String,String,Properties) PC 73-79 (source line 61) — getfield db:Lorg/sqlite/DB; then invokevirtual org/sqlite/DB.shared_cache(Z)I; the receiver field 'db' has declared (abstract) type org.sqlite.DB, so the concrete target depends entirely on the points-to set of 'db'.
- org/sqlite/Conn.class:Conn.open(int) PC 382-393 — the ONLY assignment of field 'db' that supplies a NestedDB: ldc "org.sqlite.NestedDB"; invokestatic Class.forName(String); invokevirtual Class.newInstance(); checkcast org/sqlite/DB; putfield db. The NestedDB instance is created purely by reflection (Class.forName(constant).newInstance()).
- org/sqlite/Conn.class:Conn.open(int) PC 323-367 — the alternative assignment uses ldc "org.sqlite.NativeDB"; Class.forName(...).newInstance(); putfield db, the same reflective-instantiation pattern.
- org/sqlite/DB.class — 'abstract class org.sqlite.DB' declares 'abstract int shared_cache(boolean)'; the call site's declared receiver type is abstract, so resolution is driven by the pointer analysis, not by a single concrete declared type.
- org/sqlite/NestedDB.class — 'final class org.sqlite.NestedDB extends org.sqlite.DB' with a package-private (no ACC_PUBLIC flag) no-arg constructor 'org.sqlite.NestedDB();', which defeats WALA's newInstance modeling that requires a public default constructor.

## Group member

- edge: `net.madz.test.stochastic.core.impl.GlobalDimensionBasedDynamicCase.newDimension(Lnet/madz/test/stochastic/utilities/annotations/Dimension;)` → `net.madz.test.stochastic.core.impl.dimensions.DefaultDimension.setPriority(I)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../wala/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/WALA/0-CFA/b530_GlobalDimensionBasedDynamicCase.newDimension__DefaultDimension.setPriority/unsoundness_report.json) · run dir: [b530_GlobalDimensionBasedDynamicCase.newDimension__DefaultDi](../../wala/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/WALA/0-CFA/b530_GlobalDimensionBasedDynamicCase.newDimension__DefaultDimension.setPriority)

**toolLimitation.reason**

The missed edge is dropped in the caller's own points-to/dispatch analysis of the setPriority virtual invoke, not at the newInstance site. Because dimension.dimensionClass() is not a ConstantKey<IClass>, ClassNewInstanceContextSelector.getCalleeTarget returns null and WALA synthesizes no allocation for the newInstance() result; under 0-CFA the local iDimension (declared type IDimension) therefore has an EMPTY points-to set. When SSAPropagationCallGraphBuilder processes the receiver-dispatched invoke iDimension.setPriority(...) at PC 44, it registers a DispatchOperator keyed on the receiver's points-to variable. DispatchOperator.cpa iterates that receiver set with currentObjs.foreachExcluding(...) and only then computes recv = v[0].getConcreteType() and calls getTargetForCall to add a callee. With an empty receiver set the loop body never runs, getTargetForCall is never invoked, and DefaultDimension.setPriority is never added as a target. This DispatchOperator path is the WALA code that actually fires while analyzing newDimension; the newInstance call is handled through the reflection ContextSelector path rather than as an ordinary declared-target invoke, which is why a guard keyed on CLASS_NEW_INSTANCE_REF inside visitInvokeInternal does not fire for this edge. This has been CONFIRMED by annotation and trace: the instrumented probe fires at SSAPropagationCallGraphBuilder.java:1267 — the dispatch call-site setup in visitInvokeInternal that registers the DispatchOperator side effect for the non-invariant setPriority receiver invoke (immediately preceding the DispatchOperator creation), the code site that is on the resolution path while analyzing newDimension yet adds no callee because cpa's foreachExcluding body is skipped for the empty receiver points-to set.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1849-1869",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1267 (confirmed via annotation/trace: dispatch call-site setup in visitInvokeInternal that registers the DispatchOperator side effect for the non-invariant setPriority receiver invoke)",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassNewInstanceContextSelector.java:40-48"
 ],
 "codeSnippet": "currentObjs.foreachExcluding(oldObjs, x -> new CrossProductRec(constParams, call, node, v -> { IClass recv = null; if (call.getCallSite().isDispatch()) recv = v[0].getConcreteType(); CGNode target = getTargetForCall(node, call.getCallSite(), recv, v); if (target != null) { changed.b = true; processResolvedCall(node, call, target, constParams, uniqueCatch); } }) {...}); // empty receiver points-to set => body never runs => setPriority target never added"
}
```

**evidence**

- programs/njr/.../src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:64 — final IDimension iDimension = dimension.dimensionClass().newInstance(); the Class object is produced by the annotation element method Dimension.dimensionClass() and instantiated reflectively via Class.newInstance(), so the exact allocated type is not visible from the caller body
- programs/njr/.../src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:67 — iDimension.setPriority(dimension.priority()); the missed edge is this virtual invoke (PC 44) on the interface-typed local iDimension (declared type net.madz.test.stochastic.core.IDimension), whose runtime receiver is a concrete DefaultDimension subtype
- programs/njr/.../src/net/madz/test/stochastic/utilities/annotations/Dimension.java:23 — Class<? extends IDimension> dimensionClass() default DefaultGlobalDimension.class; the target type is carried as an annotation element value, not as a class literal or Class.forName constant in newDimension's body, so it never becomes a ConstantKey<IClass>
- programs/njr/.../src/net/madz/test/stochastic/core/impl/dimensions/DefaultDimension.java:5,16 — DefaultDimension (abstract) implements IDimension and is the sole declarer of setPriority(int); at runtime the receiver is a concrete subtype of DefaultDimension whose allocation is never introduced into the points-to graph statically
- programs/njr/.../src/net/madz/test/stochastic/core/IDimension.java:24 — setPriority(int) declared on the IDimension interface; resolving this dispatch requires at least one concrete receiver InstanceKey in the points-to set of iDimension, which never appears
