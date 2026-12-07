# OPAL #4: `b31_UnixRuntime.sys_fcntl_lock__Platform$Jdk14FileLock.position`

- member program: `urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8` (njr, cross-program)
- representative: `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` (group of 103, stratum `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`)
- draft verdict: strict **different**, realm **different** Same
- note: Class.forName with runtime-built string name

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

- edge: `org.ibex.nestedvm.UnixRuntime.sys_fcntl_lock(int, int, int)` → `org.ibex.nestedvm.util.Platform$Jdk14FileLock.position()`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8/OPAL/0-CFA/b31_UnixRuntime.sys_fcntl_lock__Platform%24Jdk14FileLock.position/unsoundness_report.json) · run dir: [b31_UnixRuntime.sys_fcntl_lock__Platform$Jdk14FileLock.posit](../../opal/runs/urlcf7851e92b_Triploblastic_CSCD350_FinalProject_tgz-pJ8-MazeGame_MazeJ8/OPAL/0-CFA/b31_UnixRuntime.sys_fcntl_lock__Platform%24Jdk14FileLock.position)

**toolLimitation.reason**

The concrete Platform$Jdk14 (and hence Platform$Jdk14FileLock) type only enters the analysis through the reflective allocation `Class.forName(name).newInstance()` in Platform's static initializer, where `name` is a runtime StringBuffer concatenation, not a string constant. OPAL's reflection analysis resolves a Class.forName class-name argument only when StringUtil.getString can prove the def-site is a StringConst; a dynamically-built (phi/concat) string yields no strings, so getPossibleForNameClasses returns nothing and the failure() branch fires. Annotation-based tracing confirmed this at handleForName in ReflectionRelatedCallsAnalysis.scala:261, where the empty-loadedClasses branch is entered for the Platform static-initializer forName call site. With highSoundness disabled by default in the 0-CFA config, failure() merely records an incomplete call site instead of over-approximating loaded classes. Consequently p's points-to set never contains Platform$Jdk14, p._lockFile never dispatches to Jdk14._lockFile, `new Jdk14FileLock` is never allocated, and the abstract-typed locks[] element at the position() call site (PC 404) has no concrete Jdk14FileLock receiver — so the caller sys_fcntl_lock -> Jdk14FileLock.position edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/StringUtil.scala:71",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/TypesUtil.scala:35",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:261"
 ],
 "codeSnippet": "private[reflection] def getString(stringDefSite: Int, stmts: Array[Stmt[V]]): Option[String] = {\n  val expr = stmts(stringDefSite).asAssignment.expr\n  expr match {\n    case StringConst(_, v) => Some(v)   // only constant strings resolved; concatenated forName arg -> None\n    case _                 => None\n  }\n}"
}
```

**evidence**

- programs/.../MazeGame_MazeJ8.jar!org/ibex/nestedvm/UnixRuntime.class : sys_fcntl_lock PC=404 — invokevirtual org.ibex.nestedvm.util.Seekable$Lock.position()J on locks[i], an element of the abstract-typed field GlobalState.locks:[Lorg/ibex/nestedvm/util/Seekable$Lock; whose concrete runtime element is a Platform$Jdk14FileLock
- programs/.../MazeGame_MazeJ8.jar!org/ibex/nestedvm/util/Platform.class : static initializer PC=198-207 — p = (Platform) Class.forName(<dynamic string>).newInstance(); the class name is built at runtime as Platform.getName() + "$" + jdkVer where jdkVer is "Jdk14"/"Jdk13"/"Jdk12"/"Jdk11" selected from java.specification.version. This is the only site that fixes the concrete Platform subtype.
- programs/.../MazeGame_MazeJ8.jar!org/ibex/nestedvm/util/Platform.class : lockFile(...) PC=0-10 — public static lockFile delegates to p._lockFile(...), a virtual call on the reflectively-created singleton p.
- programs/.../MazeGame_MazeJ8.jar!org/ibex/nestedvm/util/Platform$Jdk14.class : _lockFile(...) PC=52-59 — the sole allocation site `new Platform$Jdk14FileLock(...)`, reachable only if p points to a Platform$Jdk14 instance. The returned Seekable$Lock flows via Seekable.lock() into GlobalState.locks[] and is later the receiver of position() at the boundary.
