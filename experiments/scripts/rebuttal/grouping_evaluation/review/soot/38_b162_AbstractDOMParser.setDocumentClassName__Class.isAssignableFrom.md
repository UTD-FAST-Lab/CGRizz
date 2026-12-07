# SOOT #38: `b162_AbstractDOMParser.setDocumentClassName__Class.isAssignableFrom`

- member program: `nekohtml-1.9.14` (xcorpus, cross-program)
- representative: `b504_ogFactory.createFactory__Class.isAssignableFrom` (group of 5, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: Class.forName(param) in synthetic class$, no ClassConstantNode

## Representative

- edge: `org.apache.commons.logging.LogFactory.createFactory(java.lang.String, java.lang.ClassLoader)` → `java.lang.Class.isAssignableFrom(java.lang.Class)`
- pattern_class: `virtual_dispatch_empty_points_to`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b504_ogFactory.createFactory__Class.isAssignableFrom/unsoundness_report.json) · run dir: [b504_ogFactory.createFactory__Class.isAssignableFrom](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b504_ogFactory.createFactory__Class.isAssignableFrom)

**toolLimitation.reason**

SPARK's MethodNodeFactory.caseStaticInvokeExpr() creates a ClassConstantNode (representing a java.lang.Class allocation) only when the argument to Class.forName() is a compile-time StringConstant. The synthetic class$() method calls Class.forName(param) where param is a Local (the parameter variable), not a StringConstant. Therefore no ClassConstantNode is created in the PAG for class$()'s return value. Interprocedural PAG propagation then leaves the receiver local of the isAssignableFrom() virtual call site with an empty points-to set. Confirmed by annotation/trace: in OnFlyCallGraphBuilder.findReceivers() (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java, instrumented at line 821), the Class.isAssignableFrom() instance-invoke site is detected and registered via addVirtualCallSite() with the receiver Local, but because OnFlyCallGraph.updatedNode() only calls addType() when at least one AllocNode flows into the receiver VarNode, and none does, addType() is never triggered, VirtualCalls.resolve() is never called for this site, and the edge to java.lang.Class.isAssignableFrom() is never emitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:441-449",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:821"
 ],
 "codeSnippet": "public void caseStaticInvokeExpr(StaticInvokeExpr v) {\n  if (v.getArgCount() == 1 && v.getArg(0) instanceof StringConstant && ref.name().equals(\"forName\")\n      && ref.declaringClass().getName().equals(\"java.lang.Class\") && ref.parameterTypes().size() == 1) {\n    StringConstant classNameConst = (StringConstant) v.getArg(0);\n    caseClassConstant(ClassConstant.v(...));\n  } // If arg is a Local (non-constant), no ClassConstantNode is created -> receiver p2set stays empty\n}"
}
```

**evidence**

- programs/njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/org/apache/commons/logging/LogFactory.class: createFactory() bytecode PC 12-30 — loads/initializes the static field class$org$apache$commons$logging$LogFactory via invokestatic class$(String), assigning the result to a local of type java.lang.Class
- programs/njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/org/apache/commons/logging/LogFactory.class: createFactory() bytecode PC 34 — invokevirtual java/lang/Class.isAssignableFrom:(Ljava/lang/Class;)Z, receiver is the local java.lang.Class variable set at PC 12-30
- programs/njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/org/apache/commons/logging/LogFactory.class: synthetic class$(String) method bytecode PC 0-1 — aload_0 (loads parameter, a Local), then invokestatic java/lang/Class.forName:(Ljava/lang/String;)Ljava/lang/Class; — the string argument is a Local parameter, not a StringConstant

## Group member

- edge: `org.apache.xerces.parsers.AbstractDOMParser.setDocumentClassName(java.lang.String)` → `java.lang.Class.isAssignableFrom(java.lang.Class)`
- pattern_class: `reflection_class_object_virtual_dispatch`
- full report: [unsoundness_report.json](../../soot/runs/nekohtml-1.9.14/Soot/SPARK/b162_AbstractDOMParser.setDocumentClassName__Class.isAssignableFrom/unsoundness_report.json) · run dir: [b162_AbstractDOMParser.setDocumentClassName__Class.isAssigna](../../soot/runs/nekohtml-1.9.14/Soot/SPARK/b162_AbstractDOMParser.setDocumentClassName__Class.isAssignableFrom)

**toolLimitation.reason**

The receiver of the invokevirtual at PC 56 is a java.lang.Class object obtained purely through reflection (Class.forName inside the synthetic class$ method, cached in the static field class$org$w3c$dom$Document). SPARK's reflection model (DefaultReflectionModel.classForName) only materializes edges to the clinits of the loaded class; it never allocates an abstract java.lang.Class heap object nor assigns a concrete RefType to the Class-typed local/field that holds the forName result. Consequently the points-to set of the isAssignableFrom receiver local stays empty. Confirmed via annotation and trace: in OnFlyCallGraphBuilder.findReceivers (tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:828), the isAssignableFrom instance-invoke site is reached and registered against its java.lang.Class receiver local via addVirtualCallSite, but OnFlyCallGraphBuilder.addType — the only path that resolves instance-invoke targets — is driven by SPARK propagating a concrete Type into the receiver; with an empty points-to set it is never fired for this site, so virtualCalls.resolve(...) and cm.addVirtualEdge(... Class.isAssignableFrom ...) are never executed and the edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:828",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:582",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1043"
 ],
 "codeSnippet": "public void addType(Local receiver, Context srcContext, Type type, Context typeContext) {\n  final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);\n  if (rcvrToCallSites != null) { ... virtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly); ... }\n// never invoked for the isAssignableFrom receiver: classForName() only adds CLINIT edges and creates no Class allocation, so the receiver's points-to set is empty"
}
```

**evidence**

- super.jar!org/apache/xerces/parsers/AbstractDOMParser.class:setDocumentClassName PC 25-33 — the argument Class (local 2) is produced by ObjectFactory.findProviderClass(String,ClassLoader,boolean), which loads the class reflectively (Class.forName / ClassLoader.loadClass) and returns a java.lang.Class
- super.jar!org/apache/xerces/parsers/AbstractDOMParser.class:setDocumentClassName PC 34-55 — the receiver of the call is the static field class$org$w3c$dom$Document (a java.lang.Class), lazily initialized at PC 40-46 via the synthetic method class$("org.w3c.dom.Document")
- super.jar!org/apache/xerces/parsers/AbstractDOMParser.class:setDocumentClassName PC 56 — invokevirtual java.lang.Class.isAssignableFrom(java.lang.Class)Z, dispatched on the reflectively-obtained Class receiver with the reflectively-obtained Class argument
- super.jar!org/apache/xerces/parsers/AbstractDOMParser.class:class$(java.lang.String) PC 1 — synthetic accessor invokes java.lang.Class.forName(String); its returned Class object is the receiver of isAssignableFrom
