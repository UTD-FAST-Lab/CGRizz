# OPAL #28: `b306_StaticImport.staticExportSets__MarshallerImpl.setProperty`

- member program: `url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8` (njr, cross-program)
- representative: `b65_ConfigFile.write__AbstractMarshallerImpl.marshal` (group of 13, stratum `b65_ConfigFile.write__AbstractMarshallerImpl.marshal`)
- draft verdict: strict **same**, realm **same**
- note: JAXB provider reflective bootstrap leaves Marshaller receiver empty

## Representative

- edge: `com.my.config.ConfigFile.write(com.my.config.Config)` → `javax.xml.bind.helpers.AbstractMarshallerImpl.marshal(java.lang.Object, java.io.File)`
- pattern_class: `service_provider_reflective_instantiation_unmodeled_library_runtime`
- full report: [unsoundness_report.json](../../../../results_opal_njr/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/OPAL/0-CFA/b65_ConfigFile.write__AbstractMarshallerImpl.marshal/unsoundness_report.json) · run dir: [b65_ConfigFile.write__AbstractMarshallerImpl.marshal](../../../../results_opal_njr/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/OPAL/0-CFA/b65_ConfigFile.write__AbstractMarshallerImpl.marshal)

**toolLimitation.reason**

OPAL's 0-CFA (TypeBasedPointsToCallGraphKey) resolves an invokeinterface/invokevirtual exclusively from the receiver variable's points-to set. While analyzing the caller ConfigFile.write, doHandleVirtualCall asks the type iterator for the receiver's types and foreachType iterates ONLY the concrete types present in that points-to set. Because the concrete Marshaller subtype is produced inside the unmodeled JAXB/JDK service-provider+reflection chain (no `new`, no configured method model), no type ever flows into the points-to set of `marshaller`. foreachType therefore yields no target and emits no callee; the abstract-subtype fallback only flags the call site as incomplete (addIncompleteCallSite) rather than adding the missed edge. CONFIRMED via annotation + trace: instrumenting CallGraphAnalysis.scala:174 (the close of the typeIterator.foreachType loop in doHandleVirtualCall) showed the loop body never executes for this call site — resolvedTargetTypeCount stays 0 — and the immediately following resolvedTargetTypeCount == 0 branch (line 176) fired the [UNSOUNDNESS] marker (pattern service_provider_reflective_instantiation_unmodeled_library_runtime) for caller ConfigFile.write at the Marshaller.marshal site, proving no concrete receiver type was available and no edge to AbstractMarshallerImpl.marshal was emitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.secondaryRootCause**

precision_tradeoff

**toolLimitation.implicatedComponent**

Points-to-based call-graph virtual-call resolution (TypeBasedPointsToCallGraphKey / TypesBasedPointsToTypeIterator) combined with absent reflection/service-provider models for JAXB (JAXBContext.newInstance, ContextFinder, createMarshaller). ConfiguredMethodsPointsToAnalysis + reference.conf provide no model that seeds the concrete Marshaller type.

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:174",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:178",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:427",
  "OPAL/tac/src/main/resources/reference.conf:257"
 ],
 "codeSnippet": "typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe => if (isPossibleType(use, tpe) || additionalTypes.contains(tpe)) handleType(tpe) }  // 0-CFA foreachType: only concrete types in the receiver's (empty) points-to set become callees; reflectively-created Marshaller type is absent, so no edge is added."
}
```

**evidence**

- src/com/my/config/ConfigFile.java:22 — JAXBContext jaxb = JAXBContext.newInstance(clazz): the JAXBContext is obtained via the JAXB service-provider lookup, not a visible `new`.
- src/com/my/config/ConfigFile.java:23 — Marshaller marshaller = jaxb.createMarshaller(): receiver of the missed call is the return value of an abstract method; the concrete Marshaller is created inside the JAXB runtime.
- src/com/my/config/ConfigFile.java:25 — marshaller.marshal(config, file): the missed call site; static receiver type is the interface javax.xml.bind.Marshaller.
- bytecode ConfigFile.write PC 45 — invokestatic javax/xml/bind/JAXBContext.newInstance([Ljava/lang/Class;)Ljavax/xml/bind/JAXBContext;
- bytecode ConfigFile.write PC 52 — invokevirtual javax/xml/bind/JAXBContext.createMarshaller:()Ljavax/xml/bind/Marshaller; (abstract; no concrete subtype in scope)
- bytecode ConfigFile.write PC 74 — invokeinterface javax/xml/bind/Marshaller.marshal:(Ljava/lang/Object;Ljava/io/File;)V — the missed virtual/interface call (matches boundary PC 74, line 25).
- JDK rt.jar — javax.xml.bind.helpers.AbstractMarshallerImpl is `abstract` and `implements javax.xml.bind.Marshaller`; it provides the inherited marshal(Object,File). The concrete runtime marshaller (e.g. com.sun.xml.internal.bind.v2.runtime.MarshallerImpl) extends AbstractMarshallerImpl, so the dynamic dispatch lands on AbstractMarshallerImpl.marshal.
- JDK rt.jar — JAXBContext.newInstance(...) delegates to javax.xml.bind.ContextFinder.find(...), which performs safeLoadClass/Class.forName + reflective newInstance of the concrete JAXBContext implementation (service-provider lookup). No concrete Marshaller/JAXBContext type is ever instantiated via a `new` instruction observable by the analysis.

## Group member

- edge: `net.nexon.vindictus.itemcomparer.inport.StaticImport.staticExportSets()` → `com.sun.xml.internal.bind.v2.runtime.MarshallerImpl.setProperty(String, Object)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/OPAL/0-CFA/b306_StaticImport.staticExportSets__MarshallerImpl.setProperty/unsoundness_report.json) · run dir: [b306_StaticImport.staticExportSets__MarshallerImpl.setProper](../../opal/runs/url78eec0e0b6_Orikuro_vic_tgz-pJ8-net_nexon_vindictus_itemcomparer_inport_StaticImportJ8/OPAL/0-CFA/b306_StaticImport.staticExportSets__MarshallerImpl.setProperty)

**toolLimitation.reason**

For the interface call m.setProperty at StaticImport.staticExportSets, OPAL's 0-CFA (TypeBasedPointsToCallGraphKey) resolves the virtual call by iterating the receiver's points-to set. Because the concrete Marshaller implementation (MarshallerImpl) originates from the JAXB provider bootstrap — JAXBContext.newInstance reflectively loads and instantiates the provider via ContextFinder.safeLoadClass/Class.forName with a non-constant, service-loader-derived class name, then returns MarshallerImpl from a reflectively-built JAXBContextImpl.createMarshaller() — no MarshallerImpl type is ever added to the points-to set of m. OPAL's reflection model (NewInstanceAnalysis / ReflectionRelatedCallsAnalysis) only introduces an allocated type when the reflectively-loaded class name is statically resolvable; the JAXB service-provider lookup is not, so the receiver points-to set stays empty of concrete types. This is confirmed at the code site NewInstanceAnalysis.handleCallees (OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:206): handleCallees iterates callees.indirectCallees for an <init> callee to add the allocated type to the returned reference's points-to set; because the reflective class name (JAXB ContextFinder.safeLoadClass -> Class.forName) is not statically resolvable there is no <init> indirect callee, so addedConcreteType stays false, no concrete type is added, and the annotated trace fires the [UNSOUNDNESS] reflection_indirect_instantiation marker at line 206. In doHandleVirtualCall the receiver is a non-precise IsMObjectValue/IsSObjectValue on interface Marshaller, so typeIterator.foreachType iterates the (empty-of-concrete-types) points-to set and never emits a target for MarshallerImpl.setProperty; the site is only flagged incomplete.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:206"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... } // actualTypes is the receiver's points-to set; for m:Marshaller it holds no concrete MarshallerImpl because the JAXB provider is instantiated via unmodeled reflective service-provider lookup, so foreachType (TypeIterator.scala:705 forNewestNTypes) yields no target."
}
```

**evidence**

- programs/njr/url78eec0e0b6_.../src/net/nexon/vindictus/itemcomparer/inport/StaticImport.java:1959 — JAXBContext context = JAXBContext.newInstance(ItemSets.class); the JAXB provider is located and instantiated reflectively by javax.xml.bind.ContextFinder (safeLoadClass -> Class.forName + reflective factory invocation of com.sun.xml.internal.bind.v2.ContextFactory), producing a JAXBContextImpl whose concrete type never flows into analyzed code.
- programs/njr/url78eec0e0b6_.../src/net/nexon/vindictus/itemcomparer/inport/StaticImport.java:1960 — Marshaller m = context.createMarshaller(); m is declared with interface type javax.xml.bind.Marshaller; the concrete com.sun.xml.internal.bind.v2.runtime.MarshallerImpl is created inside the reflectively-loaded JAXBContextImpl.createMarshaller().
- programs/njr/url78eec0e0b6_.../src/net/nexon/vindictus/itemcomparer/inport/StaticImport.java:1961 — m.setProperty(Marshaller.JAXB_FORMATTED_OUTPUT, Boolean.TRUE); interface (virtual) dispatch on javax.xml.bind.Marshaller whose runtime type MarshallerImpl was never added to the receiver points-to set.
- jdk8u342 rt.jar — javax/xml/bind/ContextFinder.class: static newInstance(String,String,ClassLoader,Map) uses safeLoadClass(...) (Class.forName) then reflectively invokes the provider factory; the provider class name comes from system property / META-INF/services / ServiceLoader, i.e. not a compile-time constant.
- jdk8u342 rt.jar — com/sun/xml/internal/bind/v2/runtime/MarshallerImpl.class confirms the concrete implementation type observed dynamically at the call site.
