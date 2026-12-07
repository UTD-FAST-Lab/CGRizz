# SOOT #36: `b277_myDatabase.deleteAllTables__NullPointerException.<init>`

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

- edge: `Trading_Engine.myDatabase.deleteAllTables()` → `java.lang.NullPointerException.<init>()`
- pattern_class: `implicit_jvm_thrown_exception`
- full report: [unsoundness_report.json](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b277_myDatabase.deleteAllTables__NullPointerException.%3Cinit%3E/unsoundness_report.json) · run dir: [b277_myDatabase.deleteAllTables__NullPointerException.<init>](../../soot/runs/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/Soot/SPARK/b277_myDatabase.deleteAllTables__NullPointerException.%3Cinit%3E)

**toolLimitation.reason**

Soot's on-fly SPARK call-graph builder only creates edges from statements for which 's.containsInvokeExpr()' is true (plus synthetic CLINIT/FINALIZE/reflection/virtual-edge-summary kinds). This was confirmed by annotation and trace at OnFlyCallGraphBuilder.findReceivers, specifically the instance-invoke branch whose instrumented site is OnFlyCallGraphBuilder.java:826: the builder resolves only the explicit invoke target for the null-receiver instance-invoke statement and models no edge for the JVM-implicit exception constructor. An implicitly JVM-thrown NullPointerException has no corresponding Jimple invoke statement: the JVM allocates and runs NullPointerException.<init> internally when the null receiver 'connection' is dereferenced at the invokeinterface. Since no InvokeExpr exists for that allocation, SPARK never sees a call site for NullPointerException.<init> and omits the edge. At PC 3 it only resolves the explicit invokeinterface target (the Connection interface method), which is why staticCalleesAtSite reflects library/<clinit> artifacts rather than the implicit exception constructor.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:826",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:806",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:808"
 ],
 "codeSnippet": "for (final Unit u : b.getUnits()) {\n  final Stmt s = (Stmt) u;\n  if (s.containsInvokeExpr()) { ... addEdge(m, s, tgt); }  // only explicit invokes; no model for JVM-implicit exception <init> allocations\n}"
}
```

**evidence**

- programs/njr/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/src/Trading_Engine/myDatabase.java:8 — 'connection' is a private static field with no safe initializer; it is left null when the JDBC driver/connection setup fails.
- programs/njr/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/src/Trading_Engine/myDatabase.java:13-21 — Class.forName("org.sqlite.JDBC") and DriverManager.getConnection(...) are wrapped in try/catch that only prints; when the sqlite driver is absent both fail and 'connection' remains null.
- programs/njr/url4df616fce9_s3e0n1g1_prototype3_tgz-pJ8-Trading_Engine_MainJ8/src/Trading_Engine/myDatabase.java:176 — 'Statement statement = connection.createStatement();' dereferences the null static receiver, so the JVM implicitly allocates and initializes a NullPointerException (its <init>).
- bytecode deleteAllTables() PC 0: getstatic connection; PC 3: invokeinterface java/sql/Connection.createStatement — the missed callee NullPointerException.<init> is attributed to PC 3 because the null receiver dereference at this instruction is what triggers the implicit NPE; there is no explicit 'new NullPointerException' / 'specialinvoke <init>' in the body.
