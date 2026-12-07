# SOOT #31: `b194_oader.getResource__ClassLoader.getResource`

- member program: `url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8` (njr, cross-program)
- representative: `b116_oader.getResource__ClassLoader.getResource` (group of 9, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: ClassLoader from getClassLoader0 native has empty points-to

## Representative

- edge: `org.apache.log4j.helpers.Loader.getResource(java.lang.String)` → `java.lang.ClassLoader.getResource(java.lang.String)`
- pattern_class: `native_call`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/Soot/SPARK/b116_oader.getResource__ClassLoader.getResource/unsoundness_report.json) · run dir: [b116_oader.getResource__ClassLoader.getResource](../../../../results_soot_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/Soot/SPARK/b116_oader.getResource__ClassLoader.getResource)

**toolLimitation.reason**

SPARK's PAG contains no allocation nodes that flow into the java.lang.Class.classLoader field. That field is written by the JVM internally during class loading, not by any Java-level putfield instruction visible to static analysis. Consequently, Class.getClassLoader0() returns a variable whose points-to set is empty in SPARK's PAG. The virtual call classLoader.getResource() is registered as a virtual call site in soot.jimple.toolkits.callgraph.OnFlyCallGraphBuilder.findReceivers() (confirmed at OnFlyCallGraphBuilder.java line 842, where the receiver is a java.lang.ClassLoader and addVirtualCallSite is invoked at line 817). When SPARK later resolves this virtual call at bytecode PC 133 in Loader.getResource(), it iterates over the empty points-to set of the receiver local variable and finds no AllocNode types, so no virtual dispatch target is added to the call graph.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:817-842",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165-173",
  "tools/soot/src/main/java/soot/jimple/spark/pag/MethodPAG.java:180-188"
 ],
 "codeSnippet": "// OnFlyCallGraph.java:165-173 \u2014 updatedNode processes only AllocNode entries in the points-to set\nPointsToSetInternal p2set = vn.getP2Set().getNewSet();\nif (ofcgb.wantTypes(receiver)) {\n  p2set.forall(new P2SetVisitor() {\n    public final void visit(Node n) {\n      if (n instanceof AllocNode) {\n        ofcgb.addType(receiver, context, n.getType(), (AllocNode) n);\n      }\n    }\n  });\n}\n// Class.classLoader field has no AllocNode in the PAG because no Java-level putfield exists for it;\n// therefore p2set is empty and addType is never called for the receiver at PC 133"
}
```

**evidence**

- programs/njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8.jar!/org/apache/log4j/helpers/Loader.class — bytecode offset 87: invokevirtual java/lang/Class.getClassLoader:()Ljava/lang/ClassLoader; — the ClassLoader receiver for the call at line 109 is obtained by calling Class.getClassLoader()
- programs/njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8.jar!/org/apache/log4j/helpers/Loader.class — bytecode offset 90: astore_1 stores the ClassLoader into local variable 1; bytecode offset 133: invokevirtual java/lang/ClassLoader.getResource:(Ljava/lang/String;)Ljava/net/URL; — the missed virtual dispatch on the ClassLoader receiver
- /opt/jdk8u342-b07/jre/lib/rt.jar!/java/lang/Class.class — Class.getClassLoader() calls getClassLoader0() at bytecode offset 1; Class.getClassLoader0() reads the internal field 'Class.classLoader' via getfield at bytecode offset 1 — this field is populated by the JVM during class loading with no Java-level putfield instruction

## Group member

- edge: `org.apache.log4j.helpers.Loader.getResource(java.lang.String)` → `java.lang.ClassLoader.getResource(java.lang.String)`
- pattern_class: `virtual_dispatch_on_native_produced_receiver`
- full report: [unsoundness_report.json](../../soot/runs/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/Soot/SPARK/b194_oader.getResource__ClassLoader.getResource/unsoundness_report.json) · run dir: [b194_oader.getResource__ClassLoader.getResource](../../soot/runs/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/Soot/SPARK/b194_oader.getResource__ClassLoader.getResource)

**toolLimitation.reason**

SPARK resolves the virtual call Loader.getResource -> ClassLoader.getResource on-the-fly: an edge is created only when a concrete AllocNode flows into the receiver local's points-to set, triggering OnFlyCallGraph.updatedNode -> OnFlyCallGraphBuilder.addType -> VirtualCalls.resolve. Here the receiver originates from the JDK native method java.lang.Class.getClassLoader0() (via the non-native wrapper Class.getClassLoader()). SPARK's native modeling for this chain does not deliver a usable abstract object to the receiver: the only model (JavaLangClassNative.java_lang_Class_getClassLoader0 assigning Environment.getClassLoaderObject(), an AnySubType(java.lang.ClassLoader) AllocNode) requires simulate-natives and a reachable native getClassLoader0, and is not effectively propagated into the on-the-fly call-graph receiver. As a result the receiver local's points-to set stays empty, updatedNode never visits an AllocNode for it, addType is never called for the call site, and no edge to ClassLoader.getResource is emitted. (Had AnySubType(ClassLoader) reached the receiver, VirtualCalls.resolve's AnySubType branch would have called FastHierarchy.resolveAbstractDispatch(ClassLoader, getResource) and recovered the base ClassLoader.getResource target.) CONFIRMED: instrumentation added to OnFlyCallGraphBuilder.findReceivers at src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:849 fires for the ClassLoader.getResource virtual call site (baseIsClassLoader && tgtRef.name == getResource), proving the site is reached and its receiver base type is ClassLoader, yet no outgoing edge to ClassLoader.getResource is ever emitted because the receiver's on-the-fly points-to set never receives an AllocNode — verifying the missing-model root cause.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:167-172",
  "src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:849 (confirmed: findReceivers reaches the ClassLoader.getResource virtual call site but emits no edge due to empty receiver points-to set)",
  "src/main/java/soot/jimple/toolkits/pointer/nativemethods/JavaLangClassNative.java:199-201",
  "src/main/java/soot/jimple/toolkits/pointer/representations/TypeConstants.java:65"
 ],
 "codeSnippet": "p2set.forall(new P2SetVisitor(){ public void visit(Node n){ if (n instanceof AllocNode) ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } }); // empty p2set for a native-produced ClassLoader receiver => addType never fires => no edge to ClassLoader.getResource"
}
```

**evidence**

- jar:org/apache/log4j/helpers/Loader.class — Loader.getResource(String) PC 87-90: receiver local (slot 1) is assigned the result of 'invokevirtual java.lang.Class.getClassLoader():java.lang.ClassLoader'
- jar:org/apache/log4j/helpers/Loader.class — Loader.getResource(String) PC 131-133: 'invokevirtual java.lang.ClassLoader.getResource(java.lang.String):java.net.URL' on that receiver (the exact missed call site, PC 133)
- jar:org/apache/log4j/helpers/Loader.class — PC 54-56: a second getResource call site whose receiver comes from getTCL() -> Thread.getContextClassLoader()
- JDK rt.jar java.lang.Class.getClassLoader() PC 1: delegates to native 'getClassLoader0():java.lang.ClassLoader'; the concrete receiver type (e.g. sun.misc.Launcher$AppClassLoader / URLClassLoader) is produced only inside native/JDK code and never via an application/library allocation site
