# SOOT #41: `b150_oaderUtil.getThreadContextClassLoader__oaderUtil$ThreadContextClassLoaderGetter.run`

- member program: `url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8` (njr, cross-program)
- representative: `b512_ocalCache$Segment.expireEntries__ocalCache$AccessQueue.peek` (group of 4, stratum `pool`)
- draft verdict: strict **same**, realm **same**
- note: bridge method dropped by covariant narrowing in getSignaturePolymorphicMethod

## Representative

- edge: `com.google.common.cache.LocalCache$Segment.expireEntries(J)` → `com.google.common.cache.LocalCache$AccessQueue.peek()`
- pattern_class: `virtual_dispatch_bridge_method`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b512_ocalCache%24Segment.expireEntries__ocalCache%24AccessQueue.peek/unsoundness_report.json) · run dir: [b512_ocalCache$Segment.expireEntries__ocalCache$AccessQueue.](../../../../results_soot_njr/url36deadcd05_SCass1986_spawncamping_cyril_tgz-pJ8-org_stephen_hashmap_MainJ8/Soot/SPARK/b512_ocalCache%24Segment.expireEntries__ocalCache%24AccessQueue.peek)

**toolLimitation.reason**

Soot SPARK's FastHierarchy.getSignaturePolymorphicMethod resolves the concrete target for invokeinterface Queue.peek:()Ljava/lang/Object; against LocalCache$AccessQueue using covariant-return narrowing. It iterates methods named 'peek' with 0 parameters. It first encounters the non-bridge 'ReferenceEntry peek()' (canStoreType(ReferenceEntry, Object) = true), sets candidate to that method and narrows the expected returnType to ReferenceEntry. It then encounters the bridge 'Object peek()' and the check canStoreType(Object, ReferenceEntry) returns false, so the bridge is rejected. The narrowed single target is then returned through VirtualCalls.resolve, which adds only that non-bridge target to the call graph (confirmed at soot/jimple/toolkits/callgraph/VirtualCalls.java:158, where the instrumentation flagged the missed bridge sibling). SPARK therefore records an edge to the non-bridge 'ReferenceEntry peek()' and never records the bridge 'Object peek()', which is the method the JVM actually dispatches to at runtime via the invokeinterface instruction.

**toolLimitation.rootCause**

unsound_approximation

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/FastHierarchy.java:982-985",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:158"
 ],
 "codeSnippet": "for (SootMethod method : concreteType.getMethodsByNameAndParamCount(name, parameterTypes.size())) {\n  if (method.getParameterTypes().equals(parameterTypes) && canStoreType(method.getReturnType(), returnType)) {\n    candidate = method;\n    returnType = method.getReturnType(); // narrows to ReferenceEntry, causing bridge Object peek() to fail canStoreType(Object, ReferenceEntry)\n  }"
}
```

**evidence**

- jar:com/google/common/cache/LocalCache$Segment.class:PC62 — invokeinterface java/util/Queue.peek:()Ljava/lang/Object; on field accessQueue (declared type java.util.Queue); the accessQueue field holds a LocalCache$AccessQueue instance at runtime
- jar:com/google/common/cache/LocalCache$AccessQueue.class — declares TWO methods named 'peek' with 0 parameters: (1) 'LocalCache$ReferenceEntry peek()' (flags: ACC_PUBLIC) — the concrete covariant override, and (2) 'Object peek()' (flags: ACC_PUBLIC, ACC_BRIDGE, ACC_SYNTHETIC) — the compiler-generated bridge that the JVM dispatches invokeinterface Queue.peek:()Object to
- boundaries.json:b512 — missedCallee.returnType is 'Ljava/lang/Object;' (the bridge method), while staticCalleesAtSite lists LocalCache$AccessQueue.peek with returnType 'Lcom/google/common/cache/LocalCache$ReferenceEntry;' (the non-bridge), proving SPARK resolved the non-bridge and missed the bridge
- jar:com/google/common/cache/LocalCache$Segment.class constructor:PC138-159 — conditionally allocates 'new LocalCache$AccessQueue()' or calls 'discardingQueue()' (returns LocalCache$2) and stores result into accessQueue field; SPARK points-to analysis correctly propagates both types to accessQueue, as confirmed by staticCalleesAtSite including both LocalCache$AccessQueue.peek and LocalCache$2.peek

## Group member

- edge: `org.apache.logging.log4j.util.LoaderUtil.getThreadContextClassLoader()` → `org.apache.logging.log4j.util.LoaderUtil$ThreadContextClassLoaderGetter.run()Ljava/lang/Object;`
- pattern_class: `virtual_dispatch_bridge_method_elision`
- full report: [unsoundness_report.json](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b150_oaderUtil.getThreadContextClassLoader__oaderUtil%24ThreadContextClassLoaderGetter.run/unsoundness_report.json) · run dir: [b150_oaderUtil.getThreadContextClassLoader__oaderUtil$Thread](../../soot/runs/url9e7e48285f_nalbachk_MidiToPhaseShift_tgz-pJ8-com_my_main_MainJ8/Soot/SPARK/b150_oaderUtil.getThreadContextClassLoader__oaderUtil%24ThreadContextClassLoaderGetter.run)

**toolLimitation.reason**

When SPARK resolves the invokeinterface PrivilegedAction.run()Ljava/lang/Object; at PC 22 against the concrete receiver type ThreadContextClassLoaderGetter, FastHierarchy.getSignaturePolymorphicMethod selects a SINGLE most-specific target: it iterates the run() methods and keeps the one whose return type is storable into the requested return type, narrowing 'returnType' each time it finds a match. Both the bridge (Object run()) and the covariant method (ClassLoader run()) match 'java.lang.Object run()' via canStoreType, but the loop converges on the most-specific covariant method ClassLoader run() and discards the synthetic bridge Object run(). Concrete virtual dispatch returns exactly one method per receiver type, so the bridge method that is actually invoked by the interface call at runtime is never added as a call-graph edge. CONFIRMED by annotation and trace: the single resolved target reaches the edge-adding loop in OnFlyCallGraphBuilder.addType, where the instrumentation at soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:659 fired exactly once — detecting that the invoke's subsignature return type ('Object run()') differs from the resolved target's covariant return type ('ClassLoader run()') while the receiver type declares more than one same-name/param-count run() method, so cm.addVirtualEdge adds only the covariant method and the synthetic bridge Object run() edge is silently dropped.

**toolLimitation.rootCause**

unsound_approximation

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/FastHierarchy.java:982-986 (getSignaturePolymorphicMethod \u2014 most-specific-return-type selection used during resolveConcreteDispatch of the caller's invokeinterface)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:142-146 (resolveNonSpecial returns a single target per concrete type)",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:659 (CONFIRMED site in addType's edge-adding loop \u2014 annotation fired here exactly once; cm.addVirtualEdge adds only the single resolved covariant run() target and drops the synthetic bridge Object run() edge)"
 ],
 "codeSnippet": "for (SootMethod method : concreteType.getMethodsByNameAndParamCount(name, parameterTypes.size())) {\n  if (method.getParameterTypes().equals(parameterTypes) && canStoreType(method.getReturnType(), returnType)) {\n    candidate = method; returnType = method.getReturnType(); // keeps most-specific covariant run(), drops the Object run() bridge\n  }\n}"
}
```

**evidence**

- programs/njr/.../url9e7e48285f_...jar!org/apache/logging/log4j/util/LoaderUtil.class getThreadContextClassLoader PC 22 — 'invokeinterface java.security.PrivilegedAction.run()Ljava/lang/Object;' on the static field TCCL_GETTER; subsignature at the call site is 'java.lang.Object run()'.
- LoaderUtil.<clinit> PC 6-14 — 'new LoaderUtil$ThreadContextClassLoaderGetter' is stored into static field TCCL_GETTER (declared type java.security.PrivilegedAction), so the concrete receiver type at PC 22 is LoaderUtil$ThreadContextClassLoaderGetter.
- LoaderUtil$ThreadContextClassLoaderGetter declares TWO run() methods: the synthetic bridge 'public java.lang.Object run()' (which calls 'invokevirtual run()Ljava/lang/ClassLoader;') and the real covariant 'public java.lang.ClassLoader run()'. The interface call binds to the erased 'Object run()' bridge at runtime; this bridge is the missed callee.
- staticCalleesAtSite shows Soot DID resolve 'LoaderUtil$ThreadContextClassLoaderGetter.run()Ljava/lang/ClassLoader;' (the covariant method) at the same site, confirming only one of the two run() methods was reached — the bridge 'run()Ljava/lang/Object;' was elided (1 of 2 reachable methods).
