# SOOT #27: `b62_Demo.main__Unsafe.objectFieldOffset`

- member program: `Unsafe7` (cats, cross-program)
- representative: `b3_Demo.main__Unsafe.compareAndSwapObject` (group of 13, stratum `b3_Demo.main__Unsafe.compareAndSwapObject`)
- draft verdict: strict **same**, realm **same**
- note: Constructor.newInstance unmodeled; Unsafe receiver empty points-to

## Representative

- edge: `cats.unsafe1.unsafe.Demo.main(String[])` → `sun.misc.Unsafe.compareAndSwapObject(Object,long,Object,Object)`
- pattern_class: `native_call`
- full report: [unsoundness_report.json](../../../../results_soot_cats/Unsafe1/Soot/SPARK/b3_Demo.main__Unsafe.compareAndSwapObject/unsoundness_report.json) · run dir: [b3_Demo.main__Unsafe.compareAndSwapObject](../../../../results_soot_cats/Unsafe1/Soot/SPARK/b3_Demo.main__Unsafe.compareAndSwapObject)

**toolLimitation.reason**

SPARK's DefaultReflectionModel.contructorNewInstance() does not model Constructor.newInstance() as creating an instance of the constructor's declaring class. It only adds edges to constructors of classes pre-listed in Scene.dynamicClasses(); sun.misc.Unsafe is not in that set, so no allocation node for Unsafe ever enters the pointer assignment graph. This was confirmed by annotation: in soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java (DefaultReflectionModel.contructorNewInstance, confirmed at OnFlyCallGraphBuilder.java:1125 in the annotated tool), the dynamicClasses() loop adds no NEWINSTANCE edge for the reflective newInstance call site at Demo.main, so the [UNSOUNDNESS] probe fires. Consequently, addType() is never called for the 'unsafe' local, the virtual call site for compareAndSwapObject registered in receiverToSites never fires, and the edge is never added to the call graph. Even if the edge were discovered, sun.misc.Unsafe.compareAndSwapObject is a native method whose signature is not handled in SunMiscUnsafeNative.simulateMethod (which only handles allocateInstance), but the primary miss occurs before that point: the virtual dispatch is never resolved because the receiver has an empty points-to set.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1099-1132 (confirmed root-cause site at line 1125, DefaultReflectionModel.contructorNewInstance)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:803-812",
  "tools/soot/src/main/java/soot/jimple/toolkits/pointer/nativemethods/SunMiscUnsafeNative.java:42-51"
 ],
 "codeSnippet": "public void contructorNewInstance(SootMethod source, Stmt s) {\n  if (options.safe_newinstance()) { for (SootMethod tgt : EntryPoints.v().allInits()) { addEdge(...); } }\n  else { for (SootClass cls : Scene.v().dynamicClasses()) { /* sun.misc.Unsafe not listed */ } }\n  // no type fact flows into the PAG for the returned Unsafe instance\n} // => virtual call site for compareAndSwapObject never resolved"
}
```

**evidence**

- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:14 — Unsafe instance obtained via Unsafe.class.getDeclaredConstructor() (reflection)
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:16 — unsafe = unsafeConstructor.newInstance() — reflective instantiation; return type is Object at bytecode level, but cast to Unsafe
- programs/cats/Unsafe1/src/main/java/cats/unsafe1/unsafe/Demo.java:22 — unsafe.compareAndSwapObject(...) — virtual call on local whose type (sun.misc.Unsafe) only flows in at runtime via the reflective instantiation; SPARK never registers an allocation node for this local

## Group member

- edge: `cats.unsafe7.unsafe.Demo.main(java.lang.String[])` → `sun.misc.Unsafe.objectFieldOffset(java.lang.reflect.Field)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../soot/runs/Unsafe7/Soot/SPARK/b62_Demo.main__Unsafe.objectFieldOffset/unsoundness_report.json) · run dir: [b62_Demo.main__Unsafe.objectFieldOffset](../../soot/runs/Unsafe7/Soot/SPARK/b62_Demo.main__Unsafe.objectFieldOffset)

**toolLimitation.reason**

The receiver 'unsafe' at the call site is produced solely by Constructor.newInstance(). SPARK's default reflection model (DefaultReflectionModel.contructorNewInstance) only materializes constructor/<init> edges and allocation objects for classes registered in Scene.v().dynamicClasses(); sun.misc.Unsafe is not a declared dynamic class and safe-newinstance is off by default, so no AllocNode of type sun.misc.Unsafe is ever created. This root cause was confirmed by annotation and trace: the empty-dynamicClasses (no-match) branch of DefaultReflectionModel.contructorNewInstance in OnFlyCallGraphBuilder.java:1124 fires for this caller/site, proving that no NEWINSTANCE edge and no AllocNode are created for the reflectively-constructed receiver. Consequently the var node for 'unsafe' has an empty points-to set. SPARK resolves instance invokes on-the-fly by iterating (forall) over the receiver's points-to set in OnFlyCallGraph; with an empty p2set the loop body never runs, no receiver type is discovered, and no dispatch target for objectFieldOffset is added — so the caller->callee edge is omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1099",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:1124",
  "tools/soot/src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java:165"
 ],
 "codeSnippet": "public void contructorNewInstance(SootMethod source, Stmt s) { if (options.safe_newinstance()) { ... } else { for (SootClass cls : Scene.v().dynamicClasses()) { for (SootMethod m : cls.getMethods()) { if (\"<init>\".equals(m.getName())) addEdge(source, s, m, Kind.NEWINSTANCE); } } } } // sun.misc.Unsafe is not a dynamicClass -> no AllocNode -> empty p2set for the receiver, so OnFlyCallGraph's vn.getP2Set().forall(...) yields no receiver type and no dispatch to objectFieldOffset"
}
```

**evidence**

- programs/cats/Unsafe7/src/main/java/cats/unsafe7/unsafe/Demo.java:14 — Constructor<Unsafe> unsafeConstructor = Unsafe.class.getDeclaredConstructor(); the Unsafe instance is obtained reflectively, not via a 'new' allocation
- programs/cats/Unsafe7/src/main/java/cats/unsafe7/unsafe/Demo.java:16 — Unsafe unsafe = unsafeConstructor.newInstance(); the receiver object is created by Constructor.newInstance() (bytecode PC 20 invokevirtual Constructor.newInstance, PC 23 checkcast sun/misc/Unsafe)
- programs/cats/Unsafe7/src/main/java/cats/unsafe7/unsafe/Demo.java:20 — long objectOffset = unsafe.objectFieldOffset(objectField); virtual call on the reflectively-created receiver (bytecode PC 47 invokevirtual sun/misc/Unsafe.objectFieldOffset)
