# OPAL #1: `b146_CalendarParser.parse__SAXParserImpl.reset`

- member program: `url4e79c36700_JacenLakiir_Tivoo_tgz-pJ8-MainJ8` (njr, cross-program)
- representative: `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` (group of 103, stratum `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`)
- draft verdict: strict **different**, realm **same**
- note: SAXParserFactory.newInstance JAXP service lookup unmodeled (unsure)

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

- edge: `tivoo.input.CalendarParser.parse(java.lang.String)` → `com.sun.org.apache.xerces.internal.jaxp.SAXParserImpl.reset()`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/url4e79c36700_JacenLakiir_Tivoo_tgz-pJ8-MainJ8/OPAL/0-CFA/b146_CalendarParser.parse__SAXParserImpl.reset/unsoundness_report.json) · run dir: [b146_CalendarParser.parse__SAXParserImpl.reset](../../opal/runs/url4e79c36700_JacenLakiir_Tivoo_tgz-pJ8-MainJ8/OPAL/0-CFA/b146_CalendarParser.parse__SAXParserImpl.reset)

**toolLimitation.reason**

OPAL's TypeBasedPointsToCallGraphKey (0-CFA) resolves the virtual call parser.reset() by iterating the points-to set of the receiver variable (CallGraphAnalysis.doHandleVirtualCall via typeIterator.foreachType at CallGraphAnalysis.scala:157). The receiver's points-to set is empty of SAXParserImpl because no allocation of SAXParserImpl ever flows to it: the scheduled points-to analyses model only generic reflection (Class.forName, Class.newInstance, Constructor.newInstance via NewInstanceAnalysis and the ConfiguredNativeMethodsAnalysis entries) and have NO model for the JAXP FactoryFinder / ServiceLoader lookup performed by SAXParserFactory.newInstance(). Consequently the concrete factory type SAXParserFactoryImpl is never instantiated, its abstract-override newSAXParser() that allocates SAXParserImpl is never reached, and the receiver type set at the reset() call site never contains SAXParserImpl. foreachType therefore never yields SAXParserImpl, project.instanceCall(...,SAXParserImpl,'reset',...) is never invoked, and the edge is dropped. Since reset() is a concrete method already resolvable on the declared type SAXParser, the !isPrecise over-approximation fallback does not add the subtype target either. CONFIRMED: an instrumentation probe inserted at CallGraphAnalysis.scala:185 (the branch guarded by 'resolvedTargetTypeCount == 0 && cbsTargets.isEmpty' at line 181) fired for caller tivoo.input.CalendarParser.parse(java.lang.String) at the parser.reset() call site, proving the foreachType loop (lines 157-174) yielded zero concrete target types and the dynamically observed edge to SAXParserImpl.reset() was dropped exactly there.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152-187 (confirmed: foreachType dispatch loop at 157-174 yields no SAXParserImpl; empty-receiver detection probe fired at line 185)",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/cg/TypeBasedPointsToCallGraphKey.scala:45-52",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:90-115",
  "tools/opal/OPAL/tac/src/main/resources/reference.conf:266-312"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType =>\n  val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor)\n  handleCall(...) } // receiver points-to set has no SAXParserImpl -> reset() edge never created"
}
```

**evidence**

- programs/njr/url4e79c36700_JacenLakiir_Tivoo_tgz-pJ8-MainJ8/src/tivoo/input/CalendarParser.java:23-24 — static field SAX_PARSER_FACTORY initialized via javax.xml.parsers.SAXParserFactory.newInstance(), which internally calls javax.xml.parsers.FactoryFinder.find(...) to reflectively load the service-provider class com.sun.org.apache.xerces.internal.jaxp.SAXParserFactoryImpl by name (from system property / jaxp.properties / META-INF/services), so the concrete factory type is never allocated at an observable 'new' site.
- programs/njr/url4e79c36700_JacenLakiir_Tivoo_tgz-pJ8-MainJ8/src/tivoo/input/CalendarParser.java:61 — SAXParser parser = SAX_PARSER_FACTORY.newSAXParser(); newSAXParser() is an ABSTRACT method on javax.xml.parsers.SAXParserFactory. Its concrete override SAXParserFactoryImpl.newSAXParser() is the only code that allocates a com.sun.org.apache.xerces.internal.jaxp.SAXParserImpl (verified via javap: 'new com/sun/org/apache/xerces/internal/jaxp/SAXParserImpl'). Because SAXParserFactoryImpl is never in the factory's points-to set, newSAXParser() is never dispatched and SAXParserImpl is never allocated, so 'parser' has an empty points-to set.
- programs/njr/url4e79c36700_JacenLakiir_Tivoo_tgz-pJ8-MainJ8/src/tivoo/input/CalendarParser.java:70 — parser.reset(); a virtual call whose receiver 'parser' has static type javax.xml.parsers.SAXParser (an abstract class whose own reset() merely throws UnsupportedOperationException). The runtime concrete type is SAXParserImpl, whose reset() is the observed dynamic callee.
- JDK rt.jar javax.xml.parsers.SAXParserFactory.newInstance() — bytecode calls javax/xml/parsers/FactoryFinder.find(Ljava/lang/Class;Ljava/lang/String;) with the default impl name string; FactoryFinder performs reflective ServiceLoader / Class.forName-style lookup whose result type is not a compile-time constant reachable by 0-CFA.
