# OPAL #32: `b719_oader.getResource__ClassLoader.getResource`

- member program: `url8af84d296f_mrcosta_gantt_generator_tgz-pJ8-org_gantt_generator_mrcpsp_RunJ8` (njr, cross-program)
- representative: `b167_oader.getResource__ClassLoader.getResource` (group of 9, stratum `pool`)
- draft verdict: strict **different**, realm **same**
- note: Method.invoke return of getContextClassLoader unmodeled, not abstract-type filter (unsure)

## Representative

- edge: `org.apache.log4j.helpers.Loader.getResource(Ljava/lang/String;)` → `java.lang.ClassLoader.getResource(Ljava/lang/String;)Ljava/net/URL;`
- pattern_class: `virtual_dispatch_on_abstract_type_with_empty_points_to_set`
- full report: [unsoundness_report.json](../../../../results_opal_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b167_oader.getResource__ClassLoader.getResource/unsoundness_report.json) · run dir: [b167_oader.getResource__ClassLoader.getResource](../../../../results_opal_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b167_oader.getResource__ClassLoader.getResource)

**toolLimitation.reason**

OPAL's ConfiguredMethodsPointsToAnalysis models JDK methods with empty bodies by creating an AllocationSiteDescription typed at the declared return type. For java.lang.Class.getClassLoader() this is java.lang.ClassLoader (an abstract class). Because filterNonInstantiableTypes=true is passed, the guard `canBeInstantiated(ClassLoader)` returns false (ClassLoader is abstract), so no points-to entry is added for the return-value definition site. Consequently, when CallGraphAnalysis resolves the invokevirtual ClassLoader.getResource at PC 139 the receiver's points-to set is empty, foreachType yields no types, and no callee is emitted. This was confirmed by annotation and trace check at the foreachType loop in CallGraphAnalysis.scala (lines 157-174): with an empty points-to set the loop body never executes, resolvedAnyType stays false, and the missed-edge diagnostic at line 180 fires.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:86-101",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:159-165",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:234-246",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157-174"
 ],
 "codeSnippet": "// ConfiguredMethodsPointsToAnalysis.scala:234-235\nval theInstantiatedType = FieldType(asd.instantiatedType).asObjectType\nif (!filterNonInstantiableTypes || canBeInstantiated(theInstantiatedType)) // canBeInstantiated returns false for abstract ClassLoader"
}
```

**evidence**

- programs/njr/url5a01f2c1d9.../url5a01f2c1d9_...jar (Loader.class) PC=93 — invokevirtual java/lang/Class.getClassLoader:()Ljava/lang/ClassLoader; stores result in local variable 1
- programs/njr/url5a01f2c1d9.../url5a01f2c1d9_...jar (Loader.class) PC=137-139 — aload_1 followed by invokevirtual java/lang/ClassLoader.getResource:(Ljava/lang/String;)Ljava/net/URL;; receiver is the ClassLoader returned by Class.getClassLoader()
- programs/njr/url5a01f2c1d9.../url5a01f2c1d9_...jar (Loader.class) PC=16 — invokestatic getTCL:()Ljava/lang/ClassLoader; also loads local variable 1 at PC=62 site; PC=139 site is specifically fed by Class.getClassLoader()
- /opt/jdk8u342-b07/jre/lib/rt.jar (ClassLoader): public abstract class java.lang.ClassLoader — ClassLoader is abstract; no concrete subtype is known to OPAL at the call site

## Group member

- edge: `org.apache.log4j.helpers.Loader.getResource(java.lang.String)` → `java.lang.ClassLoader.getResource(java.lang.String)`
- pattern_class: `reflection_native_receiver_untracked`
- full report: [unsoundness_report.json](../../opal/runs/url8af84d296f_mrcosta_gantt_generator_tgz-pJ8-org_gantt_generator_mrcpsp_RunJ8/OPAL/0-CFA/b719_oader.getResource__ClassLoader.getResource/unsoundness_report.json) · run dir: [b719_oader.getResource__ClassLoader.getResource](../../opal/runs/url8af84d296f_mrcosta_gantt_generator_tgz-pJ8-org_gantt_generator_mrcpsp_RunJ8/OPAL/0-CFA/b719_oader.getResource__ClassLoader.getResource)

**toolLimitation.reason**

Under 0-CFA TypeBasedPointsTo the virtual call java/lang/ClassLoader.getResource is resolved by iterating the receiver variable's points-to type set (CallGraphAnalysis.doHandleVirtualCall -> typeIterator.foreachType). The receiver (Loader.getTCL()'s return) ultimately originates from a reflective Method.invoke on the native Thread.getContextClassLoader(). OPAL's reflection analysis may add the indirect call to getContextClassLoader but does not propagate a concrete ClassLoader subtype back into the result's points-to set, and the native getContextClassLoader has no points-to/return model (ConfiguredNativeMethods only marks Thread.currentThread SideEffectFree with no allocation). As a result the receiver's points-to set is empty, foreachType iterates zero times, and no outgoing edge to ClassLoader.getResource is created. staticCalleesAtSite is empty, which is exactly the signature of an empty receiver points-to set. Confirmed by annotation and trace: the failure manifests in ReflectionRelatedCallsAnalysis.handleMethodInvoke at OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:874, where the Method.invoke targeting the native receiver getter (getContextClassLoader) is handled but yields no concrete ClassLoader subtype in the invoke result's points-to set.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:874",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156",
  "OPAL/tac/src/main/resources/reference.conf:220"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... project.instanceCall(...) ... } // empty receiver points-to set => body never runs => no callee edge"
}
```

**evidence**

- org/apache/log4j/helpers/Loader.class : getResource(String) PC 10-13 — the ClassLoader receiver local (var 1) is assigned the return value of invokestatic getTCL():Ljava/lang/ClassLoader;
- org/apache/log4j/helpers/Loader.class : getResource(String) PC 56 — invokevirtual java/lang/ClassLoader.getResource(Ljava/lang/String;)Ljava/net/URL; is invoked on that receiver; this is the missed virtual call
- org/apache/log4j/helpers/Loader.class : getTCL() PC 23-26 — the Method object is obtained reflectively via Class.getMethod("getContextClassLoader", null)
- org/apache/log4j/helpers/Loader.class : getTCL() PC 36-44 — the ClassLoader is produced by Method.invoke(Thread.currentThread(), null) followed by checkcast java/lang/ClassLoader; Method.invoke's declared return is Object and Thread.getContextClassLoader() is a native method, so no concrete ClassLoader subtype is ever allocated into this value
