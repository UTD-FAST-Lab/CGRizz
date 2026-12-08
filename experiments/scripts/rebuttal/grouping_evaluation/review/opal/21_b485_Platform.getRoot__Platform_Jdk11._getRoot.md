# OPAL #21: `b485_Platform.getRoot__Platform$Jdk11._getRoot`

- member program: `urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8` (njr, cross-program)
- representative: `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` (group of 45, stratum `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`)
- draft verdict: strict **different**, realm **different**
- note: Class.forName with runtime-built string name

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

- edge: `org.ibex.nestedvm.util.Platform.getRoot(java.io.File)` → `org.ibex.nestedvm.util.Platform$Jdk11._getRoot(java.io.File)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8/OPAL/0-CFA/b485_Platform.getRoot__Platform%24Jdk11._getRoot/unsoundness_report.json) · run dir: [b485_Platform.getRoot__Platform$Jdk11._getRoot](../../opal/runs/urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8/OPAL/0-CFA/b485_Platform.getRoot__Platform%24Jdk11._getRoot)

**toolLimitation.reason**

OPAL's reflection support resolves Class.forName only when its String argument is a compile-time StringConst. Here the forName argument is built at runtime (StringBuffer append of Platform.class.getName()+"$"+version derived from System.getProperty), so StringUtil.getString returns None and getPossibleForNameClasses yields no loaded class. Annotation and trace confirm this at ReflectionRelatedCallsAnalysis.scala:264 (handleForName), where getPossibleForNameClasses returns an empty set for this forName site and the call site is recorded as incomplete. Consequently ReflectionRelatedCallsAnalysis records no indirect newInstance/<init> target, so NewInstanceAnalysis.handleCallees iterates an empty indirect-callee set and introduces no concrete type into the points-to set of the singleton field p. Under the 0-CFA (TypeBasedPointsTo) iterator, p's points-to set therefore stays empty, and the virtual dispatch getRoot -> _getRoot resolves to no concrete target, dropping Platform$Jdk11._getRoot.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:264 (handleForName \u2014 confirmed site: getPossibleForNameClasses returns empty for the runtime-built forName name)",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/StringUtil.scala:71",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/TypesUtil.scala (getPossibleForNameClasses)",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:182"
 ],
 "codeSnippet": "expr match { case StringConst(_, v) => Some(v); case _ => None }  // forName class name must be a constant; runtime-built name -> None -> no loaded class -> empty points-to set for the singleton -> virtual _getRoot resolves to nothing"
}
```

**evidence**

- programs/njr/.../MazeGame_MazeJ8.jar!org/ibex/nestedvm/util/Platform.class static{} PC 2/21/257 — JVM version computed at runtime from System.getProperty("java.vm.name") and Float.valueOf(System.getProperty("java.specification.version")), then mapped to a version string ("Jdk11"/"Jdk12"/"Jdk13"/"Jdk14") stored in local 1
- Platform.class static{} PC 152-195 — the reflective class name is assembled at runtime via StringBuffer: Platform.class.getName() + "$" + versionString, i.e. a non-constant String
- Platform.class static{} PC 198 — invokestatic Class.forName(<runtime-built String>) loads the concrete subclass
- Platform.class static{} PC 201 — Class.newInstance() returns Object; PC 204 checkcast org/ibex/nestedvm/util/Platform; PC 207 putstatic p:Lorg/ibex/nestedvm/util/Platform; — the singleton field p only ever carries the declared (abstract) type Platform, never a concrete subtype
- Platform.class getRoot(File) PC 0/4 — getstatic p; invokevirtual Platform._getRoot(File); _getRoot is abstract on Platform and concrete only on subclasses (Platform$Jdk11._getRoot), so the edge depends entirely on the receiver type of p
- Platform$Jdk11.class — extends Platform and provides the concrete _getRoot(File); this is the only concrete subtype instantiated at runtime
