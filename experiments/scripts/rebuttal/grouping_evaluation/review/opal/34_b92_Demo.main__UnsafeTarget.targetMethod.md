# OPAL #34: `b92_Demo.main__UnsafeTarget.targetMethod`

- member program: `Unsafe4` (cats, cross-program)
- representative: `b21_Demo.main__UnsafeTarget.targetMethod` (group of 4, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: reflective Constructor.newInstance Unsafe empty; getAndSetObject model never fires

## Representative

- edge: `cats.unsafe1.unsafe.Demo.main(java.lang.String[])` → `cats.unsafe1.unsafe.UnsafeTarget.targetMethod()`
- pattern_class: `native_unsafe_field_store_via_offset`
- full report: [unsoundness_report.json](../../../../results_opal_cats/Unsafe1/OPAL/0-CFA/b21_Demo.main__UnsafeTarget.targetMethod/unsoundness_report.json) · run dir: [b21_Demo.main__UnsafeTarget.targetMethod](../../../../results_opal_cats/Unsafe1/OPAL/0-CFA/b21_Demo.main__UnsafeTarget.targetMethod)

**toolLimitation.reason**

OPAL models sun.misc.Unsafe.compareAndSwapObject in UnsafePutPointsToAnalysis by calling handlePutField with fieldOpt = None, because the store target is given only as a raw long offset (Unsafe.objectFieldOffset) and OPAL cannot recover which concrete field that offset denotes. Worse, the whole model only fires once a call edge Demo.main -> Unsafe.compareAndSwapObject exists, which in turn requires the receiver variable 'unsafe' to have a non-empty points-to set. Under type-based 0-CFA, 'unsafe' is the result of Constructor.newInstance(); its points-to set is filled by NewInstanceMethodAnalysis.handleCallees only from indirect <init> callees produced by the reflection model. When the reflective instantiation of the JDK-internal sun/misc/Unsafe constructor is not resolved, 'unsafe' stays empty, the compareAndSwapObject edge is never added, the Unsafe field-store model never runs, Demo.objectVar's points-to set stays {null}, and the interface dispatch at PC 72 resolves to no concrete receiver type — so UnsafeTarget.targetMethod() is missed. Annotation and trace confirm the manifestation site is NewInstanceAnalysis.handleCallees in NewInstanceAnalysis.scala at line 195: the points-to set is populated only inside the `callees.indirectCallees(...)` loop over `<init>` callees (lines 185-195); because the reflective Unsafe `<init>` is never resolved, `resolvedInit` remains false, the `!resolvedInit` branch (lines 196-201) is taken, and an empty points-to set is returned for 'unsafe', which is the confirmed origin of the missed edge. The native CAS-by-offset store is opaque to the type-based pointer analysis and the field-store model is purely best-effort (offset-agnostic).

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/UnsafePointsToAnalysis.scala:238-243",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:238-266",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:185-195 (confirmed via annotation+trace: handleCallees only adds to the points-to set inside the indirectCallees `<init>` loop ending at line 195; when the reflective sun/misc/Unsafe instantiation is not resolved, resolvedInit stays false and the points-to set returns empty)"
 ],
 "codeSnippet": "val baseObject = params.head; val storeObject = params(index); if (baseObject.isDefined && storeObject.isDefined) { handlePutField(None, baseObject.get.asVar.definedBy, storeObject.get.asVar.definedBy) } // compareAndSwapObject: stored object propagated with fieldOpt=None (offset->field identity lost); fires only if the Unsafe receiver's points-to set is non-empty, which depends on resolving the reflective Unsafe instantiation"
}
```

**evidence**

- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:14-16 — the Unsafe instance is obtained reflectively: Unsafe.class.getDeclaredConstructor().newInstance(), so the receiver of every later Unsafe call has no concrete allocation in source
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:19-20 — the target field is identified only by a raw long offset: objectFieldOffset(Demo.class.getDeclaredField("objectVar")); there is no Field-typed identity flowing to the store
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:22 — the only write to Demo.objectVar is unsafe.compareAndSwapObject(o, objectOffset, null, new UnsafeTarget()); there is no bytecode putfield of objectVar except the null in <init>
- Demo.main bytecode PC 64 — invokevirtual sun/misc/Unsafe.compareAndSwapObject(Object,J,Object,Object)Z is the only def of the field value; PC 69 getfield objectVar then PC 72 invokeinterface TargetInterface.targetMethod() dispatches over whatever points-to set objectVar holds
- Demo.<init> bytecode PC 4-6 — putfield objectVar = aconst_null is the only ordinary store, so a type-based points-to sees objectVar as holding only null

## Group member

- edge: `cats.unsafe4.unsafe.Demo.main(java.lang.String[])` → `cats.unsafe4.unsafe.UnsafeTarget.targetMethod()`
- pattern_class: `reflection_unsafe_field_write_indirect_dispatch`
- full report: [unsoundness_report.json](../../opal/runs/Unsafe4/OPAL/0-CFA/b92_Demo.main__UnsafeTarget.targetMethod/unsoundness_report.json) · run dir: [b92_Demo.main__UnsafeTarget.targetMethod](../../opal/runs/Unsafe4/OPAL/0-CFA/b92_Demo.main__UnsafeTarget.targetMethod)

**toolLimitation.reason**

The UnsafeTarget write into objectVar is only applied by OPAL's Unsafe put-model for getAndSetObject, which fires only if the invokevirtual sun/misc/Unsafe.getAndSetObject call at PC 78 is discovered reachable, i.e. only if the receiver 'unsafe' has a non-empty points-to set. 'unsafe' is produced by the reflective chain Unsafe.class.getDeclaredConstructor().newInstance(). OPAL's ConstructorNewInstanceAnalysis/NewInstanceAnalysis only record a <init> indirect callee (and thus a reflectively allocated type) when the constructor's declaring class is resolvable to a concrete type; otherwise, unless HighSoundnessMode is enabled, the call site is marked incomplete (NoMethodsMatcher) and no type is created. With the default 0-CFA JCG configuration the reflective allocation of sun.misc.Unsafe is not materialized, so 'unsafe' stays empty, getAndSetObject is never resolved as a call, the getAndSetObject UnsafePutPointsToAnalysis (index=2) never runs, and UnsafeTarget never enters the (allocationSite, objectVar) field points-to set. The interface dispatch at PC 93 therefore sees only SafeTarget from the direct putfield at PC 60, so UnsafeTarget.targetMethod is missed while SafeTarget.targetMethod is resolved. CONFIRMED via annotation and trace check: the missed edge manifests in OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala (doHandleVirtualCall), where the interface dispatch iterates the receiver's points-to set (actualTypes via typeIterator.foreachType) and resolves callees only from it; the instrumentation at line 188 observed this site resolving SafeTarget as the sole receiver type at PC 93, so UnsafeTarget.targetMethod is never added, directly reflecting the empty 'unsafe' points-to set upstream.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:188 (doHandleVirtualCall, lines 132-194) \u2014 CONFIRMED manifestation site via annotation/trace: the interface dispatch iterates the receiver's points-to set (typeIterator.foreachType over call.receiver) and resolves callees only from it; instrumentation here recorded SafeTarget as the sole resolved receiver type for the PC 93 dispatch, so UnsafeTarget.targetMethod is never added.",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:182-194 \u2014 Constructor.newInstance result type is derived solely from indirect <init> callees at the newInstance PC; if reflection recorded none, the points-to set is empty.",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:651-657 \u2014 when the constructor's class/method is not a resolvable constant, the call site is marked incomplete and NoMethodsMatcher is returned unless HighSoundnessMode('method') is set.",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/UnsafePointsToAnalysis.scala:171-179 \u2014 the getAndSetObject put-model (handlePutField writing param index 2 into the base object's fields) is an APIBasedAnalysis that only fires once getAndSetObject appears in Callers, which never happens because the receiver 'unsafe' is empty."
 ],
 "codeSnippet": "for (callee <- callees.indirectCallees(callerContext, pc) if callee.method.name == \"<init>\") { pointsToSet = pointsToSet.included(createPointsToSet(pc, callerContext, callee.method.declaringClassType, isConstant = false)) } // empty when reflection recorded no <init> callee for Unsafe"
}
```

**evidence**

- programs/cats/Unsafe4/src/main/java/cats/unsafe4/unsafe/Demo.java:18-20 — Unsafe instance obtained reflectively: Unsafe.class.getDeclaredConstructor(); setAccessible(true); unsafeConstructor.newInstance() (bytecode PC 6/12/20 in Demo.main).
- programs/cats/Unsafe4/src/main/java/cats/unsafe4/unsafe/Demo.java:26 — demo.objectVar = new SafeTarget() (direct putfield at PC 60); this is the ONLY write OPAL's ordinary points-to analysis sees, hence SafeTarget is resolved at the call site.
- programs/cats/Unsafe4/src/main/java/cats/unsafe4/unsafe/Demo.java:27-28 — UnsafeTarget created and written into demo.objectVar via unsafe.getAndSetObject(demo, objectOffset, unsafeTarget) (invokevirtual sun/misc/Unsafe.getAndSetObject at PC 78). At runtime this swaps the field to point to UnsafeTarget.
- programs/cats/Unsafe4/src/main/java/cats/unsafe4/unsafe/Demo.java:30 — ((TargetInterface)demo.objectVar).targetMethod() (getfield objectVar at PC 87, invokeinterface TargetInterface.targetMethod at PC 93); at runtime the receiver is the UnsafeTarget written by getAndSetObject, so UnsafeTarget.targetMethod() executes.
- javap disassembly of cats.unsafe4.unsafe.Demo: PC 60 putfield objectVar=SafeTarget, PC 78 invokevirtual Unsafe.getAndSetObject, PC 93 invokeinterface TargetInterface.targetMethod — the missed edge originates at PC 93 reading objectVar.
