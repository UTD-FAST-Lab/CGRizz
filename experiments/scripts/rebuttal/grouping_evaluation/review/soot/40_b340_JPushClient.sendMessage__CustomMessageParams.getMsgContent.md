# SOOT #40: `b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent`

- member program: `url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8` (njr, same program as representative)
- representative: `b154_HttpPostClient.parse__CustomMessageParams.getMsgContent` (group of 4, stratum `pool`)
- draft verdict: strict **different**, realm **different**
- note: attributed to receiver points-to imprecision, not bridge narrowing (unsure)

## Representative

- edge: `cn.jpush.api.HttpPostClient.parse(cn.jpush.api.MessageParams)` → `cn.jpush.api.CustomMessageParams.getMsgContent()`
- pattern_class: `virtual_dispatch_covariant_return_bridge_method`
- full report: [unsoundness_report.json](../../../../results_soot_njr/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/Soot/SPARK/b154_HttpPostClient.parse__CustomMessageParams.getMsgContent/unsoundness_report.json) · run dir: [b154_HttpPostClient.parse__CustomMessageParams.getMsgContent](../../../../results_soot_njr/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/Soot/SPARK/b154_HttpPostClient.parse__CustomMessageParams.getMsgContent)

**toolLimitation.reason**

Soot's getSignaturePolymorphicMethod applies covariant return type narrowing when searching for dispatch targets: it iterates all methods with matching name and parameter count, and for each candidate that satisfies canStoreType(method.returnType, declaredReturnType), it narrows the required return type to the candidate's return type (line 985). This causes the algorithm to select the real non-bridge override (CustomMsgContent return) and skip the bridge method (MsgContent return). The JVM, however, performs exact-descriptor dispatch at the bytecode level: the call site with descriptor ()Lcn/jpush/api/MessageParams$MsgContent; resolves to the bridge method first at runtime. Soot collapses the bridge step and maps the call site directly to the real override, producing a different (though semantically sound for data flow) edge and missing the bridge method as a direct call target in the call graph. This was confirmed by annotation and trace: the missed bridge edge is emitted at the virtual-edge resolution loop in OnFlyCallGraphBuilder.addVirtualEdge handling (OnFlyCallGraphBuilder.java:637-668), where the resolved target is the non-bridge override whose return type differs from the call-site descriptor while the sibling ACC_BRIDGE method carrying the exact call-site return type is skipped (confirmed instrumentation site at OnFlyCallGraphBuilder.java:660).

**toolLimitation.rootCause**

precision_tradeoff

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/FastHierarchy.java:982-985",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:637-668"
 ],
 "codeSnippet": "for (SootMethod method : concreteType.getMethodsByNameAndParamCount(name, parameterTypes.size())) {\n    if (method.getParameterTypes().equals(parameterTypes) && canStoreType(method.getReturnType(), returnType)) {\n        candidate = method;\n        returnType = method.getReturnType(); // narrows required return type, skipping the bridge\n    }\n}"
}
```

**evidence**

- programs/njr/url088e9d87be.../src/cn/jpush/api/HttpPostClient.java:125 — invokevirtual message.getMsgContent() where message has declared type MessageParams; bytecode PC 185 dispatches with descriptor ()Lcn/jpush/api/MessageParams$MsgContent;
- programs/njr/url088e9d87be.../src/cn/jpush/api/CustomMessageParams.java:43 — CustomMessageParams overrides getMsgContent() with covariant return type CustomMsgContent, causing the Java compiler to emit a synthetic bridge method getMsgContent():MessageParams$MsgContent in the bytecode
- programs/njr/url088e9d87be.../cn/jpush/api/CustomMessageParams.class — bytecode contains two getMsgContent methods: the real override (descriptor ()Lcn/jpush/api/CustomMessageParams$CustomMsgContent;) and a synthetic ACC_BRIDGE method (descriptor ()Lcn/jpush/api/MessageParams$MsgContent;) that delegates to the real override
- programs/njr/url088e9d87be.../src/cn/jpush/api/MessageParams.java:108 — base class MessageParams.getMsgContent() returns MsgContent with descriptor ()Lcn/jpush/api/MessageParams$MsgContent;

## Group member

- edge: `cn.jpush.api.JPushClient.sendMessage(cn.jpush.api.MessageParams, int, java.lang.String, java.lang.String)` → `cn.jpush.api.CustomMessageParams.getMsgContent()`
- pattern_class: `virtual_dispatch_covariant_override_points_to_imprecision`
- full report: [unsoundness_report.json](../../soot/runs/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/Soot/SPARK/b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent/unsoundness_report.json) · run dir: [b340_JPushClient.sendMessage__CustomMessageParams.getMsgCont](../../soot/runs/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/Soot/SPARK/b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent)

**toolLimitation.reason**

SPARK resolves virtual calls on-the-fly from the receiver local's points-to set: for every allocation type 't' that propagates into the receiver, OnFlyCallGraphBuilder.addType invokes VirtualCalls.resolve(t, receiver.getType(), ...). Because SPARK (rta:false, vta:false, context-insensitive 0-CFA) does not distinguish calling contexts, the CustomMessageParams allocation created in sendCustomMessageWithAppKey and threaded through two parameter-passing hops did not land in the points-to set of the receiver local 'p' at JPushClient.sendMessage line 288. addType was therefore only ever called with the declared supertype MessageParams, so VirtualCalls.resolveNonSpecial dispatched solely against MessageParams and the CustomMessageParams.getMsgContent override (reached at runtime via its bridge) was never added as a target. Confirmed by annotation and trace at VirtualCalls.java:162 in VirtualCalls.resolve, where the concrete RefType branch (t instanceof RefType) resolves the receiver type to a single covariant method via resolveNonSpecial and bypasses the javac-emitted synthetic bridge getMsgContent():MsgContent that the bytecode call site actually invokes.

**toolLimitation.rootCause**

precision_tradeoff

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:617",
  "tools/soot/src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:162"
 ],
 "codeSnippet": "// OnFlyCallGraphBuilder.addType: targets are driven only by the points-to type 't' reaching the receiver\nvirtualCalls.resolve(type, receiver.getType(), ref, site.getContainer(), targetsQueue, appOnly);\n// VirtualCalls.resolve: a concrete RefType is dispatched via resolveNonSpecial;\n// if CustomMessageParams never enters the p2set, only MessageParams is resolved\n} else if (t instanceof RefType) { SootMethod target = resolveNonSpecial((RefType) t, callee, appOnly); ... }"
}
```

**evidence**

- programs/njr/.../src/cn/jpush/api/JPushClient.java:278 - sendMessage declares the receiver parameter with static supertype MessageParams p
- programs/njr/.../src/cn/jpush/api/JPushClient.java:288 - call site 'p.getMsgContent().setTitle(msgTitle)'; bytecode PC 85 is invokevirtual MessageParams.getMsgContent():MessageParams$MsgContent, resolved against the declared type MessageParams
- programs/njr/.../src/cn/jpush/api/JPushClient.java:253 - the concrete receiver object is allocated here ('new CustomMessageParams()') inside sendCustomMessageWithAppKey, two frames above the call site
- programs/njr/.../src/cn/jpush/api/JPushClient.java:257,267 - the CustomMessageParams instance flows via parameter passing sendCustomMessageWithAppKey -> sendCustomMessage(p,...) -> sendMessage(p,...), so it only reaches the call site's receiver through inter-procedural object flow
- programs/njr/.../src/cn/jpush/api/CustomMessageParams.java:43 - CustomMessageParams overrides getMsgContent() covariantly (returns CustomMsgContent); javac emits a synthetic bridge getMsgContent():MsgContent (confirmed via javap) so the real override is reachable at runtime only when the concrete type CustomMessageParams is dispatched
- programs/njr/.../src/cn/jpush/api/MessageParams.java:108 - base MessageParams.getMsgContent():MsgContent, the method the tool resolves against the declared receiver type
