# OPAL #27: `b444_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty`

- member program: `url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8` (njr, same program as representative)
- representative: `b56_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty` (group of 13, stratum `b56_HttpPostClient.sendPost__HttpURLConnection.setRequestPro`)
- draft verdict: strict **same**, realm **same**
- note: unmodeled URL.openConnection handler factory (non-constant Class.forName)

## Representative

- edge: `cn.jpush.api.HttpPostClient.sendPost(java.lang.String, boolean, byte[])` → `sun.net.www.protocol.http.HttpURLConnection.setRequestProperty(java.lang.String, java.lang.String)`
- pattern_class: `virtual_dispatch_unmodeled_jdk_factory`
- full report: [unsoundness_report.json](../../../../results_opal_njr/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/OPAL/0-CFA/b56_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty/unsoundness_report.json) · run dir: [b56_HttpPostClient.sendPost__HttpURLConnection.setRequestPro](../../../../results_opal_njr/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/OPAL/0-CFA/b56_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty)

**toolLimitation.reason**

Virtual call targets at the setRequestProperty call site are computed exclusively from the receiver's points-to set (actualTypes). Because OPAL does not model the JDK URL.openConnection()/URLStreamHandler factory chain — the URLStreamHandler is bound to java.net.URL via an unmodeled native/factory lookup, and the concrete sun.net.www.protocol.http.HttpURLConnection is allocated deep inside sun.net.www.protocol.http.Handler.openConnection which is never reached — the points-to set of 'conn' contains no concrete sun.* type. typeIterator.foreachType therefore iterates over an empty/abstract type set and emits no edge to the concrete sun.net.www.protocol.http.HttpURLConnection.setRequestProperty. The !isPrecise fallback only resolves/marks the declared abstract java.net.HttpURLConnection reference (or flags the site incomplete); it does not synthesize the JDK-internal override as a concrete edge. CONFIRMED: instrumentation of CallGraphAnalysis.scala fired the [UNSOUNDNESS] virtual_dispatch_unmodeled_jdk_factory marker at line 194 (inside the !isPrecise fallback block at line 178, guarded at lines 188-189 by call.name == 'setRequestProperty' && declType.fqn == 'java/net/HttpURLConnection'), proving execution reaches this fallback for the missed site with only the abstract declared type, while foreachType emitted no concrete edge.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:152",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:156",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:178",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:194",
  "tools/opal/OPAL/tac/src/main/scala/org/opalj/tac/cg/TypeBasedPointsToCallGraphKey.scala:45"
 ],
 "codeSnippet": "val actualTypes = typeIterator.typesProperty(call.receiver.asVar, state.callContext, callSite, state.tac.stmts)\ntypeIterator.foreachType(call.receiver.asVar, actualTypes, cbsTargets) { possibleTgtType =>\n  val tgtR = project.instanceCall(callerType, possibleTgtType, call.name, call.descriptor)\n  handleCall(..., possibleTgtType, pc, tgtR, calleesAndCallers)\n}\n// actualTypes lacks the concrete sun.net.www.protocol.http.HttpURLConnection type, so no edge to its setRequestProperty override is produced; the !isPrecise fallback only resolves the abstract declared type."
}
```

**evidence**

- programs/njr/.../src/cn/jpush/api/HttpPostClient.java:48 — URL url = new URL(BaseURL.getUrlForPath(path, enableSSL)); creates a java.net.URL whose URLStreamHandler is selected internally by the JDK.
- programs/njr/.../src/cn/jpush/api/HttpPostClient.java:49 — conn = (HttpURLConnection) url.openConnection(); the receiver 'conn' is typed at the declared (abstract) type java.net.HttpURLConnection, but its concrete runtime type is the JDK-internal sun.net.www.protocol.http.HttpURLConnection.
- programs/njr/.../src/cn/jpush/api/HttpPostClient.java:58 — conn.setRequestProperty("Content-Length", String.valueOf(data.length)); the missed virtual call site (PC 112) dispatched at runtime to sun.net.www.protocol.http.HttpURLConnection.setRequestProperty.
- JDK java.net.URL.openConnection() bytecode (rt.jar) — body is 'getfield handler; invokevirtual URLStreamHandler.openConnection(URL):URLConnection; areturn'. The return value comes from the abstract URLStreamHandler.openConnection; the concrete sun.net.www.protocol.http.HttpURLConnection object is allocated inside sun.net.www.protocol.http.Handler.openConnection, reached only after the native/factory URLStreamHandler lookup in URL.

## Group member

- edge: `cn.jpush.api.HttpPostClient.sendPost(java.lang.String, boolean, byte[])` → `sun.net.www.protocol.http.HttpURLConnection.setRequestProperty(java.lang.String, java.lang.String)`
- pattern_class: `reflection_indirect_instantiation`
- full report: [unsoundness_report.json](../../opal/runs/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/OPAL/0-CFA/b444_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty/unsoundness_report.json) · run dir: [b444_HttpPostClient.sendPost__HttpURLConnection.setRequestPr](../../opal/runs/url088e9d87be_jpush_jpush_java_library_tgz-pJ8-cn_jpush_example_JPushClientExampleJ8/OPAL/0-CFA/b444_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty)

**toolLimitation.reason**

OPAL under 0-CFA/TypeBasedPointsToCallGraphKey resolves the virtual call conn.setRequestProperty at HttpPostClient.sendPost pc 100 by iterating the points-to set of the receiver 'conn'. That set is empty because no concrete allocation ever flows into it: 'conn' is the return of java.net.URL.openConnection(), which is this.handler.openConnection(this) — a virtual dispatch on the abstract field type java.net.URLStreamHandler. The only concrete URLStreamHandler subtype (sun.net.www.protocol.http.Handler, which allocates the HttpURLConnection) is instantiated exclusively via Class.forName(packagePrefix+'.'+protocol+'.Handler').newInstance() inside the JDK, where the class name is a runtime-built StringBuilder result, not a StringConst. OPAL has no model for this JDK URL stream-handler factory chain and its reflection analysis (ReflectionRelatedCallsAnalysis + TypeBasedNewInstanceAnalysisScheduler) resolves Class.forName/newInstance only when StringUtil.getString reduces the name to a StringConst; for the non-constant name it returns None and the site is merely marked incomplete (default highSoundness="" loads no fallback type). Consequently sun.net.www.protocol.http.Handler is never added to the points-to set of the 'handler' field, URLStreamHandler.openConnection is never dispatched, sun.net.www.protocol.http.HttpURLConnection is never allocated, 'conn' keeps an empty points-to set, and handleCall in the points-to analysis produces no callee for setRequestProperty — recording only addIncompletePointsToInfo(pc). The edge to the concrete sun override is therefore missed. CONFIRMED by annotation and trace: the limitation manifests in CallGraphAnalysis.scala (handleVirtualCall), where typeIterator.foreachType over the receiver's points-to set iterates zero times (resolvedTypeCount == 0) so handleCall is never invoked and no callee edge to setRequestProperty is produced; the instrumentation at OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:186 fired for caller cn.jpush.api.HttpPostClient.sendPost at this exact site, verifying the empty-points-to-set path.

**toolLimitation.rootCause**

missing_model

**toolLimitation.toolCodeEvidence**

```
{
 "relevantFiles": [
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/CallGraphAnalysis.scala:157-174 (handleVirtualCall: typeIterator.foreachType over the receiver points-to set yields resolvedTypeCount == 0, so handleCall is never invoked and no callee edge is produced \u2014 CONFIRMED missed-edge site, instrumented at line 186)",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/AbstractPointsToAnalysis.scala:204-213",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/cg/reflection/StringUtil.scala:71-77",
  "OPAL/tac/src/main/scala/org/opalj/tac/fpcf/analyses/pointsto/NewInstanceAnalysis.scala:182-195"
 ],
 "codeSnippet": "private[reflection] def getString(stringDefSite: Int, stmts: Array[Stmt[V]]): Option[String] = {\n    val expr = stmts(stringDefSite).asAssignment.expr\n    expr match {\n        case StringConst(_, v) => Some(v)   // only constant class names resolve\n        case _                 => None       // runtime-built handler name -> None -> no type loaded\n    }\n}"
}
```

**evidence**

- programs/njr/.../src/cn/jpush/api/HttpPostClient.java:48 — URL url = new URL(BaseURL...); the URL object stores a protocol stream handler chosen at runtime from the protocol token.
- programs/njr/.../src/cn/jpush/api/HttpPostClient.java:49 — conn = (HttpURLConnection) url.openConnection(); the receiver 'conn' is the return value of java.net.URL.openConnection(), whose declared/static type is java.net.URLConnection (cast to java.net.HttpURLConnection).
- programs/njr/.../src/cn/jpush/api/HttpPostClient.java:57 — conn.setRequestProperty("Content-Type", ...); INVOKEVIRTUAL (pc 100) whose concrete runtime receiver type is sun.net.www.protocol.http.HttpURLConnection, which overrides setRequestProperty(String,String).
- JDK java.net.URL.openConnection() [javap]: 0: getfield handler:Ljava/net/URLStreamHandler; ... 5: invokevirtual java/net/URLStreamHandler.openConnection(URL):URLConnection; 8: areturn — the connection is produced by a VIRTUAL dispatch on the abstract field type java.net.URLStreamHandler.
- JDK sun.net.www.protocol.http.Handler.openConnection(URL,Proxy) [javap PC 0]: new sun/net/www/protocol/http/HttpURLConnection; invokespecial <init> — the ONLY allocation of the concrete receiver type lives inside the protocol Handler.
- JDK java.net.URL.getURLStreamHandler(String) [javap]: Class.forName(packagePrefix + '.' + protocol + '.Handler').newInstance() — the concrete Handler subtype (sun.net.www.protocol.http.Handler) is created reflectively from a runtime-assembled, non-constant class name, so the 'handler' field's static type stays the abstract java.net.URLStreamHandler.
