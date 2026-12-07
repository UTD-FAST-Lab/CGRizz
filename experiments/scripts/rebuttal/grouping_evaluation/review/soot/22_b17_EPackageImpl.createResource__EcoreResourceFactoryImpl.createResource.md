# SOOT #22: `b17_EPackageImpl.createResource__EcoreResourceFactoryImpl.createResource`

- member program: `url70997c83aa_Xilaew_risiko_tgz-pJ8-risiko_XMI2XMLtransformerJ8` (njr, cross-program)
- representative: `b548_ogFactory.getCachedFactory__WeakHashtable.get` (group of 18, stratum `b548_ogFactory.getCachedFactory__WeakHashtable.get`)
- draft verdict: strict **different**, realm **same**
- note: Class.newInstance yields no alloc (dynamicClasses empty); rep non-constant forName (unsure)

## Representative

- edge: `org.apache.commons.logging.LogFactory.getCachedFactory(Ljava/lang/ClassLoader;)` → `org.apache.commons.logging.impl.WeakHashtable.get(Ljava/lang/Object;)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b548_ogFactory.getCachedFactory__WeakHashtable.get/unsoundness_report.json) · run dir: [b548_ogFactory.getCachedFactory__WeakHashtable.get](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b548_ogFactory.getCachedFactory__WeakHashtable.get)

**toolLimitation.reason**

SPARK's MethodNodeFactory handles Class.forName() only when the string argument is a compile-time StringConstant. In createFactoryStore(), the argument to Class.forName() is a local variable that is the phi-join of a system property lookup and the fallback constant string, so SPARK does not recognise it as a constant and creates no ClassConstantNode. Without a ClassConstantNode flowing into the NewInstanceNode, PropWorklist never allocates a WeakHashtable alloc-node, so the points-to set of the 'factories' static field never contains WeakHashtable. The virtual call factories.get() in getCachedFactory (PC 17) therefore resolves only to Hashtable.get, missing WeakHashtable.get. This was confirmed by annotation/trace: the root cause fires in MethodNodeFactory.handleStmt at src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:148, where a static Class.forName() invocation with a non-StringConstant argument is detected for caller LogFactory.createFactoryStore, the exact site where SPARK declines to model the reflective instantiation.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:148",
  "tools/soot/src/main/java/soot/jimple/spark/solver/PropWorklist.java:201"
 ],
 "codeSnippet": "if (v.getArgCount() == 1 && v.getArg(0) instanceof StringConstant && ref.name().equals(\"forName\")\n    && ref.declaringClass().getName().equals(\"java.lang.Class\") && ref.parameterTypes().size() == 1) {\n  // This is a call to Class.forName \u2014 only modelled when arg is a StringConstant\n  StringConstant classNameConst = (StringConstant) v.getArg(0);\n  caseClassConstant(ClassConstant.v(\"L\" + classNameConst.value.replaceAll(\"\\\\.\", \"/\") + \";\"));\n}"
}
```

**evidence**

- LogFactory.class (bytecode, createFactoryStore): PC 2-8 — calls getSystemProperty("org.apache.commons.logging.LogFactory.HashtableImpl", null) and stores the result in local var; PC 15-21 — if result is null, falls back to the string constant "org.apache.commons.logging.impl.WeakHashtable"; PC 22-23 — invokes Class.forName(localVar) where the argument is a phi-join of the system-property result and the fallback constant, so the argument is NOT a StringConstant at the Jimple level
- LogFactory.class (bytecode, createFactoryStore): PC 27-34 — calls Class.newInstance() on the forName result and casts to java.util.Hashtable; the concrete runtime type WeakHashtable is discarded by the checkcast
- LogFactory.class (bytecode, getCachedFactory): PC 13 — getstatic factories (declared type java.util.Hashtable); PC 17 — invokevirtual java/util/Hashtable.get — SPARK's points-to set for 'factories' contains only Hashtable (from the fallback new Hashtable() at createFactoryStore PC 74-80), not WeakHashtable
- LogFactory.class (field declaration): 'protected static java.util.Hashtable factories' — declared as Hashtable; at runtime holds a WeakHashtable instance produced by the reflective createFactoryStore() method

## Group member

- edge: `org.eclipse.emf.ecore.impl.EPackageImpl.createResource(java.lang.String)` → `org.eclipse.emf.ecore.xmi.impl.EcoreResourceFactoryImpl.createResource(org.eclipse.emf.common.util.URI)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../soot/runs/url70997c83aa_Xilaew_risiko_tgz-pJ8-risiko_XMI2XMLtransformerJ8/Soot/SPARK/b17_EPackageImpl.createResource__EcoreResourceFactoryImpl.createResource/unsoundness_report.json) · run dir: [b17_EPackageImpl.createResource__EcoreResourceFactoryImpl.cr](../../soot/runs/url70997c83aa_Xilaew_risiko_tgz-pJ8-risiko_XMI2XMLtransformerJ8/Soot/SPARK/b17_EPackageImpl.createResource__EcoreResourceFactoryImpl.createResource)

**toolLimitation.reason**

The concrete factory EcoreResourceFactoryImpl is instantiated only through Class.newInstance() in the caller. SPARK's DefaultReflectionModel.classNewInstance (OnFlyCallGraphBuilder.java:1078) models such calls solely by adding call-graph edges to the <init> constructors of Scene.v().dynamicClasses() (classes supplied via -dynamic-class/-dynamic-package), which is empty by default. It never creates a points-to allocation object of the reflected type for the newInstance() return value, so the receiver of the subsequent invokeinterface Resource$Factory.createResource has no EcoreResourceFactoryImpl object in its points-to set. SPARK therefore resolves the virtual call only to ResourceFactoryImpl.createResource (the sole type reaching the receiver via a literal 'new' in the catch branch) and misses EcoreResourceFactoryImpl.createResource. Confirmed by annotation and trace check at OnFlyCallGraphBuilder.java:1101, where the empty-dynamicClasses() branch of classNewInstance fired for this caller/site, emitting the [UNSOUNDNESS] reflection_indirect_instantiation marker.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1101",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:929",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:237"
 ],
 "codeSnippet": "public void classNewInstance(SootMethod source, Stmt s) {\n  if (options.safe_newinstance()) { ... }\n  else { for (SootClass cls : Scene.v().dynamicClasses()) { SootMethod sm = cls.getMethodUnsafe(sigInit); if (sm != null) addEdge(source, s, sm, Kind.NEWINSTANCE); } }\n  // dynamicClasses() is empty by default; no points-to object is created for the newInstance() result"
}
```

**evidence**

- programs/njr/url70997c83aa_Xilaew_risiko_tgz-pJ8-risiko_XMI2XMLtransformerJ8/extracted_jar/org/eclipse/emf/ecore/impl/EPackageImpl.class (createResource, PC 15-30) — the receiver stored into static field 'resourceFactory' is created reflectively: CommonPlugin.loadClass("org.eclipse.emf.ecore.xmi", "org.eclipse.emf.ecore.xmi.impl.EcoreResourceFactoryImpl") -> Class.newInstance() -> checkcast Resource$Factory -> putstatic resourceFactory
- EPackageImpl.createResource PC 37-44 — the catch(Throwable) fallback branch does a literal 'new ResourceFactoryImpl()' into the same static field; this is the concrete allocation SPARK does see, yielding the staticCalleesAtSite ResourceFactoryImpl.createResource
- EPackageImpl.createResource PC 52-56 — call site: getstatic resourceFactory; invokeinterface Resource$Factory.createResource(URI). The receiver's points-to set only contains the literally-new'd ResourceFactoryImpl, never the reflectively-made EcoreResourceFactoryImpl
- extracted_jar/org/eclipse/emf/common/CommonPlugin.class (loadClass) — uses Class.forName(className) to load the class name string, confirming the instantiation path is fully reflective
- extracted_jar/org/eclipse/emf/ecore/xmi/impl/EcoreResourceFactoryImpl.class — the dynamically-observed concrete target declaring createResource(URI) is present on the classpath but never allocated via a Jimple NewExpr
