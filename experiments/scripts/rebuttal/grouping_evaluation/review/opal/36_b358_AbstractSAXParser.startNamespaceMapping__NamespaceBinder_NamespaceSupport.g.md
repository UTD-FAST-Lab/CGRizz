# OPAL #36: `b358_AbstractSAXParser.startNamespaceMapping__NamespaceBinder$NamespaceSupport.getURI`

- member program: `nekohtml-1.9.14` (xcorpus, same program as representative)
- representative: `b169_AbstractSAXParser.endNamespaceMapping__NamespaceBinder$NamespaceSupport.getDeclaredPrefixCount` (group of 3, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: XercesBridge non-constant Class.forName drops NamespaceSupport argument flow

## Representative

- edge: `org.apache.xerces.parsers.AbstractSAXParser.endNamespaceMapping()` → `org.cyberneko.html.filters.NamespaceBinder$NamespaceSupport.getDeclaredPrefixCount()`
- pattern_class: `argument_dropped_at_virtual_call_on_unresolved_reflective_receiver`
- full report: [unsoundness_report.json](../../../../results_opal_xcorpus/nekohtml-1.9.14/OPAL/0-CFA/b169_AbstractSAXParser.endNamespaceMapping__NamespaceBinder%24NamespaceSupport.getDeclaredPrefixCount/unsoundness_report.json) · run dir: [b169_AbstractSAXParser.endNamespaceMapping__NamespaceBinder$](../../../../results_opal_xcorpus/nekohtml-1.9.14/OPAL/0-CFA/b169_AbstractSAXParser.endNamespaceMapping__NamespaceBinder%24NamespaceSupport.getDeclaredPrefixCount)

**toolLimitation.reason**

The receiver of the missed interface call (AbstractSAXParser.fNamespaceContext) gets its points-to set solely from the 3rd parameter of AbstractSAXParser.startDocument. The NamespaceBinder$NamespaceSupport instance is allocated concretely (a normal 'new', which 0-CFA tracks fine) but it only reaches that parameter by being passed as an ARGUMENT of the call 'XercesBridge.getInstance().XMLDocumentHandler_startDocument(fDocumentHandler, ..., nsContext, ...)' inside DefaultFilter.startDocument. The RECEIVER of that call, XercesBridge.getInstance(), is the static field 'instance' that is populated ONLY by the reflective 'Class.forName(name).newInstance()' in XercesBridge.newInstanceOrNull. Under OPAL's TypeBasedPointsToCallGraphKey (0-CFA) no reflection call-graph analysis is scheduled (ReflectionRelatedCallsAnalysis is absent from the scheduler list; TamiFlex is inert without logs), so no indirect '<init>' callee is recorded at the newInstance site. NewInstanceAnalysis.handleCallees derives the newInstance points-to set exclusively from callees.indirectCallees(pc) filtered to '<init>', so with none recorded it yields the empty set. Consequently 'instance' has an empty points-to set, and in CallGraphAnalysis.doHandleVirtualCall the receiver loop 'typeIterator.foreachType(call.receiver ...)' for the XMLDocumentHandler_startDocument call iterates over nothing: the concrete bridge method body is never analyzed. Because that body is the only path by which the NamespaceSupport argument propagates to AbstractSAXParser.startDocument's parameter, fNamespaceContext's points-to set stays empty, and the SAME empty-receiver loop in doHandleVirtualCall fires again at endNamespaceMapping PC 4, dropping the edge to NamespaceBinder$NamespaceSupport.getDeclaredPrefixCount. The key distinction from a plain 'newInstance result stored in a field and read back' (which 0-CFA does resolve, because the field there directly aliases the newInstance def-site) is that here a concretely-allocated value is silently lost as an ARGUMENT of a call whose receiver is the unmodeled reflective object: with no receiver type, the callee that would forward the argument is never entered, so inter-procedural argument propagation is severed. CONFIRMED: instrumentation/annotation of the SA tool at CallGraphAnalysis.scala line 184 (the empty-receiver branch entered when 'resolvedAnyReceiverType' is false and 'cbsTargets' is empty after the 'typeIterator.foreachType(call.receiver.asVar, ...)' loop iterated over nothing) fired at runtime for this exact call site, verifying that the missed edge is dropped here because the receiver's points-to set is empty.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/cg/TypeBasedPointsToCallGraphKey.scala:45-52",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:182-194",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157-185 (confirmed: empty-receiver branch at line 184, where the dropped edge was observed at runtime via annotation)"
 ],
 "codeSnippet": "typeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType => ... handleCall(...) }  // receiver = XercesBridge.getInstance(); its points-to set is empty because no reflection analysis populated indirectCallees('<init>') for Class.newInstance(), so the bridge's XMLDocumentHandler_startDocument body (the only carrier of the NamespaceSupport argument) is never analyzed."
}
```

**evidence**

- super.jar!org/apache/xerces/parsers/AbstractSAXParser.class endNamespaceMapping() PC 4 — invokeinterface org/apache/xerces/xni/NamespaceContext.getDeclaredPrefixCount:()I on field fNamespaceContext (constant-pool #24). The declared/static type of fNamespaceContext is the interface org.apache.xerces.xni.NamespaceContext, so the concrete target is selected purely from the points-to set of the receiver; if that set is empty the call resolves to nothing.
- super.jar!org/apache/xerces/parsers/AbstractSAXParser.class startDocument(XMLLocator,String,NamespaceContext,Augmentations) PC 0-2 — 'aload_0; aload_3; putfield #24 fNamespaceContext'. fNamespaceContext is written ONLY here, from the 3rd parameter, so its points-to set equals whatever flows into the NamespaceContext parameter of AbstractSAXParser.startDocument across the document-handler chain.
- super.jar!org/cyberneko/html/HTMLConfiguration.class <init> PC 53-61 — 'new NamespaceBinder; dup; invokespecial NamespaceBinder.<init>; putfield fNamespaceBinder'. NamespaceBinder is created with a DIRECT new (not reflectively), so NamespaceBinder.<init> runs.
- super.jar!org/cyberneko/html/filters/NamespaceBinder.class <init> PC 4-? — 'new NamespaceBinder$NamespaceSupport; dup; invokespecial NamespaceBinder$NamespaceSupport.<init>; putfield fNamespaceContext'. This is the SINGLE concrete allocation site of NamespaceBinder$NamespaceSupport; its declared field type is exactly NamespaceBinder$NamespaceSupport. So the concrete type is created statically and is visible to 0-CFA at this point.
- super.jar!org/cyberneko/html/filters/NamespaceBinder.class startDocument PC 0-9 — passes its own fNamespaceContext (the NamespaceSupport instance) as the NamespaceContext (arg3) into 'invokespecial DefaultFilter.startDocument(XMLLocator,String,NamespaceContext,Augmentations)'. The NamespaceSupport now travels as a CALL ARGUMENT.
- super.jar!org/cyberneko/html/filters/DefaultFilter.class startDocument PC 7-19 — instead of calling the next handler directly, it does 'XercesBridge.getInstance().XMLDocumentHandler_startDocument(fDocumentHandler, locator, encoding, arg3 /*=nsContext*/, augs)'. The NamespaceSupport (arg3) is forwarded as an argument of a VIRTUAL call whose RECEIVER is XercesBridge.getInstance().
- super.jar!org/cyberneko/html/xercesbridge/XercesBridge.class getInstance() — 'getstatic instance; areturn'. The static field 'instance' is written only by the class initializer via makeInstance()->newInstanceOrNull(String), i.e. 'Class.forName(name).newInstance()'. Nothing else ever stores into 'instance', so its points-to set is exactly whatever the reflective newInstance produces.
- super.jar!org/cyberneko/html/xercesbridge/XercesBridge_2_2.class XMLDocumentHandler_startDocument(XMLDocumentHandler,XMLLocator,String,NamespaceContext,Augmentations) PC 0-7 — 'aload_1..aload 5; invokeinterface XMLDocumentHandler.startDocument(XMLLocator,String,NamespaceContext,Augmentations)'. ONLY this concrete bridge (inherited by XercesBridge_2_3) re-dispatches the 4-arg startDocument that carries the NamespaceContext onward to the next handler (eventually AbstractSAXParser.startDocument). This method body is the ONLY place the NamespaceSupport argument can reach AbstractSAXParser.startDocument's 3rd parameter.
- super.jar!org/cyberneko/html/filters/NamespaceBinder$NamespaceSupport.class — declared 'implements org.apache.xerces.xni.NamespaceContext'; overrides getDeclaredPrefixCount():I, which is the missed dynamic target.

## Group member

- edge: `org.apache.xerces.parsers.AbstractSAXParser.startNamespaceMapping()` → `org.cyberneko.html.filters.NamespaceBinder$NamespaceSupport.getURI(java.lang.String)`
- pattern_class: `virtual_dispatch_over_unresolved_receiver_type`
- full report: [unsoundness_report.json](../../opal/runs/nekohtml-1.9.14/OPAL/0-CFA/b358_AbstractSAXParser.startNamespaceMapping__NamespaceBinder%24NamespaceSupport.getURI/unsoundness_report.json) · run dir: [b358_AbstractSAXParser.startNamespaceMapping__NamespaceBinde](../../opal/runs/nekohtml-1.9.14/OPAL/0-CFA/b358_AbstractSAXParser.startNamespaceMapping__NamespaceBinder%24NamespaceSupport.getURI)

**toolLimitation.reason**

OPAL 0-CFA (TypeBasedPointsToCallGraphKey) resolves the invokeinterface NamespaceContext.getURI at PC 41 with a context-insensitive, type-based points-to lookup: TypeBasedPointsToTypeIterator.foreachType iterates only the ReferenceTypes already present in the receiver's points-to set (typesProperty.forNewestNTypes over the points-to set of field fNamespaceContext). CONFIRMED via annotation and trace at OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157-182: the typeIterator.foreachType loop over the receiver's actualTypes never executes its body for NamespaceBinder$NamespaceSupport (resolvedAnyType stays false), and the interface call over the unresolved receiver produces no callee edge (the [UNSOUNDNESS] virtual_dispatch_over_unresolved_receiver_type site logged at line 182). NamespaceBinder$NamespaceSupport never enters that set, so no concrete receiver type is available and getURI is omitted. The concrete NamespaceSupport reaches AbstractSAXParser.fNamespaceContext only through NamespaceBinder.startDocument -> DefaultFilter.startDocument -> XercesBridge.getInstance().XMLDocumentHandler_startDocument(...) -> XercesBridge_2_x.XMLDocumentHandler_startDocument -> documentHandler.startDocument(...), and the XercesBridge_2_x forwarder is instantiated only via Class.forName(className).newInstance() where className is a non-constant array/loop element. ClassForNameAnalysis obtains the class name through StringUtil.getString, which returns Some only for StringConst and None otherwise; on None the incomplete call site is recorded and, in default (non high-soundness) mode, no XercesBridge_2_x type is created. Consequently the bridge forwarder is never analyzed, the concrete NamespaceSupport argument is never propagated into AbstractSAXParser.startDocument's parameter and never stored into fNamespaceContext, so the receiver points-to set at PC 41 stays empty of NamespaceBinder$NamespaceSupport and the virtual-dispatch resolution produces no edge to getURI.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:182",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/TypeIterator.scala:700",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/StringUtil.scala:70",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/ReflectionRelatedCallsAnalysis.scala:290"
 ],
 "codeSnippet": "override def foreachType(use, typesProperty, additionalTypes)(handleType) = { typesProperty.forNewestNTypes(typesProperty.numTypes) { tpe => if (isPossibleType(use, tpe) || additionalTypes.contains(tpe)) handleType(tpe) } } // interface call resolved only over types already in the receiver points-to set; NamespaceSupport never arrives because Class.forName's name is non-constant -> StringUtil.getString: case StringConst(_,v)=>Some(v); case _=>None"
}
```

**evidence**

- super.jar!org/apache/xerces/parsers/AbstractSAXParser.class : startNamespaceMapping()V PC 37 getfield #24 fNamespaceContext then PC 41 invokeinterface org/apache/xerces/xni/NamespaceContext.getURI(Ljava/lang/String;)Ljava/lang/String; — the missed call is a virtual (interface) dispatch whose receiver is read from the interface-typed field fNamespaceContext (declared type org.apache.xerces.xni.NamespaceContext); the concrete target is chosen by the runtime type of that receiver object
- super.jar!org/apache/xerces/parsers/AbstractSAXParser.class : startDocument(XMLLocator,String,NamespaceContext,Augmentations) PC 0-2 aload_3 putfield #24 fNamespaceContext — the field read at the call site is written ONLY here, from the NamespaceContext method parameter; therefore the concrete receiver type at PC 41 can only be whatever concrete type flows into this startDocument parameter
- target-program/nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/filters/NamespaceBinder.java:158 — protected final NamespaceSupport fNamespaceContext = new NamespaceSupport(); this is the ONLY allocation of NamespaceBinder$NamespaceSupport (the missed concrete receiver type) in the whole program
- target-program/nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/filters/NamespaceBinder.java:254 — super.startDocument(locator,encoding,fNamespaceContext,augs); the concrete NamespaceSupport is passed as the NamespaceContext argument up the filter chain, the first hop toward AbstractSAXParser.fNamespaceContext
- target-program/nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/filters/DefaultFilter.java:94 — XercesBridge.getInstance().XMLDocumentHandler_startDocument(fDocumentHandler, locator, encoding, nscontext, augs); the concrete NamespaceSupport (nscontext) is forwarded ONLY through the XercesBridge indirection, never by a direct call that 0-CFA can follow
- target-program/nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/xercesbridge/XercesBridge.java:45-64 — makeInstance() picks a bridge class from a String[] {"...XercesBridge_2_3","...XercesBridge_2_2",...} by loop index and creates it via Class.forName(className).newInstance() in newInstanceOrNull(); className is a non-constant array/loop element at the forName use site, so the bridge object is instantiated purely reflectively
- target-program/nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/xercesbridge/XercesBridge_2_2.java:55-58 — XMLDocumentHandler_startDocument forwards documentHandler.startDocument(locator, encoding, nscontext, augs); this forwarder is the only step that would carry the concrete NamespaceSupport into AbstractSAXParser.startDocument's NamespaceContext parameter, but it lives in a class that 0-CFA never instantiates
