# OPAL #6: `b440_lecMSMomentum.getSTrade__Date.getTime`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` (group of 103, stratum `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`)
- draft verdict: strict **different**, realm **different** Same
- note: caller unreachable via JUnit reflective Method.invoke

## Representative

- edge: `net.xeoh.plugins.base.impl.classpath.locator.locations.JARClasspathLocation.listToplevelClassNamesForURI(Ljava/net/URI;)` → `java.util.jar.JarFile.entries()`
- pattern_class: `virtual_dispatch_empty_points_to`
- full report: [unsoundness_report.json](../../../../results_opal_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries/unsoundness_report.json) · run dir: [b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi](../../../../results_opal_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/OPAL/0-CFA/b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries)

**toolLimitation.reason**

OPAL's ConfiguredMethodsPointsToAnalysis handles body-empty JDK methods by creating a fake allocation of the declared return type, but guards this with filterNonInstantiableTypes=true and a canBeInstantiated check that rejects any type whose class file is abstract or an interface. URL.openConnection() is body-empty and its declared return type is the abstract class java.net.URLConnection. Because canBeInstantiated(URLConnection) returns false (the class file is marked abstract), no type is added to the points-to set of the return variable. This empty set cascades: the cast to JarURLConnection preserves the empty set; the virtual dispatch on connection (empty set) resolves no callee for getJarFile(); getJarFile() is therefore never marked reachable; and because getJarFile() is never analyzed, no type is contributed to jarFile's points-to set either. When CallGraphAnalysis.handleVirtualCall processes the jarFile.entries() site, it calls typeIterator.foreachType on an empty points-to set, the loop body never executes, and no edge is added for JarFile.entries(). CONFIRMED: instrumentation added to the handleVirtualCall method in CallGraphAnalysis.scala fired the 'virtual_dispatch_empty_points_to' marker for this exact call site. The confirmed code site is the foreachType loop at CallGraphAnalysis.scala:157 — because the receiver's points-to set is empty, the loop body never executes, resolvedAnyType remains false (with cbsTargets also empty), and the no-edge condition detected by the trace probe at CallGraphAnalysis.scala:185 holds, so no callee edge for JarFile.entries() is ever added.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:86-101",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:159-165",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/ConfiguredMethodsPointsToAnalysis.scala:234-235",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156-186 (CONFIRMED via annotation: handleVirtualCall foreachType loop at line 157 iterates zero times on the empty points-to set; no-edge condition observed by the trace probe at line 185)"
 ],
 "codeSnippet": "// ConfiguredMethodsPointsToAnalysis.scala:234-235 \u2014 filter that drops abstract return types:\nif (!filterNonInstantiableTypes || canBeInstantiated(theInstantiatedType))\n    state.includeSharedPointsToSet(...)\n// canBeInstantiated (lines 159-165): returns false when cf.isAbstract || cf.isInterfaceDeclaration\n// CallGraphAnalysis.scala:156 \u2014 virtual dispatch with empty PTS produces no edge:\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... }"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/locations/JARClasspathLocation.java:217-218 — connection is obtained by casting the return of new URI(...).toURL().openConnection() to JarURLConnection; URL.openConnection() is a body-empty JDK method whose declared return type is the abstract class java.net.URLConnection
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/locations/JARClasspathLocation.java:219 — jarFile is assigned from connection.getJarFile(); since OPAL's ConfiguredMethodsPointsToAnalysis models URL.openConnection() by attempting to create a fake allocation of its return type (URLConnection) but the canBeInstantiated check rejects abstract URLConnection, the points-to set of connection is empty; therefore the virtual dispatch on connection produces no callee for getJarFile(), which is never added as reachable
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/locations/JARClasspathLocation.java:221 — jarFile.entries() is a virtual call at PC 55 (line 221); with getJarFile() never reachable, nothing contributes any type to jarFile's points-to set; OPAL's foreachType iterates over zero types and adds no callee edge, producing the observed boundary

## Group member

- edge: `Selecting_Algothrim.lecMSMomentum.getSTrade(java.util.LinkedList)` → `java.util.Date.getTime()`
- pattern_class: `reflection_unreachable_caller`
- full report: [unsoundness_report.json](../../opal/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/OPAL/0-CFA/b440_lecMSMomentum.getSTrade__Date.getTime/unsoundness_report.json) · run dir: [b440_lecMSMomentum.getSTrade__Date.getTime](../../opal/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/OPAL/0-CFA/b440_lecMSMomentum.getSTrade__Date.getTime)

**toolLimitation.reason**

The missed edge is a trivially monomorphic virtual call (invokevirtual java.sql.Time.getTime inheriting java.util.Date.getTime) that OPAL's handlePreciseCall would resolve correctly if the enclosing method were analyzed. It is missed because the caller getSTrade is never reachable in OPAL's static call graph: the only path to it runs through Main.main -> JUnitCore.runClasses -> (JUnit) Method.invoke -> TestStrategyAndEval.testSV -> getSTrade. OPAL's reflection analysis resolves Method.invoke only when the reflect.Method object can be traced back to a getMethod/getDeclaredMethod allocation with resolvable constant name/class arguments. JUnit obtains its Method objects by scanning class members for the @Test annotation inside framework code, so the Method object does not trace to a constant getMethod call. In handleGetMethod the statement does not match the getDeclaredMethod/getMethod case, so it falls into the 'case _' branch; because HighSoundnessMode defaults to empty (cg.reflection.ReflectionRelatedCallsAnalysis.highSoundness = ""), it takes the else path: addIncompleteCallSite(callPC) and NoMethodsMatcher. No call edge from Method.invoke to testSV is created, testSV and getSTrade stay unreachable, and the Date.getTime call site inside getSTrade is never processed. Confirmed by annotation and trace: the else branch of 'case _' in handleGetMethod is taken at ReflectionRelatedCallsAnalysis.scala:955, which fires the [UNSOUNDNESS] reflection_unreachable_caller event (caller=Selecting_Algothrim.lecMSMomentum.getSTrade) before addIncompleteCallSite(callPC) and NoMethodsMatcher run.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:955",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:874",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:66",
  "OPAL/tac/src/main/resources/reference.conf:1411"
 ],
 "codeSnippet": "case _ =>\n  if (HighSoundnessMode.contains(\"method\")) { matchers += AllMethodsMatcher }\n  else { indirectCalls.addIncompleteCallSite(callPC); matchers = Set(NoMethodsMatcher) } // Method object not traced to a constant getMethod call -> no invoke target, caller stays unreachable"
}
```

**evidence**

- src/Trading_Engine/Main.java:13 — main entry point calls JUnitCore.runClasses(AllTestSuite.class); every @Test method is invoked by JUnit via java.lang.reflect.Method.invoke, so getSTrade is only reachable through reflective dispatch
- src/Test/TestStrategyAndEval.java:20 — testSV() is a JUnit @Test method (the only caller of getSTrade on the dynamic path); it is discovered by JUnit through annotation/reflection scanning and invoked via Method.invoke, matching the trace sun.reflect.NativeMethodAccessorImpl.invoke0 -> TestStrategyAndEval.testSV -> getSTrade
- src/Test/TestStrategyAndEval.java:90,110 — the reflectively-reached testSV is what actually calls strategy.getSTrade(listOfTrades)
- src/Selecting_Algothrim/lecMSMomentum.java:241 — call site tempRD.getTime().getTime(): ResultData.getTime() returns java.sql.Time, and getTime() is then invoked on that Time receiver
- src/Trading_Engine/ResultData.java:24 — ResultData.getTime() declared return type is java.sql.Time (import java.sql.Time at line 3)
- bytecode lecMSMomentum.getSTrade PC 69 — invokevirtual java/sql/Time.getTime:()J; java.sql.Time does not override getTime(), so the runtime target is the inherited java.util.Date.getTime(), which is the missed callee
