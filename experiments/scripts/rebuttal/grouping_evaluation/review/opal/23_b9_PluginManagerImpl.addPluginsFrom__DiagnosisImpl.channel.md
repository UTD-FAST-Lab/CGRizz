# OPAL #23: `b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, cross-program)
- representative: `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` (group of 45, stratum `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`)
- draft verdict: strict **different**, realm **different**
- note: Class.newInstance on Class passed as method parameter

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

- edge: `net.xeoh.plugins.base.impl.PluginManagerImpl.addPluginsFrom(java.net.URI, net.xeoh.plugins.base.options.AddPluginsFromOption[])` → `net.xeoh.plugins.diagnosis.local.impl.DiagnosisImpl.channel(java.lang.Class, net.xeoh.plugins.diagnosis.local.options.ChannelOption[])`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel/unsoundness_report.json) · run dir: [b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel](../../opal/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel)

**toolLimitation.reason**

The receiver type of the invokeinterface at PluginManagerImpl line 125 can only be DiagnosisImpl if the points-to set of the 'diagnosis' field contains a DiagnosisImpl allocation. That allocation is created only by c.newInstance() inside Spawner.spawnPlugin, so OPAL's NewInstanceAnalysis must resolve the concrete class behind the Class object 'c'. But 'c' is a method parameter, so TypesUtil.getPossibleClasses cannot trace it back to the DiagnosisImpl.class literal (which lives in the caller loadAdditionalPlugins) and bails out. With reflection high-soundness disabled by default, handleNewInstance's failure() path merely marks the call site incomplete and records no DiagnosisImpl.<init> indirect callee. This was confirmed by annotation: the else-branch of ReflectionRelatedCallsAnalysis.failure() at ReflectionRelatedCallsAnalysis.scala:441 executes for this call site, reaching indirectCalls.addIncompleteCallSite(callPC) at line 442 without adding any constructor matcher. Consequently NewInstanceAnalysis.handleCallees adds no DiagnosisImpl to the newInstance result points-to set, the diagnosis field stays effectively untyped for DiagnosisImpl, and the interface call channel() is never resolved to DiagnosisImpl.channel.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/TypesUtil.scala:135",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:441",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:182",
  "OPAL/tac/src/main/resources/reference.conf:1411"
 ],
 "codeSnippet": "if (defSite < 0) { return None; }  // Class value is a method parameter -> type unknown; failure() then addIncompleteCallSite (highSoundness=\"\" default), so NewInstanceAnalysis.handleCallees records no DiagnosisImpl.<init>"
}
```

**evidence**

- src/net/xeoh/plugins/base/impl/PluginManagerImpl.java:96 — field 'Diagnosis diagnosis' is declared with the interface type net.xeoh.plugins.diagnosis.local.Diagnosis, not the concrete DiagnosisImpl.
- src/net/xeoh/plugins/base/impl/PluginManagerImpl.java:125 — call site 'this.diagnosis.channel(PluginManagerTracer.class)' compiles to invokeinterface Diagnosis.channel at PC 10; the concrete receiver type must come from points-to.
- src/net/xeoh/plugins/base/impl/PluginManagerImpl.java:341 — 'this.diagnosis = (Diagnosis) this.spawner.spawnPlugin(DiagnosisImpl.class).plugin;' is the ONLY site that stores a value into the diagnosis field; the concrete type is produced by Spawner.spawnPlugin.
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:192 — 'public SpawnResult spawnPlugin(final Class c)' receives the class object as a METHOD PARAMETER, so the DiagnosisImpl.class constant is not visible inside this method's body.
- src/net/xeoh/plugins/base/impl/spawning/Spawner.java:211 — 'final Plugin spawnedPlugin = (Plugin) c.newInstance();' reflectively instantiates DiagnosisImpl via Class.newInstance(); this is the only allocation of DiagnosisImpl that ever flows to the diagnosis field.
