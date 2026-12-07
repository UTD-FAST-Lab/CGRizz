# SOOT #14: `b77_StaticImport.staticExportSets__MarshallerImpl.setProperty`

- member program: `url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8` (njr, cross-program)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **same**
- note: JAXB Marshaller created via library-internal reflective factory

## Representative

- edge: `net.xeoh.plugins.base.impl.classpath.locator.ClassPathLocator.findInCurrentClassPath()` → `java.util.logging.Logger.fine(java.lang.String)`
- pattern_class: `virtual_dispatch_empty_points_to_via_jdk_factory`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b50_ClassPathLocator.findInCurrentClassPath__ogger.fine/unsoundness_report.json) · run dir: [b50_ClassPathLocator.findInCurrentClassPath__ogger.fine](../../../../results_soot_njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b50_ClassPathLocator.findInCurrentClassPath__ogger.fine)

**toolLimitation.reason**

SPARK builds the call graph on-the-fly from the points-to graph: a virtual edge is created only when an AllocNode reaches the receiver's points-to set (OnFlyCallGraph.updatedNode -> OnFlyCallGraphBuilder.addType -> cm.addVirtualEdge). The receiver 'this.logger' is loaded from a field initialized by the JDK factory Logger.getLogger(), whose concrete 'new Logger(...)' allocation lives inside java.util.logging.LogManager. Those JDK logging bodies are not modeled (the methods are not built: MethodPAG.build only runs buildNormal for concrete, non-phantom methods, and the LogManager allocation/return chain is not reproduced), so no AllocNode propagates through getLogger's return into the field. The field's points-to set stays empty, addType is never called for this receiver, and Logger.fine is never added. In the very same statement the StringBuilder calls resolve because 'new StringBuilder()' is allocated directly in the application method, producing a concrete AllocNode whose points-to set immediately drives addType/addVirtualEdge. This was confirmed by annotation and trace: the pattern fires at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:880, where the static-factory assignment whose return value is stored into a same-class field (the empty-points-to receiver born in <init>) is detected, identifying this as the root-cause site of the missed virtual edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:167",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:880",
  "tools/soot/src/main/java/soot/jimple/spark/pag/MethodPAG.java:185"
 ],
 "codeSnippet": "p2set.forall(new P2SetVisitor() { public void visit(Node n) { if (n instanceof AllocNode) { ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } } }); // no AllocNode in this.logger's p2set => addType never fires for fine()"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/ClassPathLocator.java:55 — field 'protected final Logger logger' is initialized in <init> via the JDK factory 'Logger.getLogger(this.getClass().getName())'; the receiver of the missed call is this heap-typed field.
- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/ClassPathLocator.java:148 — 'this.logger.fine("... '" + pathSep + "': " + classpath)' : a virtual invoke on receiver this.logger (declared type java.util.logging.Logger), interleaved with StringBuilder.append/toString for the argument concatenation.
- java.util.logging.Logger.getLogger(String) (rt.jar) — returns the result of demandLogger(...); the concrete 'new Logger(...)' allocation occurs deep inside java.util.logging.LogManager (factory/registry), not at the call site, so no allocation flows back to the application unless the JDK logging bodies are modeled.

## Group member

- edge: `net.nexon.vindictus.itemcomparer.inport.StaticImport.staticExportSets()` → `com.sun.xml.internal.bind.v2.runtime.MarshallerImpl.setProperty(java.lang.String,java.lang.Object)`
- pattern_class: `virtual_dispatch_to_unallocated_library_impl`
- full report: [unsoundness_report.json](../../soot/runs/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/Soot/SPARK/b77_StaticImport.staticExportSets__MarshallerImpl.setProperty/unsoundness_report.json) · run dir: [b77_StaticImport.staticExportSets__MarshallerImpl.setPropert](../../soot/runs/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/Soot/SPARK/b77_StaticImport.staticExportSets__MarshallerImpl.setProperty)

**toolLimitation.reason**

SPARK resolves the virtual call m.setProperty() at line 1961 purely from the points-to set of the receiver local m: OnFlyCallGraphBuilder.addType(receiver, ...) is only invoked, and virtualCalls.resolve(type, ...) only adds a target, when a concrete allocation type reaches m. The only type that can reach m is com.sun.xml.internal.bind.v2.runtime.MarshallerImpl, but that object is allocated by new MarshallerImpl(...) inside JAXBContextImpl.createMarshaller(), which is reached ONLY through the JAXB service-provider reflective chain (ContextFinder.createContext via java.lang.reflect.Method.invoke). With the default SPARK config (cg.spark, no reflection log, types-for-invoke=false) OnFlyCallGraphBuilder installs DefaultReflectionModel, whose methodInvoke() adds no edge; moreover the reflective invoke lives inside javax.xml.bind library code (a Java-library class), so even the TypeBasedReflectionModel would fall back and add nothing. The root-cause give-up site has been CONFIRMED by annotation and execution trace to be DefaultReflectionModel.methodInvoke at OnFlyCallGraphBuilder.java:1140, which fires while analyzing the application caller StaticImport.staticExportSets and adds no edge for the reflective Method.invoke. Consequently the JAXB implementation is never traversed, no MarshallerImpl is ever allocated, the points-to set of m stays empty (holding at most the abstract library interface type), addType is never called with MarshallerImpl, and virtualCalls.resolve yields no edge to MarshallerImpl.setProperty. The lone static callee seen at the site, Boolean.<clinit>, comes from the constant Boolean.TRUE argument, not from resolving the dispatch receiver.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1140 (CONFIRMED by annotation+trace: DefaultReflectionModel.methodInvoke, the root-cause give-up point reached while analyzing the application caller StaticImport.staticExportSets when SPARK hits the reflective java.lang.reflect.Method.invoke; this handler adds NO edge, so MarshallerImpl is never allocated)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1120",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617"
 ],
 "codeSnippet": "public void methodInvoke(SootMethod container, Stmt invokeStmt) { if (container.getDeclaringClass().isJavaLibraryClass()) { super.methodInvoke(container, invokeStmt); return; } ... } // reflective Method.invoke inside javax.xml.bind library adds no edge -> MarshallerImpl never allocated -> addType never called with it -> virtualCalls.resolve(type, m.getType(), ref, ...) produces no setProperty target"
}
```

**evidence**

- programs/njr/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/src/net/nexon/vindictus/itemcomparer/inport/StaticImport.java:1959 — JAXBContext context = JAXBContext.newInstance(ItemSets.class); the abstract context is created through a factory, the concrete JAXBContextImpl is produced deep inside JDK library code
- programs/njr/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/src/net/nexon/vindictus/itemcomparer/inport/StaticImport.java:1960 — Marshaller m = context.createMarshaller(); the local m has static type javax.xml.bind.Marshaller (abstract library interface); its concrete object is a com.sun.xml.internal.bind.v2.runtime.MarshallerImpl allocated INSIDE the JAXB library, not in application code
- programs/njr/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/src/net/nexon/vindictus/itemcomparer/inport/StaticImport.java:1961 — m.setProperty(Marshaller.JAXB_FORMATTED_OUTPUT, Boolean.TRUE); INVOKEINTERFACE on the library type javax.xml.bind.Marshaller whose dynamic receiver type MarshallerImpl is never in SPARK's abstract heap
- JDK /opt/jdk8u342-b07 javax/xml/bind/ContextFinder.java:169-181,237-247 — Method m = spFactory.getMethod("createContext",...); context = m.invoke(null,...); the concrete JAXBContext/Marshaller implementation is produced purely through java.lang.reflect.Method.invoke inside the javax.xml.bind library, so the allocation of MarshallerImpl is unreachable from application code in SPARK
- JDK /opt/jdk8u342-b07 com/sun/xml/internal/bind/v2/runtime/JAXBContextImpl.java — createMarshaller() does new MarshallerImpl(this, null); this allocation site lives entirely in the excluded com.sun.* package and is only reached via the library-internal reflective factory chain
