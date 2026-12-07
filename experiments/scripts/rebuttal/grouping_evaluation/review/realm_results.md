# Grouping evaluation: realm-level results (after manual review)

A grouped edge is counted as correct (realm `same`) when its root cause, found by an independent `single`-mode rerun, belongs to the same tool-limitation family as its representative's. Sample: 100 edges (WALA 20, OPAL 36, Soot 44), stratified by tool and group. Failed reruns are not judged; that includes 26 Apache POI `StandardRecord` edges in the two largest groups.

## Overall

| Tool | Grouped edges | Judged | Same realm | Different | Stratified estimate | Conservative (SRS) |
|---|---|---|---|---|---|---|
| WALA | 196 | 20 | 17 (85%) | 3 | 86.7% (±0†) | 85% ±14.9 |
| OPAL | 463 | 36 | 31 (86%) | 5 | 87.6% ±7.4 | 86% ±10.9 |
| Soot | 568 | 44 | 38 (86%) | 6 | 85.5% ±9.0 | 86% ±9.7 |
| **All** | **1227** | **100** | **86 (86%)** | **14** | **86.5% ±5.0** (≈1061 of 1227) | **86% ±6.5** |

The stratified estimate weights each group's share of `same` edges by its number of grouped edges. The intervals are 95%. The conservative column treats the sample as a simple random sample (with the finite-population correction). † Every sampled WALA group came out all `same` or all `different`, so the within-group variance is 0 and the stratified interval understates the uncertainty; use the conservative interval for WALA.

## Per group

### WALA

| Group (representative) | Grouped edges | Sampled | Same realm | Different |
|---|---|---|---|---|
| `b11_Excluder.excludeField__Field.getModifiers` | 53 | 5 | 5 | 0 |
| `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` | 26 | 3 | 0 | 3 |
| `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setParents` | 25 | 3 | 3 | 0 |
| `b25_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` | 24 | 2 | 2 | 0 |
| `b16_AbsScriptEngine.executeScript__$Proxy4.annotationType` | 19 | 2 | 2 | 0 |
| `b8_Conn.<init>__NestedDB.shared_cache` | 14 | 1 | 1 | 0 |
| `b62_ReflectiveTypeAdapterFactory$BoundField.<init>__$Proxy2.name` | 10 | 1 | 1 | 0 |
| pool of small groups | 25 | 3 | 3 | 0 |
| **Total** | **196** | **20** | **17** | **3** |

### OPAL

| Group (representative) | Grouped edges | Sampled | Same realm | Different |
|---|---|---|---|---|
| `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` | 103 | 6 | 6 | 0 |
| `b69_TestMain.main__PrintStream.println` | 97 | 8 | 8 | 0 |
| `b191_ogLog.error__PrintStream.println` | 59 | 5 | 3 | 2 |
| `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` | 45 | 4 | 1 | 3 |
| `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.get` | 25 | 2 | 2 | 0 |
| `b54_Demo.main__Unsafe.compareAndSwapObject` | 16 | 1 | 1 | 0 |
| `b56_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty` | 13 | 1 | 1 | 0 |
| `b65_ConfigFile.write__AbstractMarshallerImpl.marshal` | 13 | 1 | 1 | 0 |
| pool of small groups | 92 | 8 | 8 | 0 |
| **Total** | **463** | **36** | **31** | **5** |

### Soot

| Group (representative) | Grouped edges | Sampled | Same realm | Different |
|---|---|---|---|---|
| `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` | 193 | 14 | 10 | 4 |
| `b95_Striped64$1.run__Field.get` | 38 | 3 | 3 | 0 |
| `b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey` | 25 | 2 | 2 | 0 |
| `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` | 24 | 2 | 2 | 0 |
| `b548_ogFactory.getCachedFactory__WeakHashtable.get` | 18 | 2 | 2 | 0 |
| `b22_oader.getResource__Class.getClassLoader` | 16 | 1 | 1 | 0 |
| `b252_ocalCache.<init>__CacheBuilder$2.get` | 15 | 1 | 0 | 1 |
| `b24_Demo.caller__Method.invoke` | 14 | 1 | 1 | 0 |
| `b3_Demo.main__Unsafe.compareAndSwapObject` | 13 | 1 | 1 | 0 |
| `b89_StringUtil.isEmpty__String.equals` | 13 | 1 | 1 | 0 |
| pool of small groups | 199 | 16 | 15 | 1 |
| **Total** | **568** | **44** | **38** | **6** |

## Members in a different realm from their representative

- WALA: [`b104_StreamerClassInfo.suppressStreamerInfo__$Proxy1.suppressTStreamerInfo`](wala/06_b104_StreamerClassInfo.suppressStreamerInfo___Proxy1.suppressTStreamerInfo.md) vs `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator`: annotation dynamic proxy
- WALA: [`b243_StreamerClassInfo.<init>__$Proxy1.checkSum`](wala/07_b243_StreamerClassInfo._init____Proxy1.checkSum.md) vs `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator`: annotation dynamic proxy
- WALA: [`b90_XmlWriter.isEmpty__String.length`](wala/08_b90_XmlWriter.isEmpty__String.length.md) vs `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator`: annotation proxies / reflective field names
- OPAL: [`b327_TypeAdapter.adapterFor__Object.equals`](opal/17_b327_TypeAdapter.adapterFor__Object.equals.md) vs `b191_ogLog.error__PrintStream.println`: Field.getType/Method.getReturnType Class not modeled; empty receiver
- OPAL: [`b37_TypeAdapter.adapterFor__Object.equals`](opal/19_b37_TypeAdapter.adapterFor__Object.equals.md) vs `b191_ogLog.error__PrintStream.println`: Field.getType/Method.getReturnType Class not modeled; empty receiver
- OPAL: [`b485_Platform.getRoot__Platform$Jdk11._getRoot`](opal/21_b485_Platform.getRoot__Platform_Jdk11._getRoot.md) vs `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey`: Class.forName with runtime-built string name
- OPAL: [`b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore`](opal/22_b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore.md) vs `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey`: Class.newInstance on Class from annotation-proxy attribute
- OPAL: [`b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel`](opal/23_b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel.md) vs `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey`: Class.newInstance on Class passed as method parameter
- Soot: [`b195_StreamerFieldInfo.<init>__$Proxy5.value`](soot/04_b195_StreamerFieldInfo._init____Proxy5.value.md) vs `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: annotation dynamic proxy from Field.getAnnotation
- Soot: [`b245_BlockJUnit4ClassRunner.getExpectedException__$Proxy6.expected`](soot/05_b245_BlockJUnit4ClassRunner.getExpectedException___Proxy6.expected.md) vs `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: annotation dynamic proxy $Proxy6 for Test.expected
- Soot: [`b44_KSyntax.InvokeParseFunc__Integer.intValue`](soot/10_b44_KSyntax.InvokeParseFunc__Integer.intValue.md) vs `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: Method.invoke return value not propagated to receiver
- Soot: [`b565_Assert.isEquals__Integer.equals`](soot/13_b565_Assert.isEquals__Integer.equals.md) vs `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: JUnit tests reached only via Method.invoke; Integer never reaches isEquals
- Soot: [`b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess`](soot/25_b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess.md) vs `b252_ocalCache.<init>__CacheBuilder$2.get`: Class.newInstance receiver empty, not bridge method narrowing
- Soot: [`b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent`](soot/40_b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent.md) vs `b154_HttpPostClient.parse__CustomMessageParams.getMsgContent`: attributed to receiver points-to imprecision, not bridge narrowing (unsure)
