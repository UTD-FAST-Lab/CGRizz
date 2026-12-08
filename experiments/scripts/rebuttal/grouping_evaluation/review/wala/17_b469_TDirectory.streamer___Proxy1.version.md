# WALA #17: `b469_TDirectory.streamer__$Proxy1.version`

- member program: `urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8` (njr, cross-program)
- representative: `b62_ReflectiveTypeAdapterFactory$BoundField.<init>__$Proxy2.name` (group of 10, stratum `b62_ReflectiveTypeAdapterFactory$BoundField.<init>__$Proxy2.`)
- draft verdict: strict **same**, realm **same**
- note: 

## Representative

- edge: `org.jczh.appliedxml.ReflectiveTypeAdapterFactory$BoundField.<init>(Lorg/jczh/appliedxml/Serializer;Ljava/lang/reflect/Field;Lcom/google/gsoncode/internal/TypeToken;ZZ)V` → `com.sun.proxy.$Proxy2.name()Ljava/lang/String;`
- pattern_class: `dynamic_proxy`
- full report: [unsoundness_report.json](../../../../results_wala_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b62_ReflectiveTypeAdapterFactory%24BoundField.%3Cinit%3E__%24Proxy2.name/unsoundness_report.json) · run dir: [b62_ReflectiveTypeAdapterFactory$BoundField.<init>__$Proxy2.](../../../../results_wala_njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/WALA/0-CFA/b62_ReflectiveTypeAdapterFactory%24BoundField.%3Cinit%3E__%24Proxy2.name)

**toolLimitation.reason**

WALA's 0-CFA has no model for java.lang.reflect.Proxy.newProxyInstance() and no model for java.lang.reflect.Field.getAnnotation() in natives.xml. Annotation objects returned by Field.getAnnotation() are actually JDK dynamic proxies (com.sun.proxy.$ProxyN) generated at runtime by bytecode generation inside Proxy.newProxyInstance(). These proxy classes do not exist in any .class file on disk and are therefore absent from WALA's class hierarchy. Because the points-to set of the variable holding the annotation result is empty or typed only as the abstract Annotation interface with no concrete implementing class known to WALA, the DispatchOperator finds no concrete receiver type when processing the invokeinterface at PC 61, and emits no call edge to $Proxy2.name(). Annotation+trace instrumentation confirmed this: the interface-dispatch invoke is deferred to a DispatchOperator side effect at SSAPropagationCallGraphBuilder.java:1249 (visitInvokeInternal), where the receiver param 0 must be resolved by points-to but its set stays empty, so no edge to $Proxy2.name() is ever emitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/wala/com.ibm.wala.core/src/main/resources/natives.xml:591-652",
  "tools/wala/com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1249"
 ],
 "codeSnippet": "// natives.xml: java/lang/reflect/Field has a model for get() but no model for getAnnotation();\n// no entry for java/lang/reflect/Proxy.newProxyInstance() exists anywhere in natives.xml.\n// SSAPropagationCallGraphBuilder.java DispatchOperator.cpa():\nif (call.getCallSite().isDispatch()) {\n    recv = v[0].getConcreteType();  // returns null when points-to set is empty; no edge added\n}"
}
```

**evidence**

- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:77 — Field.getAnnotation(Attribute.class) is called; at runtime the JDK returns a com.sun.proxy.$Proxy2 instance implementing org.jczh.appliedxml.annotation.Attribute
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/ReflectiveTypeAdapterFactory.java:78 — invokeinterface Attribute.name() is called on the proxy object (bytecode PC 61)
- programs/njr/url400631cdd0_ludaiqian_appliedxml_tgz-pJ8-test_simples_TestJ8/src/org/jczh/appliedxml/annotation/Attribute.java:10-15 — Attribute is a @Retention(RUNTIME) annotation interface declaring name(), prefix(), required()
- JDK sun/reflect/annotation/AnnotationParser.java:305 — annotationForMap() calls Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[] { type }, new AnnotationInvocationHandler(type, memberValues)) to construct annotation instances as JDK dynamic proxies; the generated class name is com.sun.proxy.$Proxy<N>

## Group member

- edge: `hep.io.root.output.TDirectory.streamer(hep.io.root.output.RootOutput)` → `com.sun.proxy.$Proxy1.version()`
- pattern_class: `dynamic_proxy_annotation_reflection`
- full report: [unsoundness_report.json](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b469_TDirectory.streamer__%24Proxy1.version/unsoundness_report.json) · run dir: [b469_TDirectory.streamer__$Proxy1.version](../../wala/runs/urldf54784279_tonyj321_Root_Play_tgz-pJ8-hep_io_root_output_demo_HistogramDemoJ8/WALA/0-CFA/b469_TDirectory.streamer__%24Proxy1.version)

**toolLimitation.reason**

While analyzing the caller TDirectory.streamer, WALA processes the receiver of the invokeinterface ClassDef.version() at pc=36. That receiver is the return value of java.lang.Class.getAnnotation(Class), a JDK method WALA does not model: it has no bytecode summary and no reflection interpreter for it. WALA models neither Class.getAnnotation() nor java.lang.reflect.Proxy.newProxyInstance()/dynamic-proxy generation, so no synthetic com.sun.proxy.$Proxy1 class or InstanceKey is ever allocated to represent the returned annotation object. Consequently the receiver's points-to set for the invokeinterface is empty. Annotation and trace-check confirmed this at the 0-CFA dispatch operator (DispatchOperator.cpa) in SSAPropagationCallGraphBuilder.java line 1839: when rhsIndex==0, the call site isDispatch(), and the receiver's currentObjs set is empty, the instrumentation fires the [UNSOUNDNESS] marker for caller TDirectory.streamer at this exact site, showing that the receiver points-to set is empty. In cpa(), targets are computed by iterating the cross-product over the receiver points-to set (currentObjs.foreachExcluding) and calling getTargetForCall with recv = v[0].getConcreteType(); with an empty points-to set the foreach body never fires and no target (neither $Proxy1.version nor any ClassDef implementor) is added. The edge is thus omitted.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "com.ibm.wala.core/src/main/java/com/ibm/wala/analysis/reflection/JavaLangClassContextInterpreter.java:258",
  "com.ibm.wala.core/src/main/java/com/ibm/wala/ipa/callgraph/propagation/SSAPropagationCallGraphBuilder.java:1839"
 ],
 "codeSnippet": "return mRef.equals(GET_CONSTRUCTOR) || mRef.equals(GET_METHOD) || ... || mRef.equals(GET_DECLARED_METHODS); // no getAnnotation / no Proxy model, so getAnnotation() returns an unmodeled value with empty points-to set; then in cpa(): currentObjs.foreachExcluding(...) never fires for an empty receiver set, so getTargetForCall is never called for ClassDef.version()"
}
```

**evidence**

- programs/njr/.../src/hep/io/root/output/TDirectory.java:190 — out.writeShort(TDirectory.class.getAnnotation(ClassDef.class).version()); the .version() call is dispatched on the interface type ClassDef, whose runtime object is a JDK-generated dynamic proxy (com.sun.proxy.$Proxy1)
- programs/njr/.../src/hep/io/root/output/annotations/ClassDef.java:15 — @interface ClassDef with @Retention(RUNTIME); at runtime Class.getAnnotation returns a Proxy.newProxyInstance object backed by sun.reflect.annotation.AnnotationInvocationHandler
- bytecode TDirectory.streamer pc=30 invokevirtual java/lang/Class.getAnnotation(Ljava/lang/Class;)Ljava/lang/annotation/Annotation;
- bytecode TDirectory.streamer pc=33 checkcast hep/io/root/output/annotations/ClassDef
- bytecode TDirectory.streamer pc=36 invokeinterface hep/io/root/output/annotations/ClassDef.version()I — the missed call site; runtime receiver is $Proxy1
