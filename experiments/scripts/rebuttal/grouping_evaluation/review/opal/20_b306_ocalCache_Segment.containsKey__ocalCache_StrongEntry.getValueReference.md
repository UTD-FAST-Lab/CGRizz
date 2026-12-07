# OPAL #20: `b306_ocalCache$Segment.containsKey__ocalCache$StrongEntry.getValueReference`

- member program: `urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8` (njr, same program as representative)
- representative: `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` (group of 45, stratum `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`)
- draft verdict: strict **same**, realm **same**
- note: AtomicReferenceArray.get read-back of Guava entries loses StrongEntry type

## Representative

- edge: `com.google.common.cache.LocalCache$Segment.copyEntry(Lcom/google/common/cache/LocalCache$ReferenceEntry;Lcom/google/common/cache/LocalCache$ReferenceEntry;)Lcom/google/common/cache/LocalCache$ReferenceEntry;` → `com.google.common.cache.LocalCache$StrongEntry.getKey()`
- pattern_class: `virtual_dispatch_empty_points_to_via_generic_type_erasure`
- full report: [unsoundness_report.json](../../../../results_opal_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b10_ocalCache%24Segment.copyEntry__ocalCache%24StrongEntry.getKey/unsoundness_report.json) · run dir: [b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe](../../../../results_opal_njr/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b10_ocalCache%24Segment.copyEntry__ocalCache%24StrongEntry.getKey)

**toolLimitation.reason**

OPAL's ConfiguredMethodsPointsToAnalysis handles library methods with no available body by creating a synthetic allocation whose type equals the declared bytecode return type. AtomicReferenceArray.get(int) is a JDK class (body not loaded) whose generic return type E is erased to java.lang.Object at the bytecode level. The synthetic return points-to set therefore contains only the type Object. In AbstractPointsToAnalysis (lines 183-202), when the call to AtomicReferenceArray.get() is processed and a checkcast to LocalCache$ReferenceEntry follows immediately, a type filter 't => classHierarchy.isSubtypeOf(t, ReferenceEntry)' is applied to the return points-to set. Object is not a subtype of ReferenceEntry, so the filter eliminates the single synthetic type and the definition site for copyEntry's first parameter ends up with an empty points-to set. When the invokeinterface ReferenceEntry.getKey() is processed inside copyEntry, foreachType on the empty set yields no candidates, so StrongEntry.getKey() is never added as a callee. This manifestation has been CONFIRMED by annotation and trace check at CallGraphAnalysis.scala:157-184: the foreachType loop over the receiver's points-to set (line 157) iterates zero times (resolvedTargetTypeCount == 0) for this interface call, triggering the instrumented [UNSOUNDNESS] marker emitted at line 184, so no callee is resolved at the call site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:86",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:92",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:185",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:184"
 ],
 "codeSnippet": "// ConfiguredMethodsPointsToAnalysis.scala:86-101\nelse if (dm.hasSingleDefinedMethod && dm.definedMethod.body.isEmpty &&\n    dm.descriptor.returnType.isReferenceType) {\n  val tpe = m.returnType.asReferenceType.toJVMTypeName  // erased to \"Ljava/lang/Object;\"\n  handleCallers(callers, null, Array(PointsToRelation(..., AllocationSiteDescription(..., tpe, ...))), true)\n}\n// AbstractPointsToAnalysis.scala:185-187 (caller analysis, checkcast filter)\ncase Checkcast(_, value, cmpTpe) if value.asVar.definedBy.contains(index) =>\n    (t: ReferenceType) => classHierarchy.isSubtypeOf(t, cmpTpe)  // Object not subtype of ReferenceEntry => empty pts"
}
```

**evidence**

- extracted_jar/com/google/common/cache/LocalCache$Segment.class:expand — PC 65: invokevirtual AtomicReferenceArray.get:(I)Ljava/lang/Object; — the JDK library method whose generic return type E is erased to Object; PC 68: checkcast LocalCache$ReferenceEntry — casts the result before passing it to copyEntry at PC 221
- extracted_jar/com/google/common/cache/LocalCache$Segment.class:copyEntry — PC 0: aload_1 (first parameter, declared type LocalCache$ReferenceEntry interface); PC 1: invokeinterface LocalCache$ReferenceEntry.getKey()Ljava/lang/Object; — receiver is the value passed from expand via checkcast; no concrete type is available at this point
- extracted_jar/com/google/common/cache/LocalCache$EntryFactory$1.class:newEntry — PC 0: new LocalCache$StrongEntry; PC 8: invokespecial StrongEntry.<init> — the factory creates StrongEntry instances that ultimately get stored into the AtomicReferenceArray backing the segment table; these are retrieved via AtomicReferenceArray.get() in expand
- extracted_jar/com/google/common/cache/LocalCache$StrongEntry.class:getKey — public K getKey(); PC 0: aload_0; PC 1: getfield key:Ljava/lang/Object; PC 4: areturn — concrete implementation of ReferenceEntry.getKey() invoked at runtime but missed statically

## Group member

- edge: `com.google.common.cache.LocalCache$Segment.containsKey(java.lang.Object, int)` → `com.google.common.cache.LocalCache$StrongEntry.getValueReference()`
- pattern_class: `virtual_dispatch_points_to_imprecision_through_library_container`
- full report: [unsoundness_report.json](../../opal/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b306_ocalCache%24Segment.containsKey__ocalCache%24StrongEntry.getValueReference/unsoundness_report.json) · run dir: [b306_ocalCache$Segment.containsKey__ocalCache$StrongEntry.ge](../../opal/runs/urlbf4fd38f68_rduerig_StrategyBDD_tgz-pJ8-com_strategy_util_TestMainJ8/OPAL/0-CFA/b306_ocalCache%24Segment.containsKey__ocalCache%24StrongEntry.getValueReference)

**toolLimitation.reason**

OPAL 0-CFA (TypeBasedPointsToCallGraphKey) resolves a virtual/interface call by iterating ONLY over the concrete types already present in the receiver variable's points-to set; it never falls back to a CHA over all subtypes of the declared interface. The StrongEntry instance reaches the call site only after being stored into and read back out of Guava's 'table' field, a java.util.concurrent.atomic.AtomicReferenceArray. Retrieval happens through AtomicReferenceArray.get(int)/getFirst, i.e. a plain invokevirtual returning Object followed by a checkcast — not a JVM ArrayLoad — so OPAL's array-element flow modeling (handleArrayLoad/ArrayEntity, which keys on real ArrayType and bytecode aaload/aastore) does not apply. The actual store/load inside the AtomicReferenceArray goes through sun.misc.Unsafe.compareAndSwapObject/getObjectVolatile; OPAL's Unsafe model treats these as field-insensitive put/get on the base object (field = None) and cannot reconnect the StrongEntry stored into the backing Object[] with the Object loaded back out (element type erased to Object, offset arithmetic opaque). Consequently the receiver's TypeBasedPointsToSet at containsKey PC 44 does not contain StrongEntry, and foreachType emits no edge to StrongEntry.getValueReference. Confirmed by annotation and trace at CallGraphAnalysis.scala:186 (the empty-target guard immediately after the foreachType loop at CallGraphAnalysis.scala:157): the instrumentation fired for caller containsKey with resolvedTargetTypeCount == 0 and cbsTargets empty, verifying that zero target types were iterated for this call site and no edge was produced.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:186",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/UnsafePointsToAnalysis.scala:187",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/PointsToAnalysisBase.scala:215"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor); handleCall(...) }  // only iterates concrete types already in the receiver's points-to set; StrongEntry absent because AtomicReferenceArray.get flow was lost"
}
```

**evidence**

- jar:com/google/common/cache/LocalCache$Segment.class containsKey(Object,I) PC 44 — invokeinterface LocalCache$ReferenceEntry.getValueReference():LocalCache$ValueReference; receiver is the result of getLiveEntry(...) whose declared/static return type is the interface ReferenceEntry (never the concrete StrongEntry).
- jar:com/google/common/cache/LocalCache$Segment.class getLiveEntry(Object,I,J) PC 3 — invokevirtual getEntry(Object,I):ReferenceEntry, forwarding the entry object out to containsKey.
- jar:com/google/common/cache/LocalCache$Segment.class getEntry(Object,I) PC 2 — invokevirtual getFirst(I):ReferenceEntry.
- jar:com/google/common/cache/LocalCache$Segment.class getFirst(I) PC 1/14/17 — reads field 'table:Ljava/util/concurrent/atomic/AtomicReferenceArray;', calls AtomicReferenceArray.get(I):Object (an ordinary invokevirtual, NOT a JVM aaload/ArrayLoad), then checkcast ReferenceEntry. The concrete instance is produced earlier by LocalCache$EntryFactory.STRONG.newEntry(...) (an anonymous enum subclass) which allocates a StrongEntry and returns it as ReferenceEntry; it is stored into the AtomicReferenceArray via AtomicReferenceArray.set/compareAndSet (which use sun.misc.Unsafe native CAS internally).
- jar:com/google/common/cache/LocalCache$StrongEntry.class — 'class LocalCache$StrongEntry implements LocalCache$ReferenceEntry' with public getValueReference(); it is the concrete receiver type observed at runtime but never appears in the receiver's points-to set.
