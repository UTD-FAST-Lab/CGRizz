# OPAL #26: `b337_TypeAdapter$ArrayAdapter.init__Class.getComponentType`

- member program: `fitjava-1.1` (xcorpus, cross-program)
- representative: `b54_Demo.main__Unsafe.compareAndSwapObject` (group of 16, stratum `b54_Demo.main__Unsafe.compareAndSwapObject`)
- draft verdict: strict **different**, realm **same**
- note: Class from unmodeled Field.getType/Method.getReturnType, not reflective Unsafe instance (unsure)

## Representative

- edge: `cats.unsafe1.unsafe.Demo.main(java.lang.String[])` → `sun.misc.Unsafe.compareAndSwapObject(java.lang.Object, long, java.lang.Object, java.lang.Object)`
- pattern_class: `native_intrinsic_modeled_as_pointsto_summary`
- full report: [unsoundness_report.json](../../../../results_opal_cats/Unsafe1/OPAL/0-CFA/b54_Demo.main__Unsafe.compareAndSwapObject/unsoundness_report.json) · run dir: [b54_Demo.main__Unsafe.compareAndSwapObject](../../../../results_opal_cats/Unsafe1/OPAL/0-CFA/b54_Demo.main__Unsafe.compareAndSwapObject)

**toolLimitation.reason**

OPAL models sun.misc.Unsafe.compareAndSwapObject only as a points-to *data-flow summary* (UnsafePointsToAnalysis/UnsafePutPointsToAnalysis), which reacts to the method already having callers and propagates the stored object into the base object's field via handlePutField. This summary deliberately does NOT add a call-graph edge to the native method; it only models the side-effect. The generic CallGraphAnalysis that processes the invokevirtual in main is the only component that would emit the edge to compareAndSwapObject, and it resolves the callee from the receiver's type/points-to set produced while analyzing main via the typeIterator.foreachType resolution loop in CallGraphAnalysis.handleVirtualCall (tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala). Because the Unsafe receiver is obtained reflectively (Constructor.newInstance), its points-to set does not contain the sun.misc.Unsafe type, so the foreachType closure never resolves the intrinsic and no edge is added — a fact confirmed by annotation: instrumenting the resolution loop showed the Unsafe intrinsic call site resolves to zero concrete targets (the [UNSOUNDNESS] guard at the annotated CallGraphAnalysis.scala line 190 fires with unsafeIntrinsicResolved == false). Combined with compareAndSwapObject being a body-less JDK-internal native intrinsic that OPAL treats as an externally-summarized API rather than an analyzable callee, the concrete dynamic edge main -> compareAndSwapObject is never recorded in the call graph, even though OPAL still applies the Unsafe field-write effect.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/UnsafePointsToAnalysis.scala:118-162",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/UnsafePointsToAnalysis.scala:223-246",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:170-190 (CONFIRMED via annotation: the typeIterator.foreachType receiver-type resolution loop; at annotated line 190 the native Unsafe intrinsic site is observed to resolve to no concrete target, so no call edge is added)",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/ConfiguredNativeMethodsCallGraphAnalysis.scala:87-97"
 ],
 "codeSnippet": "// UnsafePutPointsToAnalysis.processNewCaller (caller=Demo.main): models only the field-write effect, no call edge added\nif (baseObject.isDefined && storeObject.isDefined) {\n    handlePutField(None, baseObject.get.asVar.definedBy, storeObject.get.asVar.definedBy)\n}\nResults(createResults(state))  // <- no calleesAndCallers.addCall for compareAndSwapObject"
}
```

**evidence**

- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:14 — Unsafe instance obtained reflectively: Unsafe.class.getDeclaredConstructor() then newInstance() (PC 6/20 invokevirtual Constructor.newInstance, checkcast sun/misc/Unsafe at PC 23).
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:22 — call site `unsafe.compareAndSwapObject(o, objectOffset, null, new UnsafeTarget())`; bytecode PC 64 is `invokevirtual sun/misc/Unsafe.compareAndSwapObject(Ljava/lang/Object;JLjava/lang/Object;Ljava/lang/Object;)Z`.
- JDK rt.jar: `sun.misc.Unsafe.compareAndSwapObject` is declared `public final native` (verified with javap on /opt/jdk8u342-b07) — it has no bytecode body and is a JNI/HotSpot intrinsic.
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:23 — the swapped-in object is later used at `o.objectVar.targetMethod()`, the downstream behavior that OPAL's Unsafe points-to summary exists to support.

## Group member

- edge: `fit.TypeAdapter$ArrayAdapter.init(fit.Fixture, java.lang.Class)` → `java.lang.Class.getComponentType()`
- pattern_class: `virtual_dispatch_empty_points_to_receiver`
- full report: [unsoundness_report.json](../../opal/runs/fitjava-1.1/OPAL/0-CFA/b337_TypeAdapter%24ArrayAdapter.init__Class.getComponentType/unsoundness_report.json) · run dir: [b337_TypeAdapter$ArrayAdapter.init__Class.getComponentType](../../opal/runs/fitjava-1.1/OPAL/0-CFA/b337_TypeAdapter%24ArrayAdapter.init__Class.getComponentType)

**toolLimitation.reason**

While analyzing the caller, OPAL's TypeBasedPointsTo 0-CFA resolves virtual calls by iterating only over the receiver variable's points-to types (TypeIterator.foreachType: 'typesProperty.forNewestNTypes(...) { tpe => if (isPossibleType(use, tpe)...) handleType(tpe) }'). Two caller-context effects combine to drop the edge: (1) the virtual call a.init(..) in TypeAdapter.on is resolved via the receiver points-to set, and (2) inside ArrayAdapter.init the receiver 'type' of getComponentType() has an EMPTY points-to set because the Class object was produced by java.lang.reflect.Field.getType()/Method.getReturnType(), JDK accessors that OPAL does not model as Class-allocation sources (only Class.forName and the Constructor/Method reflection APIs are modeled in ReflectionAllocationsAnalysis). With an empty points-to set, foreachType visits zero types, so project.instanceCall is never called for the getComponentType site, no callee is added, and the site is recorded via addIncompleteCallSite(pc). The edge is therefore dropped even though java.lang.Class.getComponentType is perfectly resolvable (it resolves when the receiver carries a constant .class literal). CONFIRMED via annotation/trace: the unmodeled Class-allocation source is observed at the caller-context call site in CallGraphAnalysis.handleCall (OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:191), where processing of java.lang.reflect.Field.getType()/Method.getReturnType() produces the empty-points-to Class value that propagates to the dropped getComponentType virtual dispatch.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:191",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ReflectionAllocationsAnalysis.scala:46"
 ],
 "codeSnippet": "// TypeIterator.scala:700-707 (TypesBasedPointsToTypeIterator)\noverride def foreachType(use: V, typesProperty: PointsToSet, additionalTypes: Set[ReferenceType])(handleType: ReferenceType => Unit): Unit = {\n  typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe =>\n    if (isPossibleType(use, tpe) || additionalTypes.contains(tpe)) handleType(tpe)\n  }\n} // empty points-to set for the Class receiver => zero types iterated => no getComponentType callee; ReflectionAllocationsAnalysis models Class.forName but NOT Field.getType()"
}
```

**evidence**

- programs/xcorpus/fitjava-1.1/.../fit/TypeAdapter.java:217 — ArrayAdapter.init does 'componentType = type.getComponentType();' (bytecode PC 8 = invokevirtual java/lang/Class.getComponentType, receiver aload_2 = the Class parameter 'type')
- programs/xcorpus/fitjava-1.1/.../fit/TypeAdapter.java:19-21 — TypeAdapter.on calls 'a = adapterFor(type); a.init(target,type)'; a.init is a VIRTUAL call (javap: PC 8 invokevirtual init) whose receiver's declared type is fit.TypeAdapter, so ArrayAdapter.init is reached only if ArrayAdapter is in the receiver's points-to set
- programs/xcorpus/fitjava-1.1/.../fit/TypeAdapter.java:26 and :33 — the Class argument passed into on() originates from java.lang.reflect.Field.getType() (bytecode PC 2 of on(Fixture,Field)) and Method.getReturnType(); these JDK accessors are NOT modeled by OPAL's points-to analysis, so the Class value carries an EMPTY points-to set
- The empty Class points-to set propagates Field.getType() -> on(Class) -> adapterFor -> ArrayAdapter.init's formal 'type'; thus the receiver of getComponentType() at PC 8 has no points-to types
- Verification: a minimal 'App.run(Class){ type.getComponentType(); }' that receives a CONSTANT String[].class literal DOES produce the edge in OPAL 0-CFA (observed in the prior reproducing static CG: App.run -> Class.getComponentType at pc=1, 28 getComponentType edges total). Hence getComponentType resolution itself is not the problem — the receiver's empty points-to set is. This refutes the earlier 'body-less JDK method' hypothesis.
