# SOOT #35: `b124_myDatabase.closeDatabase__NullPointerException.<init>`

- member program: `url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8` (njr, cross-program)
- representative: `b138_OCPLinkManager$RxThread.run__NullPointerException.<init>` (group of 8, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: implicit JVM NullPointerException constructor not modeled

## Representative

- edge: `com.telsis.jocp.OCPLinkManager$RxThread.run()` → `java.lang.NullPointerException.<init>()`
- pattern_class: `implicit_jvm_exception_instantiation`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/Soot/SPARK/b138_OCPLinkManager%24RxThread.run__NullPointerException.%3Cinit%3E/unsoundness_report.json) · run dir: [b138_OCPLinkManager$RxThread.run__NullPointerException.<init](../../../../results_soot_njr/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/Soot/SPARK/b138_OCPLinkManager%24RxThread.run__NullPointerException.%3Cinit%3E)

**toolLimitation.reason**

Soot/SPARK builds the call graph solely from explicit InvokeExpr nodes found in the Jimple body of the caller. When a virtualinvoke is executed on a null receiver, the JVM itself allocates and initialises a NullPointerException before dispatching the virtual call; no explicit `new NullPointerException()` or `specialinvoke NullPointerException.<init>` statement appears in the Jimple representation of run(). Because OnFlyCallGraphBuilder.findReceivers() and getImplicitTargets() only iterate over statements that contain an InvokeExpr, and because the Jimple virtualinvoke at that call site is registered only as a VirtualCallSite for Selector.select, no edge to NullPointerException.<init> is ever generated. This is confirmed by annotation and trace at OnFlyCallGraphBuilder.findReceivers(), where the InstanceInvokeExpr branch (soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:817) registers only the explicit virtual-call target via addVirtualCallSite and emits no implicit NullPointerException.<init> edge for the null-receiver dereference. Soot has no mechanism to insert implicit-exception edges into the call graph for JVM-level null dereferences.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:817"
 ],
 "codeSnippet": "protected void findReceivers(SootMethod m, Body b) {\n  for (final Unit u : b.getUnits()) {\n    final Stmt s = (Stmt) u;\n    if (s.containsInvokeExpr()) { // only explicit invoke expressions are examined\n      InvokeExpr ie = s.getInvokeExpr();\n      if (ie instanceof InstanceInvokeExpr) {\n        // registers Selector.select as a VirtualCallSite; no implicit NPE edge added\n        addVirtualCallSite(s, m, receiver, iie, ...);\n      }\n    }\n  }\n}"
}
```

**evidence**

- programs/njr/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/src/com/telsis/jocp/OCPLinkManager.java:1266 — socketSelector field initialized to null in RxThread constructor
- programs/njr/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/src/com/telsis/jocp/OCPLinkManager.java:1292 — virtualinvoke socketSelector.select(1 * MILLISECONDS) dereferences the null socketSelector field; when socketSelector is still null (before a CONNECTING-state transition assigns Selector.open()), the JVM implicitly constructs and throws a NullPointerException at the invokevirtual dispatch site (bytecode PC 107), with no explicit `new NullPointerException()` instruction in the bytecode
- programs/njr/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8/url1d5e9d990f_Telsis_jOCP_tgz-pJ8-com_telsis_jocp_sampleApp_BasicOCPAppJ8.jar — bytecode disassembly confirms: PC 101 getfield #10 (socketSelector), PC 107 invokevirtual Selector.select:(J)I; the exception table covers only IOException (PC 100-123 -> handler 126), there is no NullPointerException entry — the NPE is purely implicit JVM behavior

## Group member

- edge: `Trading_Engine.myDatabase.closeDatabase()` → `java.lang.NullPointerException.<init>()`
- pattern_class: `implicit_jvm_thrown_exception_constructor`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b124_myDatabase.closeDatabase__NullPointerException.%3Cinit%3E/unsoundness_report.json) · run dir: [b124_myDatabase.closeDatabase__NullPointerException.<init>](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b124_myDatabase.closeDatabase__NullPointerException.%3Cinit%3E)

**toolLimitation.reason**

Soot/SPARK's call-graph builder only creates edges for statements that contain an explicit InvokeExpr, plus a fixed set of implicit edges (static-invoke/static-field-ref/new clinit edges, reflection, finalize). An implicitly JVM-thrown NullPointerException on a null dereference produces no Jimple statement (the 'connection.close()' call site is a single InvokeExpr whose base happens to be null at runtime), so SPARK never visits any 'new NullPointerException'/'<init>' instruction and never adds the caller->NullPointerException.<init> edge. SPARK does not model JVM-implicit runtime exceptions (NPE, ArrayIndexOutOfBoundsException, etc.) as call edges to their constructors. At PC 4 the getstatic on 'connection' only triggers a CLINIT edge for the field's declaring class, which is why the tool reports Ljava/lang/Object;.<clinit> at the site rather than the implicit NPE constructor. Confirmed by instrumentation at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:927: the InstanceInvokeExpr branch inside getImplicitTargets (the body of the s.containsInvokeExpr() loop, lines 918-930) is reached for the 'connection.close()' call site but contains no addEdge to NullPointerException.<init> — the method falls through to only the reflection/clinit cases, so the implicit-exception-constructor edge is never created.

**toolLimitation.rootCause**

design_decision

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:927 (confirmed by instrumentation; within getImplicitTargets, lines 916-979, the InstanceInvokeExpr branch at 918-930: iterates the caller's units but only emits reflection, clinit-on-static-invoke, clinit-on-static-field-ref, and clinit-on-new edges \u2014 no case for implicit NullPointerException construction)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-852 (findReceivers: explicit-edge path guarded by 's.containsInvokeExpr()', so only real InvokeExpr call sites yield edges)"
 ],
 "codeSnippet": "for (Unit u : source.retrieveActiveBody().getUnits()) {\n  final Stmt s = (Stmt) u;\n  if (s.containsInvokeExpr()) { /* reflection + static-invoke clinit */ }\n  if (s.containsFieldRef()) { /* static-field-ref clinit only */ }\n  if (s instanceof AssignStmt) { /* new / newarray clinit only */ }\n} // no branch models an implicitly JVM-thrown NullPointerException.<init>"
}
```

**evidence**

- programs/njr/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/src/Trading_Engine/myDatabase.java:382 — 'connection.close();' dereferences the static field 'connection' (type java.sql.Connection); when it is null the JVM implicitly constructs and throws java.lang.NullPointerException
- bytecode myDatabase.closeDatabase() PC 4: 'getstatic Field connection:Ljava/sql/Connection;' loads the (possibly null) static field
- bytecode myDatabase.closeDatabase() PC 7: 'invokeinterface java/sql/Connection.close:()V' is the null-dereference site; the NullPointerException.<init> edge observed dynamically originates from the JVM-synthesized allocation/construction at this instruction, not from any explicit 'new'/'invokespecial' in the method body
- the whole body is wrapped in a try { ... } catch (Exception e) at myDatabase.java:380-385, so the implicit NPE is caught locally and observed at runtime, but there is no explicit NullPointerException constructor call in either the source or the bytecode
