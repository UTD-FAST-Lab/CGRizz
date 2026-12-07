# WALA #20: `b258_DOMConfigurator.doConfigure__DocumentBuilderFactoryImpl.newDocumentBuilder`

- member program: `url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8` (njr, cross-program)
- representative: `b271_DOMConfigurator.doConfigure__Object.getClass` (group of 2, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `org.apache.log4j.xml.DOMConfigurator.doConfigure(Lorg/apache/log4j/xml/DOMConfigurator$ParseAction;Lorg/apache/log4j/spi/LoggerRepository;)V` → `java.lang.Object.getClass()Ljava/lang/Class;`
- pattern_class: `virtual_dispatch_on_reflectively_created_receiver`
- full report: [unsoundness_report.json](../../../../results_wala_njr/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/WALA/0-CFA/b271_DOMConfigurator.doConfigure__Object.getClass/unsoundness_report.json) · run dir: [b271_DOMConfigurator.doConfigure__Object.getClass](../../../../results_wala_njr/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8/WALA/0-CFA/b271_DOMConfigurator.doConfigure__Object.getClass)

**toolLimitation.reason**

0-CFA resolves a virtual/dispatch call only by enumerating concrete InstanceKeys in the receiver's points-to set. The receiver 'dbf' is the return value of DocumentBuilderFactory.newInstance(), whose concrete type is produced by JDK-internal reflection (FactoryFinder -> Class.forName(...).newInstance()) that WALA's 0-CFA does not model. With no statically reachable allocation of a DocumentBuilderFactory subtype, the points-to set of 'dbf' is empty, so when processing the caller's invokevirtual at PC56 WALA never instantiates a receiver InstanceKey, getTargetsForCall's cross-product produces no element, and the edge to Object.getClass() is dropped — even though getClass() is a final method on Object that CHA would resolve trivially. Annotation and trace confirmed the limitation manifests in SSAPropagationCallGraphBuilder.java in the non-invariant dispatch branch (around line 1253), where the call is resolved exclusively via a DispatchOperator side effect registered with system.newSideEffect over the receiver's pointer keys; with an empty points-to set the side effect never fires and the edge is silently dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1253"
 ],
 "codeSnippet": "if (site.isDispatch()) { recv = v[0].getConcreteType(); } CGNode target = getTargetForCall(caller, site, recv, v); // f is only invoked per InstanceKey in the receiver pts-set; empty pts-set => no target, no edge"
}
```

**evidence**

- programs/njr/urlb879d9e865_ogotalski_elevator_tgz-pJ8-ElevatorTaskJ8.jar!org/apache/log4j/xml/DOMConfigurator.class:doConfigure(ParseAction,LoggerRepository) PC34-37 — local var 3 'dbf' is assigned from 'javax.xml.parsers.DocumentBuilderFactory.newInstance()' (invokestatic #203), an abstract factory whose concrete instance is produced by JDK-internal reflection
- programs/njr/...DOMConfigurator.class:doConfigure PC55-56 (line 856) — 'aload_3' loads 'dbf' then 'invokevirtual #104 java/lang/Object.getClass()Ljava/lang/Class;' — the missed edge; receiver is 'dbf'
- JDK rt.jar: javax.xml.parsers.DocumentBuilderFactory.newInstance() PC0-10 — delegates to 'javax.xml.parsers.FactoryFinder.find(Class,String)' which loads 'com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderFactoryImpl' via Class.forName(...).newInstance() reflection; no static 'new DocumentBuilderFactoryImpl' allocation is reachable
- Because the receiver 'dbf' (return of newInstance()) is created only through unmodeled reflection, its 0-CFA points-to set is empty, so the receiver of getClass() has no concrete InstanceKey

## Group member

- edge: `org.apache.log4j.xml.DOMConfigurator.doConfigure(DOMConfigurator$ParseAction, org.apache.log4j.spi.LoggerRepository)` → `com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderFactoryImpl.newDocumentBuilder()`
- pattern_class: `reflection_service_provider_factory`
- full report: [unsoundness_report.json](../../wala/runs/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/WALA/0-CFA/b258_DOMConfigurator.doConfigure__DocumentBuilderFactoryImpl.newDocumentBuilder/unsoundness_report.json) · run dir: [b258_DOMConfigurator.doConfigure__DocumentBuilderFactoryImpl](../../wala/runs/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/WALA/0-CFA/b258_DOMConfigurator.doConfigure__DocumentBuilderFactoryImpl.newDocumentBuilder)

**toolLimitation.reason**

The concrete DocumentBuilderFactoryImpl object is never created reflectively in WALA's model, so the points-to set of the newDocumentBuilder() receiver at DOMConfigurator.doConfigure is empty and the abstract virtual call resolves to no concrete target. WALA's reflection support (ReflectionOptions.FULL, on by default for the 0-CFA builder) intercepts Class.forName/loadClass only when the class-name string argument is a compile-time string constant at the reflective call site. Inside JDK's javax.xml.parsers.FactoryFinder the name passed to Class.forName flows from a runtime service-provider lookup (System.getProperty / jaxp.properties / META-INF services) joined with a fallback constant, so it is NOT a string constant at the forName call site. ClassFactoryContextSelector.getCalleeTarget therefore fails its isStringConstant/ConstantKey guard and returns null, no JavaTypeContext/PointType is synthesized for the reflectively-created object, and the DocumentBuilderFactoryImpl allocation is never introduced into the heap model. The abstract-factory design of JAXP (DocumentBuilderFactory.newInstance) hides the concrete implementation type behind this reflective indirection, so 0-CFA's type-based virtual dispatch has nothing to dispatch on. This was confirmed by annotation and trace instrumentation at SSAPropagationCallGraphBuilder.java:1242 (com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java): when analyzing the caller DOMConfigurator.doConfigure, the non-invariant virtual dispatch to newDocumentBuilder() is deferred to a DispatchOperator side-effect that fires only once the receiver's points-to set receives a concrete instance key; because the reflectively-created impl type is never modeled, that points-to set stays EMPTY and the DispatchOperator never resolves a target, dropping the edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1242",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassFactoryContextSelector.java:98",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassFactoryContextSelector.java:105-124",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ReflectionContextSelector.java:55",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/impl/Util.java:378"
 ],
 "codeSnippet": "if (symbolTable.isStringConstant(use)) {\n  String className = StringStuff.deployment2CanonicalTypeString(symbolTable.getStringValue(use));\n  ... return new JavaTypeContext(new PointType(klass)); }\n// non-constant forName arg (JAXP FactoryFinder) => falls through, returns null; no impl type modeled"
}
```

**evidence**

- programs/njr/.../url0f7f8f6435...RunnerJ8.jar!org/apache/log4j/xml/DOMConfigurator.class : doConfigure(ParseAction,LoggerRepository) PC 34 — receiver obtained via javax.xml.parsers.DocumentBuilderFactory.newInstance() (invokestatic #180), stored to local var 3 (astore_3).
- programs/njr/.../DOMConfigurator.class : doConfigure(...) PC 99 — invokevirtual javax/xml/parsers/DocumentBuilderFactory.newDocumentBuilder() on the local var 3 receiver; static receiver type is the ABSTRACT class DocumentBuilderFactory, runtime type is DocumentBuilderFactoryImpl.
- JDK rt.jar javax.xml.parsers.DocumentBuilderFactory.newInstance() — loads fallback class-name string 'com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderFactoryImpl' and delegates to javax.xml.parsers.FactoryFinder.find(Class,String).
- JDK rt.jar javax.xml.parsers.FactoryFinder.find/newInstance — resolves the concrete implementation class name at runtime from system property, jaxp.properties, or META-INF/services (falling back to the hard-coded name) and instantiates it reflectively via Class.forName(String,boolean,ClassLoader) followed by Class.newInstance() (invokestatic Class.forName + invokevirtual Class.newInstance).
