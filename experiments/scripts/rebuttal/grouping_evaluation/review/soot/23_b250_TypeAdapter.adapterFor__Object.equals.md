# SOOT #23: `b250_TypeAdapter.adapterFor__Object.equals`

- member program: `fitjava-1.1` (xcorpus, cross-program)
- representative: `b548_ogFactory.getCachedFactory__WeakHashtable.get` (group of 18, stratum `b548_ogFactory.getCachedFactory__WeakHashtable.get`)
- draft verdict: strict **different**, realm **different** Same
- note: Class receiver from unmodeled Field.getType/Method.getReturnType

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

- edge: `fit.TypeAdapter.adapterFor(java.lang.Class)` → `java.lang.Object.equals(java.lang.Object)`
- pattern_class: `virtual_dispatch_on_unmodeled_reflective_receiver`
- full report: [unsoundness_report.json](../../soot/runs/fitjava-1.1/Soot/SPARK/b250_TypeAdapter.adapterFor__Object.equals/unsoundness_report.json) · run dir: [b250_TypeAdapter.adapterFor__Object.equals](../../soot/runs/fitjava-1.1/Soot/SPARK/b250_TypeAdapter.adapterFor__Object.equals)

**toolLimitation.reason**

The receiver of type.equals(...) is a java.lang.Class object obtained through reflective library methods (Field.getType / Method.getReturnType / Class.getField / Class.getMethod). SPARK's PAG builder does not model the return values of these methods, so no AllocNode is ever created for them; the 'type' parameter's points-to set stays empty. SPARK resolves virtual calls on-the-fly only by iterating the receiver's points-to set (OnFlyCallGraph.updatedNode -> ofcgb.addType -> VirtualCalls.resolve -> cm.addVirtualEdge). With an empty receiver points-to set, addType is never invoked for this site, so the virtual edge to Object.equals is never created. The co-located static callees (boxed-type <clinit>, the class$ helper, and the ...Adapter <init>s) are added only because they derive from getstatic/static-invoke/new instructions that are independent of the receiver's points-to set. Confirmed by annotation/trace: the boundary call site is registered in OnFlyCallGraphBuilder.findReceivers (soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java, around line 830) via addVirtualCallSite, after which resolution depends entirely on the receiver's points-to set being populated — which never happens for the reflective Class receiver, so the Object.equals edge is dropped.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tool-src/src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java:442-450",
  "tool-src/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165-174",
  "tool-src/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-833 (findReceivers; confirmed via annotation/trace at line 830)"
 ],
 "codeSnippet": "PointsToSetInternal p2set = vn.getP2Set().getNewSet(); if (ofcgb.wantTypes(receiver)) { p2set.forall(new P2SetVisitor() { public void visit(Node n) { if (n instanceof AllocNode) ofcgb.addType(receiver, context, n.getType(), (AllocNode) n); } }); } // empty p2set for the reflective Class receiver => addType never fires => no edge to Object.equals"
}
```

**evidence**

- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:42-59 — adapterFor performs type.equals(...) on the Class-typed parameter 'type' (compiled as invokevirtual java/lang/Object.equals at PC 11,29,...,119,... since Class does not override equals)
- fitjava-1.1-sources/fit.jar fit.TypeAdapter.adapterFor PC 119 — invokevirtual #17 // Method java/lang/Object.equals:(Ljava/lang/Object;)Z, receiver is aload_0 (the 'type' parameter), arg is getstatic java/lang/Character.TYPE
- fitjava-1.1-sources/source/imp/java/src/fit/TypeAdapter.java:19-37 — on(Fixture,Class) forwards 'type' to adapterFor; on(Fixture,Field) passes field.getType() and on(Fixture,Method) passes method.getReturnType()
- fitjava-1.1-sources/source/imp/java/src/fit/FrameworkTest.java:19,23,26,29 — the Class object reaching adapterFor is produced purely reflectively: f.getClass().getField("sampleInt").getType() and f.getClass().getMethod("pi",...).getReturnType(); no class literal ever flows into 'type'
