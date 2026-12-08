# OPAL #22: `b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` (group of 45, stratum `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`)
- draft verdict: strict **different**, realm **different**
- note: Class.newInstance on Class from annotation-proxy attribute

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

- edge: `net.madz.test.stochastic.core.impl.processors.DynamicCaseProcessor.doProcess(net.madz.test.stochastic.core.TestContext, net.madz.test.stochastic.core.IDynamicCase)` → `net.madz.test.stochastic.core.impl.explorers.ExhaustiveExploreStrategy.doExplore(java.util.List, net.madz.test.stochastic.core.IFilter[], net.madz.test.stochastic.core.IConstraint, java.util.Map)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore/unsoundness_report.json) · run dir: [b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrateg](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore)

**toolLimitation.reason**

The missed edge is produced by `explorer.doExplore(...)`, where `explorer` is the result of `detectorType.newInstance()`. OPAL models Class.newInstance in ClassNewInstanceAnalysis, which resolves the instantiated type by asking TypesUtil.getPossibleClasses for the possible types of the Class-typed argument. getPossibleClasses only recognizes a Class value when its definition site is a bytecode class constant, a Class.forName call, an Object.getClass call, or a primitive TYPE load; for any other producer it calls failure(). Here the Class value flows from the interface call `dynamicCase.detector()` (an annotation-proxy attribute), which is none of these forms, so getPossibleClasses returns failure. With the default reflection high-soundness mode disabled (highSoundness = ""), ClassNewInstanceAnalysis.failure only marks the site incomplete and adds no constructor call, so ExhaustiveExploreStrategy is never recorded as instantiated. Consequently the 0-CFA type-based points-to set of `explorer` stays empty and the virtual call at line 104 resolves to no concrete receiver, dropping doExplore and 21 transitively reachable methods. This manifestation was confirmed by annotation and trace at CallGraphAnalysis.scala:184, where the receiver iteration yields resolvedReceiverTypeCount == 0 for the doProcess call site, firing the [UNSOUNDNESS] reflection_indirect_instantiation trace because foreachType enumerates no concrete receiver type for the empty points-to set.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:184",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/TypesUtil.scala:271-274",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:401-426",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:428-440",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/MatcherUtil.scala:139-151",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1411"
 ],
 "codeSnippet": "} else {\n    // TODO Support ClassLoader.loadClass, etc.?\n    failure()   // Class value not a classConst/forName/getClass/TYPE -> type of newInstance() unknown\n}"
}
```

**evidence**

- programs/njr/.../src/net/madz/test/stochastic/core/impl/processors/DynamicCaseProcessor.java:86 — detectorType obtained reflectively: `final Class<? extends IExploreStrategy> detectorType = dynamicCase.detector();` (Class value returned by an interface call, ultimately a @DynamicCase annotation-proxy attribute)
- programs/njr/.../src/net/madz/test/stochastic/core/impl/processors/DynamicCaseProcessor.java:87 — concrete instance created via reflection: `final IExploreStrategy explorer = detectorType.newInstance();`
- programs/njr/.../src/net/madz/test/stochastic/core/impl/processors/DynamicCaseProcessor.java:104 — missed virtual call on the reflectively-created receiver: `explorer.doExplore(dimensions, iFilters.toArray(...), constraintCombination, dimensionIndex);` declared on interface IExploreStrategy
- programs/njr/.../src/net/madz/test/stochastic/utilities/annotations/DynamicCase.java:22 — annotation attribute supplies the Class: `Class<? extends IExploreStrategy> detector() default ExhaustiveExploreStrategy.class;`
- programs/njr/.../src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:40-41 — detector() delegates to the underlying annotation proxy (`return testCase.detector();`), so the Class value never appears as a bytecode class constant at the newInstance() site
- programs/njr/.../src/net/madz/test/stochastic/core/impl/explorers/ExhaustiveExploreStrategy.java:18 — ExhaustiveExploreStrategy is the sole implementor of IExploreStrategy; it is the only possible dynamic target of doExplore
