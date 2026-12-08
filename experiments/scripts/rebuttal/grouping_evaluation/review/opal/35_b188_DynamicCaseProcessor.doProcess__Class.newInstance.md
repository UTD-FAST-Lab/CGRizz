# OPAL #35: `b188_DynamicCaseProcessor.doProcess__Class.newInstance`

- member program: `urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8` (njr, cross-program)
- representative: `b71_StringUtil.isEmpty__String.equals` (group of 4, stratum `pool`)
- draft verdict: strict **different**, realm **same**
- note: Class.newInstance getPossibleClasses fails on annotation-proxy return (unsure)

## Representative

- edge: `org.jczh.appliedxml.utils.StringUtil.isEmpty(Ljava/lang/String;)Z` → `java.lang.String.equals(Ljava/lang/Object;)Z`
- pattern_class: `virtual_dispatch_empty_pointsto_from_annotation_proxy`
- full report: [unsoundness_report.json](../../../../results_opal_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/OPAL/0-CFA/b71_StringUtil.isEmpty__String.equals/unsoundness_report.json) · run dir: [b71_StringUtil.isEmpty__String.equals](../../../../results_opal_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/OPAL/0-CFA/b71_StringUtil.isEmpty__String.equals)

**toolLimitation.reason**

OPAL's 0-CFA TypeBasedPointsTo builds points-to sets for def-sites strictly from the return points-to sets of resolved call targets (AbstractPointsToAnalysis.scala:195-202). The call `attributeAnnotation.name()` on the Attribute annotation interface has zero static callees because the JVM-generated annotation proxy class (a java.lang.reflect.Proxy subclass) is created dynamically at runtime and has no class file in either the project classpath or the JDK jars that OPAL loads. With zero targets, the points-to set for the return value of name() remains NoTypes (empty). This empty set propagates via handleCallParameter into the formal parameter str of StringUtil.isEmpty. When the analysis then processes str.equals("") inside isEmpty, the virtual-call dispatch loop typeIterator.foreachType in CallGraphAnalysis.scala (lines 157-174) iterates zero types and emits no call edge to String.equals. This confirmed omission was verified by instrumentation at CallGraphAnalysis.scala:182, which fires precisely when resolvedTypeCount == 0 and cbsTargets is empty for this call site.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157-182",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:195-202"
 ],
 "codeSnippet": "state.includeSharedPointsToSets(\n  defSiteObject,\n  targets.collect {\n    case target if target.method.descriptor.returnType.isReferenceType =>\n      currentPointsTo(defSiteObject, target, filter)\n  }, filter)"
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/utils/StringUtil.java:5 — str.equals("") is an invokevirtual on the String parameter str; PC 7 per bytecode dump
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:78-119 — StringUtil.isEmpty is called with arguments of the form attributeAnnotation.name(), where attributeAnnotation has declared type org.jczh.appliedxml.annotation.Attribute (a custom @interface annotation)
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/annotation/Attribute.java:10-15 — Attribute is declared as a Java annotation (@interface); its name() method returns java.lang.String; at runtime the JVM creates a dynamic Proxy object implementing this interface, but no concrete class file for that proxy exists in the project or JDK jars
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8.jar:StringUtil.class PC 7 — bytecode confirms invokevirtual #3 // Method java/lang/String.equals:(Ljava/lang/Object;)Z with receiver loaded via aload_0 (the String parameter str)

## Group member

- edge: `net.madz.test.stochastic.core.impl.processors.DynamicCaseProcessor.doProcess(net.madz.test.stochastic.core.TestContext, net.madz.test.stochastic.core.IDynamicCase)` → `java.lang.Class.newInstance()`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b188_DynamicCaseProcessor.doProcess__Class.newInstance/unsoundness_report.json) · run dir: [b188_DynamicCaseProcessor.doProcess__Class.newInstance](../../opal/runs/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/OPAL/0-CFA/b188_DynamicCaseProcessor.doProcess__Class.newInstance)

**toolLimitation.reason**

OPAL never emits a direct edge to java.lang.Class.newInstance; ClassNewInstanceAnalysis.handleNewInstance redirects the edge to the reflectively-instantiated type's constructor, which requires resolving the concrete type of the Class receiver via TypesUtil.getPossibleClasses. getPossibleClasses only succeeds for four def-site kinds: a class constant, Class.forName(String), Object.getClass(), or a primitive base-type load. Here the Class value originates from the annotation element @DynamicCase.detector() read through an annotation dynamic proxy and is carried into doProcess as the return value of the interface call IDynamicCase.detector(); under 0-CFA the def-site is an opaque virtual/proxy-call return with no class-constant source, so none of the four cases match and getPossibleClasses takes the final else branch and invokes failure(). Because the reflection highSoundness mode is disabled by default (cg.reflection.ReflectionRelatedCallsAnalysis.highSoundness = ""), ClassNewInstanceAnalysis.failure(callPC) does not fall back to all-constructors; it merely records the site via indirectCalls.addIncompleteCallSite(callPC) and adds no edge. Consequently neither the Class.newInstance edge nor any resolved constructor edge is produced. (Note: a class-constant source, such as the previous test case where a factory returned ConcreteStrategy.class, IS tracked by 0-CFA points-to and resolves successfully, which is why that test did not reproduce the miss.) CONFIRMED by annotation and trace: the missed edge is rooted even earlier, at the virtual-call resolution in CallGraphAnalysis.handleVirtualCall (CallGraphAnalysis.scala:187). Because the Class receiver's def-site is the opaque annotation-proxy/interface-return value, the points-to type iterator yields an EMPTY actualTypes set for that receiver var; typeIterator.foreachType therefore iterates zero possibleTgtType values, so resolvedTargetTypes == 0 and handleCall is never invoked for the newInstance site. The java.lang.Class.newInstance callee edge is never added, which means ClassNewInstanceAnalysis.processNewCaller is never triggered at all — so the getPossibleClasses/failure() path described above is never even reached. The empty-type-set / zero-resolved-target condition at CallGraphAnalysis.scala:187 is the confirmed code site of the missed edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:187",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/TypesUtil.scala:271",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:428",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:1411"
 ],
 "codeSnippet": "} else {\n    // TODO Support ClassLoader.loadClass, etc.?\n    failure()\n}  // TypesUtil.getPossibleClasses: the Class from the annotation-proxy/interface-return detector() matches no supported def-site; then ClassNewInstanceAnalysis.failure(callPC): HighSoundnessMode does not contain \"class\" (highSoundness=\"\"), so indirectCalls.addIncompleteCallSite(callPC) and no edge is added."
}
```

**evidence**

- programs/njr/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/src/net/madz/test/stochastic/core/impl/processors/DynamicCaseProcessor.java:86 — final Class<? extends IExploreStrategy> detectorType = dynamicCase.detector(); the Class receiver is the return value of the interface method IDynamicCase.detector(), it is not a class literal or Class.forName.
- programs/njr/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/src/net/madz/test/stochastic/core/impl/processors/DynamicCaseProcessor.java:87 — final IExploreStrategy explorer = detectorType.newInstance(); the missed reflective call at PC 106.
- programs/njr/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/src/net/madz/test/stochastic/core/impl/GlobalDimensionBasedDynamicCase.java:40 — public Class<? extends IExploreStrategy> detector() { return testCase.detector(); } the IDynamicCase implementation delegates to testCase.detector(), where testCase is the @DynamicCase annotation.
- programs/njr/urlac20d257ff_zhongdj_Madz_Stochastic_tgz-pJ8-net_madz_test_stochastic_core_impl_DynamicDemoJ8/src/net/madz/test/stochastic/utilities/annotations/DynamicCase.java:22 — Class<? extends IExploreStrategy> detector() default ExhaustiveExploreStrategy.class; the Class value is an annotation element, so at runtime it is produced by the annotation's dynamic proxy (sun.reflect.annotation.AnnotationInvocationHandler) and has NO class-constant def-site in any analyzed method's bytecode.
