# SOOT #28: `b95_NamespaceBinder.endElement__XercesBridge.XMLDocumentHandler_endPrefixMapping`

- member program: `nekohtml-1.9.14` (xcorpus, cross-program)
- representative: `b89_StringUtil.isEmpty__String.equals` (group of 13, stratum `b89_StringUtil.isEmpty__String.equals`)
- draft verdict: strict **different**, realm **different** Same
- note: XercesBridge via Class.forName(name).newInstance, not annotation proxy

## Representative

- edge: `org.jczh.appliedxml.utils.StringUtil.isEmpty(java.lang.String)` → `java.lang.String.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_empty_points_to_set`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/Soot/SPARK/b89_StringUtil.isEmpty__String.equals/unsoundness_report.json) · run dir: [b89_StringUtil.isEmpty__String.equals](../../../../results_soot_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/Soot/SPARK/b89_StringUtil.isEmpty__String.equals)

**toolLimitation.reason**

SPARK builds the call graph on-the-fly from points-to sets. A virtual/instance call edge for `str.equals("")` is created only if the receiver Local `str` has at least one AllocNode in its points-to set, because OnFlyCallGraph.updatedNode iterates the receiver's p2set and invokes addType (which resolves the target) exclusively for AllocNode entries. The receiver `str` is a parameter whose incoming values are Strings returned by reflective annotation accessors (annotation proxy methods such as Attribute.name()/Element.prefix()) that SPARK does not model and assigns no allocation node. With an empty AllocNode set, updatedNode never calls addType for this site, so VirtualCalls.resolve is never reached and the java.lang.String.equals edge is omitted. The string literal "" is only the call argument and does not contribute to the receiver's points-to set. This was confirmed by instrumenting OnFlyCallGraphBuilder.findReceivers at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:835: the trace fires for the annotation-interface accessor whose receiver is a JDK dynamic proxy ($Proxy) SPARK does not model, returning a String whose value flows into the helper parameter with an empty points-to set, so addVirtualCallSite registers the site but updatedNode never resolves String.equals.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165-174",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:835"
 ],
 "codeSnippet": "p2set.forall(new P2SetVisitor() { public void visit(Node n) { if (n instanceof AllocNode) { ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } } }); // no AllocNode in receiver p2set => addType never called => no equals edge"
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/utils/StringUtil.java:5 — `return str == null || str.equals("")`: the receiver of the missed call is the method parameter `str` (declared type java.lang.String); the `""` literal is the argument, not the receiver.
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:78,82,93,95,99,101,107,109,117,119 — the dominant reachable call sites of StringUtil.isEmpty pass return values of reflective annotation accessors (attributeAnnotation.name(), elementAnnotation.prefix(), etc.). These Strings have no concrete `new` allocation site that SPARK can track, so they never become AllocNodes.
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:284 — BoundField.<init> (the caller context in the trace) is created inside getBoundFields, which is itself only reached through the reflective TypeAdapterFactory.create virtual dispatch and getDeclaredFields() enumeration.
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/TypeAdapterManager.java:96-97 — `for (TypeAdapterFactory factory : factories) factory.create(context, type)`: the ReflectiveTypeAdapterFactory target is reached only if SPARK propagates the `new ReflectiveTypeAdapterFactory(...)` allocation (line 62) through the ArrayList abstraction into the loop receiver.

## Group member

- edge: `org.cyberneko.html.filters.NamespaceBinder.endElement(org.apache.xerces.xni.QName, org.apache.xerces.xni.Augmentations)` → `org.cyberneko.html.xercesbridge.XercesBridge.XMLDocumentHandler_endPrefixMapping(org.apache.xerces.xni.XMLDocumentHandler, java.lang.String, org.apache.xerces.xni.Augmentations)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../soot/runs/nekohtml-1.9.14/Soot/SPARK/b95_NamespaceBinder.endElement__XercesBridge.XMLDocumentHandler_endPrefixMapping/unsoundness_report.json) · run dir: [b95_NamespaceBinder.endElement__XercesBridge.XMLDocumentHand](../../soot/runs/nekohtml-1.9.14/Soot/SPARK/b95_NamespaceBinder.endElement__XercesBridge.XMLDocumentHandler_endPrefixMapping)

**toolLimitation.reason**

The receiver of the XMLDocumentHandler_endPrefixMapping call in NamespaceBinder.endElement is the XercesBridge singleton, whose concrete subclass instance is created exclusively through Class.forName(className).newInstance(). SPARK's reflection model (TypeBasedReflectionModel/DefaultReflectionModel, active because no reflection-log is provided and safe-newinstance is off) treats Class.newInstance only by adding <init> call edges to classes in Scene.dynamicClasses(); it never creates an abstract heap allocation that flows back into the value returned by newInstance(). The XercesBridge_2_x classes are not registered as dynamic classes, so the receiver local's points-to set stays empty. During analysis of the caller, SPARK resolves the virtual call via addType()/VirtualCalls.resolve() driven by that points-to set; with an empty points-to set addType is never invoked for any XercesBridge type, so no edge to XMLDocumentHandler_endPrefixMapping is created. The site still shows getInstance and the <clinit> edges because those come from the static call and class-initialization, not from receiver type resolution. This was confirmed by annotation and trace: the instrumented classNewInstance handler in OnFlyCallGraphBuilder.java fired at the reflective site (OnFlyCallGraphBuilder.java:1100, inside the safe-newinstance-off else branch of classNewInstance declared at OnFlyCallGraphBuilder.java:1078), and the Scene.v().dynamicClasses() loop at OnFlyCallGraphBuilder.java:1103 only added <init> (NEWINSTANCE) edges without allocating a heap object for the returned receiver, leaving its points-to set empty and causing the XMLDocumentHandler_endPrefixMapping edge to be missed.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1078",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1100",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1103",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617"
 ],
 "codeSnippet": "// classNewInstance only adds <init> edges, no allocation flows to the returned receiver:\nfor (SootClass cls : Scene.v().dynamicClasses()) { SootMethod sm = cls.getMethodUnsafe(sigInit); if (sm != null) addEdge(source, s, sm, Kind.NEWINSTANCE); }\n// => receiver points-to set empty => addType()/virtualCalls.resolve(type,...,ref,...) never fires for the XMLDocumentHandler_endPrefixMapping site"
}
```

**evidence**

- nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/filters/NamespaceBinder.java:337 — call site XercesBridge.getInstance().XMLDocumentHandler_endPrefixMapping(fDocumentHandler, prefix, augs); virtual dispatch on the receiver returned by getInstance()
- nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/xercesbridge/XercesBridge.java:31 — static final XercesBridge instance = makeInstance(); the receiver singleton is produced reflectively
- nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/xercesbridge/XercesBridge.java:63 — newInstanceOrNull: return (XercesBridge) Class.forName(className).newInstance(); the concrete XercesBridge_2_x object is created only via reflective Class.forName(...).newInstance(), never via a normal 'new'
- nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/xercesbridge/XercesBridge.java:107 — default (no-op) XMLDocumentHandler_endPrefixMapping inherited by XercesBridge_2_1/_2_2/_2_3; this inherited base method is the concrete dynamic target observed at runtime
- nekohtml-1.9.14-sources/nekohtml-1.9.14/src/org/cyberneko/html/xercesbridge/XercesBridge_2_3.java:24 — class XercesBridge_2_3 extends XercesBridge_2_2 (does not override endPrefixMapping), so the call resolves to the inherited XercesBridge.XMLDocumentHandler_endPrefixMapping
