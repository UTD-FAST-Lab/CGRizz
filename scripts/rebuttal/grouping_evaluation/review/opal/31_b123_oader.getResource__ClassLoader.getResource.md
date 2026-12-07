# OPAL #31: `b123_oader.getResource__ClassLoader.getResource`

- member program: `url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8` (njr, cross-program)
- representative: `b167_oader.getResource__ClassLoader.getResource` (group of 9, stratum `pool`)
- draft verdict: strict **different**, realm **same**
- note: Method.invoke return unmodeled for ClassLoader receiver, not abstract-type filter (unsure)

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
- pattern_class: `virtual_dispatch_empty_pointsto_from_reflective_receiver`
- full report: [unsoundness_report.json](../../opal/runs/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/OPAL/0-CFA/b123_oader.getResource__ClassLoader.getResource/unsoundness_report.json) · run dir: [b123_oader.getResource__ClassLoader.getResource](../../opal/runs/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/OPAL/0-CFA/b123_oader.getResource__ClassLoader.getResource)

**toolLimitation.reason**

Under 0-CFA type-based points-to (TypeBasedPointsToCallGraphKey), the receiver of the virtual call ClassLoader.getResource is the value returned by getTCL(), which in turn is the checkcast-to-ClassLoader result of java.lang.reflect.Method.invoke(...). OPAL's MethodInvokeAnalysis models reflective invoke only to derive the indirect call edge to the invoked target; it never propagates a concrete return type of Method.invoke into the points-to set of the result variable. This was confirmed by annotation at MethodInvokeAnalysis.processNewCaller in ReflectionRelatedCallsAnalysis.scala:723, where Method.invoke's result variable (targetVarOption) is handled only for the indirect call edge and its return value is left unmodeled. Consequently the receiver's TypeBasedPointsToSet stays NoTypes (empty). In CallGraphAnalysis.doHandleVirtualCall, targets are produced by typeIterator.foreachType over the receiver's points-to set, so an empty set yields zero concrete callees — ClassLoader.getResource is never added. The abstract/JDK nature of java.lang.ClassLoader means there is also no precise static upper-type-bound allocation to fall back on; the call site is merely flagged incomplete.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:705",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:723"
 ],
 "codeSnippet": "typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe => if (isPossibleType(use, tpe) || additionalTypes.contains(tpe)) handleType(tpe) }  // empty receiver points-to set (NoTypes) from reflective Method.invoke => no concrete ClassLoader subtype => zero targets"
}
```

**evidence**

- org/apache/log4j/helpers/Loader.class : getResource(Ljava/lang/String;) PC 56 (line 96) — invokevirtual java/lang/ClassLoader.getResource; the receiver is local slot 1 (classLoader), declared type is the abstract java.lang.ClassLoader.
- org/apache/log4j/helpers/Loader.class : getResource PC 10 — the receiver classLoader is produced by invokestatic getTCL()Ljava/lang/ClassLoader; (the Thread context classloader), astore_1.
- org/apache/log4j/helpers/Loader.class : getTCL() PC 41-47 — the returned ClassLoader is obtained by java/lang/reflect/Method.invoke(Object,[Object]) then checkcast java/lang/ClassLoader; i.e. the receiver originates from a reflective Thread.getContextClassLoader() call, never from a concrete allocation site.
- org/apache/log4j/helpers/Loader.class : getTCL() PC 23-29 — the Method object itself is obtained reflectively via Class.getMethod("getContextClassLoader", null), so the concrete ClassLoader subtype is only known at runtime.
