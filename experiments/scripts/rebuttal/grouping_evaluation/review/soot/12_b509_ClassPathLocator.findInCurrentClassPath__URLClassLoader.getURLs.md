# SOOT #12: `b509_ClassPathLocator.findInCurrentClassPath__URLClassLoader.getURLs`

- member program: `url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8` (njr, same program as representative)
- representative: `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` (group of 193, stratum `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`)
- draft verdict: strict **different**, realm **same**
- note: getSystemClassLoader/getParent JVM-bootstrap object, Launcher unmodeled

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

- edge: `net.xeoh.plugins.base.impl.classpath.locator.ClassPathLocator.findInCurrentClassPath()` → `java.net.URLClassLoader.getURLs()`
- pattern_class: `virtual_dispatch_on_jvm_bootstrap_object`
- full report: [unsoundness_report.json](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b509_ClassPathLocator.findInCurrentClassPath__URLClassLoader.getURLs/unsoundness_report.json) · run dir: [b509_ClassPathLocator.findInCurrentClassPath__URLClassLoader](../../soot/runs/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/Soot/SPARK/b509_ClassPathLocator.findInCurrentClassPath__URLClassLoader.getURLs)

**toolLimitation.reason**

SPARK resolves every virtual call purely from the receiver local's points-to set. OnFlyCallGraphBuilder.findReceivers (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:834, confirmed by annotation/trace) registers each InstanceInvokeExpr's receiver as a virtual call site, and OnFlyCallGraph.updatedNode then walks that receiver's P2Set and calls addType for each reaching AllocNode, which is what adds dispatch targets. The receiver 'loader' at line 161 is produced by ClassLoader.getSystemClassLoader() and ClassLoader.getParent(), whose concrete objects (Launcher$ExtClassLoader / AppClassLoader, both URLClassLoader subtypes) are allocated by JVM bootstrap / sun.misc.Launcher. Soot does not model sun.misc.Launcher, and its native-method model JavaLangClassLoaderNative handles only defineClass0/findBootstrapClass/findLoadedClass/getCallerClassLoader — it does not model getSystemClassLoader() or getParent() to return an abstract URLClassLoader object. Consequently no URLClassLoader AllocNode ever flows into 'loader', its points-to set is empty, addType is never invoked with a URLClassLoader type, and the virtual call getURLs() registered at OnFlyCallGraphBuilder.java:834 receives no target edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:834",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassLoaderNative.java:38"
 ],
 "codeSnippet": "PointsToSetInternal p2set = vn.getP2Set().getNewSet();\np2set.forall(new P2SetVisitor() { public void visit(Node n) {\n  if (n instanceof AllocNode) ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } });\n// 'loader' has an empty P2Set (no URLClassLoader alloc modeled), so addType is never called -> getURLs() missed"
}
```

**evidence**

- programs/njr/url5a01f2c1d9_core9_core_tgz-pJ8-io_core9_core_boot_BootstrapFrameworkJ8/src/net/xeoh/plugins/base/impl/classpath/locator/ClassPathLocator.java:155 — ClassLoader loader = ClassLoader.getSystemClassLoader(); the receiver originates from a JDK static accessor, not a local allocation
- programs/njr/.../ClassPathLocator.java:156-157 — while (loader != null && loader.getParent() != null) loader = loader.getParent(); loader is re-assigned by walking the delegation chain via ClassLoader.getParent()
- programs/njr/.../ClassPathLocator.java:160 — if (loader != null && loader instanceof URLClassLoader) guards the call; the concrete dynamic type is Launcher$ExtClassLoader (a URLClassLoader subtype)
- programs/njr/.../ClassPathLocator.java:161 — URL[] urls = ((URLClassLoader) loader).getURLs(); virtual invoke whose receiver 'loader' is cast to URLClassLoader
- JDK8 java/lang/ClassLoader.java:1428-1467 — getSystemClassLoader()/initSystemClassLoader() set field 'scl' from sun.misc.Launcher.getLauncher().getClassLoader(); the instance is created by JVM bootstrap
- JDK8 sun/misc/Launcher.java:122,282 — ExtClassLoader and AppClassLoader both 'extends URLClassLoader', so getURLs() is a legal dynamic target
