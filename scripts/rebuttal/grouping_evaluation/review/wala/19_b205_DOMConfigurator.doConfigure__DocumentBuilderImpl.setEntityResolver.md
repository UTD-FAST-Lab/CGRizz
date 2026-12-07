# WALA #19: `b205_DOMConfigurator.doConfigure__DocumentBuilderImpl.setEntityResolver`

- member program: `url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8` (njr, same program as representative)
- representative: `b81_DOMConfigurator.doConfigure__DocumentBuilderImpl.setErrorHandler` (group of 2, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `org.apache.log4j.xml.DOMConfigurator.doConfigure(org.apache.log4j.xml.DOMConfigurator$ParseAction, org.apache.log4j.spi.LoggerRepository)` → `com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderImpl.setErrorHandler(org.xml.sax.ErrorHandler)`
- pattern_class: `jaxp_factory_reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../../../results_wala_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/WALA/0-CFA/b81_DOMConfigurator.doConfigure__DocumentBuilderImpl.setErrorHandler/unsoundness_report.json) · run dir: [b81_DOMConfigurator.doConfigure__DocumentBuilderImpl.setErro](../../../../results_wala_njr/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/WALA/0-CFA/b81_DOMConfigurator.doConfigure__DocumentBuilderImpl.setErrorHandler)

**toolLimitation.reason**

WALA's 0-CFA (makeZeroCFABuilder) resolves the virtual call DocumentBuilder.setErrorHandler purely from the points-to set of its receiver. That receiver is the return value of DocumentBuilderFactory.newDocumentBuilder(), which is abstract. WALA has no native/synthetic model for the JAXP factory chain: natives.xml models only java.lang.Class.newInstance / Constructor.newInstance (returning the synthetic Malleable type), but provides no model for javax.xml.parsers.DocumentBuilderFactory.newInstance() or DocumentBuilderFactory.newDocumentBuilder(). Because DocumentBuilderFactoryImpl is never instantiated (its selection happens through service-loader/Class.forName indirection inside the JDK), the abstract newDocumentBuilder() call has no concrete target, DocumentBuilderImpl is never allocated, and the points-to set of the setErrorHandler receiver stays empty — so the dispatch cross-product iterates over nothing and no edge is added. This was confirmed by annotation/trace at SSAPropagationCallGraphBuilder.java:1833 inside DispatchOperator.cpa(), which fires precisely when the dispatch receiver points-to set is empty, leaving the cross-product dispatch loop (lines 1841-1867) with no concrete receiver type and thus no resolved target.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/resources/natives.xml:262 \u2014 only java.lang.Class.newInstance is modeled (returns synthetic Malleable); no entry for javax.xml.parsers.DocumentBuilderFactory.newInstance / newDocumentBuilder",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1833 (confirmed) \u2014 inside DispatchOperator.cpa(); annotation/trace fires here when the dispatch receiver points-to set is empty (rhs[0] null/empty). The cross-product dispatch loop at lines 1841-1867 then iterates over nothing, getTargetForCall is never reached, and the DocumentBuilderImpl.setErrorHandler edge is silently dropped",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/impl/Util.java:366 \u2014 makeZeroCFABuilder wires the type-based reflection/native handling that lacks the JAXP factory model"
 ],
 "codeSnippet": "PointsToSetVariable v = rhs[rhsIndex];\nif (v.getValue() != null) {\n  IntIterator ptrs = v.getValue().intIterator();\n  while (ptrs.hasNext()) { ... handleAllReceivers(receiverVals, keys, addedNewTarget); }\n}\n// empty receiver points-to set (no DocumentBuilderImpl allocated) => zero dispatch targets"
}
```

**evidence**

- org/apache/log4j/xml/DOMConfigurator.class:doConfigure(ParseAction,LoggerRepository) PC 34 (line 694) — dbf = javax.xml.parsers.DocumentBuilderFactory.newInstance(); the JAXP factory internally selects the implementation class (DocumentBuilderFactoryImpl) via service-loader / Class.forName, so the concrete factory type is never a syntactic 'new' in the caller.
- org/apache/log4j/xml/DOMConfigurator.class:doConfigure(ParseAction,LoggerRepository) PC 99 (line 706) — var4 = dbf.newDocumentBuilder(); abstract DocumentBuilderFactory.newDocumentBuilder() whose concrete impl (DocumentBuilderFactoryImpl.newDocumentBuilder) allocates a com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderImpl and returns it as the declared abstract type javax.xml.parsers.DocumentBuilder.
- org/apache/log4j/xml/DOMConfigurator.class:doConfigure(ParseAction,LoggerRepository) PC 113 (line 708) — invokevirtual javax.xml.parsers.DocumentBuilder.setErrorHandler(ErrorHandler)V on receiver var4; the receiver's static type is the abstract DocumentBuilder, and its concrete runtime type DocumentBuilderImpl only exists if WALA modeled the factory chain above.
- org/apache/log4j/xml/DOMConfigurator.class LocalVariableTable — slot 3 'dbf':Ljavax/xml/parsers/DocumentBuilderFactory; and slot 4 receiver type Ljavax/xml/parsers/DocumentBuilder; confirming both are abstract JAXP types resolved only at runtime.

## Group member

- edge: `org.apache.log4j.xml.DOMConfigurator.doConfigure(org.apache.log4j.xml.DOMConfigurator$ParseAction, org.apache.log4j.spi.LoggerRepository)` → `com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderImpl.setEntityResolver(org.xml.sax.EntityResolver)`
- pattern_class: `reflection_service_provider_lookup_then_virtual_dispatch`
- full report: [unsoundness_report.json](../../wala/runs/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/WALA/0-CFA/b205_DOMConfigurator.doConfigure__DocumentBuilderImpl.setEntityResolver/unsoundness_report.json) · run dir: [b205_DOMConfigurator.doConfigure__DocumentBuilderImpl.setEnt](../../wala/runs/url0f7f8f6435_TimmiTBy_Epam_tgz-pJ8-com_epam_electricalappliance_RunnerJ8/WALA/0-CFA/b205_DOMConfigurator.doConfigure__DocumentBuilderImpl.setEntityResolver)

**toolLimitation.reason**

WALA 0-CFA cannot introduce the concrete com.sun...xerces DocumentBuilderFactoryImpl/DocumentBuilderImpl allocation into any points-to set. The concrete factory is instantiated inside JAXP FactoryFinder via Class.forName/Class.newInstance whose class-name argument is NOT a string constant (it comes from a service-provider lookup: system property, jaxp.properties, META-INF/services, or a runtime fallback). WALA's reflective class-factory modeling (ClassFactoryContextSelector) only synthesizes a concrete result type when the string argument is a compile-time constant (symbolTable.isStringConstant), so it returns no target here. As a result DocumentBuilderFactory.newInstance() and the abstract DocumentBuilderFactory.newDocumentBuilder() yield receivers with empty points-to sets, and the subsequent virtual call docBuilder.setEntityResolver(...) at PC 125 in doConfigure has no concrete receiver type to dispatch on, so DocumentBuilderImpl.setEntityResolver is never added to the call graph. This decision fires while analyzing the caller doConfigure and its reflective callee chain, not while analyzing the callee. This was confirmed by annotation and trace at the dispatch side-effect site com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1226, where the virtual-dispatch call site is registered as a DispatchOperator side-effect over the JAXP receiver's pointer key; because that receiver's points-to set remains empty (no concrete type synthesized by ClassFactoryContextSelector), the side-effect never resolves any target and the concrete DocumentBuilderImpl.setEntityResolver edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1226",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassFactoryContextSelector.java:98",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/ClassFactoryContextSelector.java:104"
 ],
 "codeSnippet": "int use = getUseOfStringParameter(invokeInstructions[0]);\nif (symbolTable.isStringConstant(use)) {\n  String className = StringStuff.deployment2CanonicalTypeString(symbolTable.getStringValue(use));\n  ...\n  if (klass != null) { return new JavaTypeContext(new PointType(klass)); }\n} // non-constant class-name (JAXP service-provider lookup) -> no target type synthesized"
}
```

**evidence**

- org/apache/log4j/xml/DOMConfigurator.class doConfigure(ParseAction,LoggerRepository) PC 31 — DocumentBuilderFactory.newInstance() obtains the concrete factory via JAXP service-provider lookup (ldc "javax.xml.parsers.DocumentBuilderFactory" at PC 16 then invokestatic DocumentBuilderFactory.newInstance).
- org/apache/log4j/xml/DOMConfigurator.class doConfigure(ParseAction,LoggerRepository) PC 93 — factory.newDocumentBuilder() : this is the abstract javax.xml.parsers.DocumentBuilderFactory.newDocumentBuilder(); the returned DocumentBuilder is stored in a local whose declared type is the abstract javax.xml.parsers.DocumentBuilder.
- org/apache/log4j/xml/DOMConfigurator.class doConfigure(ParseAction,LoggerRepository) PC 125 — invokevirtual javax.xml.parsers.DocumentBuilder.setEntityResolver(EntityResolver); the receiver local holds the abstract DocumentBuilder type, whose concrete runtime type is com.sun.org.apache.xerces.internal.jaxp.DocumentBuilderImpl.
- JDK javax/xml/parsers/DocumentBuilderFactory.newInstance() PC 4 — invokestatic FactoryFinder.find(Class,String): delegates the concrete-class selection to FactoryFinder.
- JDK javax/xml/parsers/FactoryFinder — resolves the concrete factory class name through system property / jaxp.properties / META-INF/services / a hard-coded fallback, then instantiates it via Class.forName(String,boolean,ClassLoader) (PC 15/41/48/65) and Class.newInstance() (PC 97). The class-name string is not a compile-time constant at the reflective instantiation site.
