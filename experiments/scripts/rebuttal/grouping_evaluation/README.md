# Grouping evaluation (ICSE'27 rebuttal)

**Question.** Do boundaries grouped (oracle dedup) under a representative really
share the representative's root cause?

**Method.** Sampled grouped boundaries are re-run individually through the full
pipeline in `single` mode (no grouping), and the resulting root cause is judged
against the representative's report.

## Population

`population/groups.json` (built by `population/build_population.py`) lists every
grouped boundary of the paper's RQ1 table by representative, using the same
rules as `scripts/paper/RQ1_table.py`:

| Tool | Groups | Grouped edges |
|------|-------:|--------------:|
| WALA | 21 | 196 |
| OPAL | 33 | 463 |
| Soot | 55 | 568 (65 whose representative is outside the paper subsets) |
| **Total** | | **1227** (paper: 151 reasoned + 1227 grouped + 81 failed = 1459) |

## Sampling design

Stratified, n = 100, proportional allocation: tool → group. Groups with at least
N_tool/n_tool members (≈12) are their own stratum. Smaller groups are pooled into
one "small groups" stratum per tool, sampled at random over its edges.

| Tool | n | Allocation (group size → samples) | Pool |
|------|--:|---|---|
| WALA | 16 | 53→4, 26→2, 25→2, 24→2, 19→2, 14→1 | 15 groups / 35 edges → 3 |
| OPAL | 38 | 103→8, 97→8, 59→5, 45→4, 25→2, 16→1, 13→1, 13→1 | 25 groups / 92 edges → 8 |
| Soot | 46 | 193→16, 38→3, 25→2, 24→2, 18→2, 16→1, 15→1, 14→1, 13→1, 13→1 | 45 groups / 199 edges → 16 |

Precision, 95% CI (worst case p = 0.5, with finite-population correction):
±9.4 pp overall. Per tool: WALA ±11 (using all existing runs), OPAL ±15, Soot ±14.
Failed reruns are not judgeable. Each is replaced by a reserve edge from the
same stratum (≈10% extra per stratum).

## Status

| Tool | Done | Still to run |
|------|------|--------------|
| WALA | 50 size-proportional runs (earlier n=50 sample; covers every stratum, so use all of them with stratum weights). Verdicts in `wala/verdicts.csv`. | 0 |
| OPAL | 6 finished: 5 reused from the first (seeded) sample (4 in the 103-group, 1 failed; 1 in a 13-group) + 1 pool edge (nekohtml b358) that the new draw picked and that had already been run | 32 |
| Soot | none | 46 |

Samples for OPAL and Soot are drawn by `population/make_sample.py` (seed 2027, reproducible).
Drawn entries carry `"drawn": true`; reused ones don't. Reserves: OPAL 9, Soot 13, in
`<tool>/reserve.json` keyed by stratum and ordered. When a rerun fails, run the next reserve of its stratum.

Reserves were later extended to max(2, n_h) per stratum. The same shuffle continues, so the
original reserves are unchanged at the front. `driver.py` runs the whole thing unattended:
`setsid nohup /usr/bin/python driver.py opal soot >> driver.log 2>&1 &`. For each tool it
runs all cases, then appends the next reserve of the stratum for every failed case
(`"replaces": "<program>|<boundary_id>"`) and repeats until no failure is left unreplaced.
Failed runs stay in runs.json and the manifest. Report the failures for each stratum next to
the verdicts, because replacing them can bias a group towards looking consistent.

## Layout

```
run_rebuttal.py          runner (resumable): python run_rebuttal.py --tool <wala|opal|soot>
population/              sampling frame (groups.json, build_population.py) + sampler (make_sample.py)
<tool>/runs.json         sample for that tool (reserve.json = replacement edges)
<tool>/runs/<program>/<TOOL>/<algo>/<boundary>/   pipeline output
<tool>/logs/             one log per rerun
<tool>/manifest.csv      member run dir <-> representative dir (--manifest-only regenerates it)
<tool>/verdicts.csv      judged verdicts
unused/                  finished reruns from the first sample that the stratified design does not use
review/<tool>/           one page per judged edge: representative vs member report side by side
population/report.py     picks the 20 WALA edges (wala/sample20.csv), writes review/ and the Results section below
```

Note: absolute paths inside the run directories (pipeline_result.json, logs)
still point to the old `rebuttal/<tool>/...` location. The manifests are current.

<!-- results:start -->

## Results (100 judged edges: WALA 20, OPAL 36, Soot 44)

Draft verdicts (to be reviewed) are in `<tool>/verdicts.csv`. The 20 WALA edges used are listed in `wala/sample20.csv`.
A verdict of strict `same` means the member has the same specific tool mechanism as the representative, so fixing the representative's cause would fix the member. A verdict of realm `same` means the same broader family of limitation. The estimates weight each stratum by its share of grouped edges. The intervals are 95% and use the variance observed in each stratum. Failed reruns (including all 26 Apache POI `StandardRecord` edges in the two largest groups) are not judged, so the estimates assume failed edges behave like successful ones.

| Tool | Grouped edges | Judged | Strict same | Realm same | Est. strict | Est. realm |
|---|---|---|---|---|---|---|
| WALA | 196 | 20 | 14 | 15 | 73% ±13 | 78% ±8 |
| OPAL | 463 | 36 | 17 | 23 | 44% ±11 | 62% ±13 |
| SOOT | 568 | 44 | 20 | 32 | 46% ±10 | 73% ±11 |
| **All** | 1227 | 100 | 51 | 70 | **49% ±7** | **70% ±7** |

### Per group

**WALA**

| Stratum | Grouped edges | Judged | Strict same | Realm same |
|---|---|---|---|---|
| `b11_Excluder.excludeField__Field.getModifiers` | 53 | 5 | 4 | 5 |
| `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` | 26 | 3 | 0 | 0 |
| `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setParents` | 25 | 3 | 1 | 1 |
| `b25_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` | 24 | 2 | 2 | 2 |
| `b16_AbsScriptEngine.executeScript__$Proxy4.annotationType` | 19 | 2 | 2 | 2 |
| `b8_Conn.<init>__NestedDB.shared_cache` | 14 | 1 | 1 | 1 |
| `b62_ReflectiveTypeAdapterFactory$BoundField.<init>__$Proxy2.name` | 10 | 1 | 1 | 1 |
| `pool` | 25 | 3 | 3 | 3 |

**OPAL**

| Stratum | Grouped edges | Judged | Strict same | Realm same |
|---|---|---|---|---|
| `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFile.entries` | 103 | 6 | 0 | 2 |
| `b69_TestMain.main__PrintStream.println` | 97 | 8 | 7 | 7 |
| `b191_ogLog.error__PrintStream.println` | 59 | 5 | 2 | 2 |
| `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKey` | 45 | 4 | 1 | 1 |
| `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.get` | 25 | 2 | 0 | 0 |
| `b54_Demo.main__Unsafe.compareAndSwapObject` | 16 | 1 | 0 | 1 |
| `b56_HttpPostClient.sendPost__HttpURLConnection.setRequestProperty` | 13 | 1 | 1 | 1 |
| `b65_ConfigFile.write__AbstractMarshallerImpl.marshal` | 13 | 1 | 1 | 1 |
| `pool` | 92 | 8 | 5 | 8 |

**SOOT**

| Stratum | Grouped edges | Judged | Strict same | Realm same |
|---|---|---|---|---|
| `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine` | 193 | 14 | 3 | 9 |
| `b95_Striped64$1.run__Field.get` | 38 | 3 | 0 | 3 |
| `b60_ocalCache$Segment.getEntry__ocalCache$StrongEntry.getKey` | 25 | 2 | 2 | 2 |
| `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.iterator` | 24 | 2 | 0 | 0 |
| `b548_ogFactory.getCachedFactory__WeakHashtable.get` | 18 | 2 | 0 | 1 |
| `b22_oader.getResource__Class.getClassLoader` | 16 | 1 | 1 | 1 |
| `b252_ocalCache.<init>__CacheBuilder$2.get` | 15 | 1 | 0 | 0 |
| `b24_Demo.caller__Method.invoke` | 14 | 1 | 1 | 1 |
| `b3_Demo.main__Unsafe.compareAndSwapObject` | 13 | 1 | 1 | 1 |
| `b89_StringUtil.isEmpty__String.equals` | 13 | 1 | 0 | 0 |
| `pool` | 199 | 16 | 12 | 14 |

### To review: members NOT in the same realm as their representative

Each link opens a page with both reports side by side, plus links to the full JSON reports and run folders.

**WALA** (5 of 20)

- [`b104_StreamerClassInfo.suppressStreamerInfo__$Proxy1.suppressTStreamerInfo`](review/wala/06_b104_StreamerClassInfo.suppressStreamerInfo___Proxy1.suppressTStreamerInfo.md) vs rep `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`: annotation dynamic proxy
- [`b243_StreamerClassInfo.<init>__$Proxy1.checkSum`](review/wala/07_b243_StreamerClassInfo._init____Proxy1.checkSum.md) vs rep `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`: annotation dynamic proxy
- [`b90_XmlWriter.isEmpty__String.length`](review/wala/08_b90_XmlWriter.isEmpty__String.length.md) vs rep `b317_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`: annotation proxies / reflective field names
- [`b119_ConfigFile.write__JAXBContextImpl.createMarshaller`](review/wala/09_b119_ConfigFile.write__JAXBContextImpl.createMarshaller.md) vs rep `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setPar`: JAXB service-provider reflection
- [`b232_FrameworkTest.testTypeAdapter__Integer.toString`](review/wala/11_b232_FrameworkTest.testTypeAdapter__Integer.toString.md) vs rep `b0_AbstractLogger.<clinit>__MarkerManager$Log4jMarker.setPar`: reflective Field.set store not modeled

**OPAL** (13 of 36)

- [`b291_Conn.open__Class.newInstance`](review/opal/02_b291_Conn.open__Class.newInstance.md) vs rep `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`: Class.newInstance replaced by constructor edge; sink edge never emitted
- [`b31_Spawner.callInitMethods__Object.getClass`](review/opal/03_b31_Spawner.callInitMethods__Object.getClass.md) vs rep `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`: Class.newInstance on unresolvable plugin Class; empty receiver
- [`b31_UnixRuntime.sys_fcntl_lock__Platform$Jdk14FileLock.position`](review/opal/04_b31_UnixRuntime.sys_fcntl_lock__Platform_Jdk14FileLock.position.md) vs rep `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`: Class.forName with runtime-built string name
- [`b440_lecMSMomentum.getSTrade__Date.getTime`](review/opal/06_b440_lecMSMomentum.getSTrade__Date.getTime.md) vs rep `b25_JARClasspathLocation.listToplevelClassNamesForURI__JarFi`: caller unreachable via JUnit reflective Method.invoke
- [`b46_OrderbookImplTest.testNegMomentumStrategy__PrintStream.println`](review/opal/14_b46_OrderbookImplTest.testNegMomentumStrategy__PrintStream.println.md) vs rep `b69_TestMain.main__PrintStream.println`: TACAI dead-code elimination drops post-loop println site (unsure)
- [`b239_ResultPrinter.addFailure__PrintStream.println`](review/opal/15_b239_ResultPrinter.addFailure__PrintStream.println.md) vs rep `b191_ogLog.error__PrintStream.println`: caller unreachable: listener stored in JDK List, read via Iterator.next
- [`b327_TypeAdapter.adapterFor__Object.equals`](review/opal/17_b327_TypeAdapter.adapterFor__Object.equals.md) vs rep `b191_ogLog.error__PrintStream.println`: Field.getType/Method.getReturnType Class not modeled; empty receiver
- [`b37_TypeAdapter.adapterFor__Object.equals`](review/opal/19_b37_TypeAdapter.adapterFor__Object.equals.md) vs rep `b191_ogLog.error__PrintStream.println`: Field.getType/Method.getReturnType Class not modeled; empty receiver
- [`b485_Platform.getRoot__Platform$Jdk11._getRoot`](review/opal/21_b485_Platform.getRoot__Platform_Jdk11._getRoot.md) vs rep `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`: Class.forName with runtime-built string name
- [`b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore`](review/opal/22_b81_DynamicCaseProcessor.doProcess__ExhaustiveExploreStrategy.doExplore.md) vs rep `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`: Class.newInstance on Class from annotation-proxy attribute
- [`b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel`](review/opal/23_b9_PluginManagerImpl.addPluginsFrom__DiagnosisImpl.channel.md) vs rep `b10_ocalCache$Segment.copyEntry__ocalCache$StrongEntry.getKe`: Class.newInstance on Class passed as method parameter
- [`b401_AbsScriptEngine.executeScript__$Proxy5.value`](review/opal/24_b401_AbsScriptEngine.executeScript___Proxy5.value.md) vs rep `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.ge`: annotation dynamic proxy value(), not native AtomicReferenceArray.get
- [`b46_GlobalDimensionBasedDynamicCase.constraints__$Proxy2.constraints`](review/opal/25_b46_GlobalDimensionBasedDynamicCase.constraints___Proxy2.constraints.md) vs rep `b36_ocalCache$Segment.get__ocalCache$StrongValueReference.ge`: annotation dynamic proxy from Method.getAnnotation, not native AtomicReferenceArray.get

**SOOT** (12 of 44)

- [`b195_StreamerFieldInfo.<init>__$Proxy5.value`](review/soot/04_b195_StreamerFieldInfo._init____Proxy5.value.md) vs rep `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: annotation dynamic proxy from Field.getAnnotation
- [`b245_BlockJUnit4ClassRunner.getExpectedException__$Proxy6.expected`](review/soot/05_b245_BlockJUnit4ClassRunner.getExpectedException___Proxy6.expected.md) vs rep `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: annotation dynamic proxy $Proxy6 for Test.expected
- [`b304_Assert.isEquals__Date.equals`](review/soot/07_b304_Assert.isEquals__Date.equals.md) vs rep `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: JUnit @Test methods reached only via Method.invoke; default reflection no-op
- [`b44_KSyntax.InvokeParseFunc__Integer.intValue`](review/soot/10_b44_KSyntax.InvokeParseFunc__Integer.intValue.md) vs rep `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: Method.invoke return value not propagated to receiver
- [`b565_Assert.isEquals__Integer.equals`](review/soot/13_b565_Assert.isEquals__Integer.equals.md) vs rep `b50_ClassPathLocator.findInCurrentClassPath__ogger.fine`: JUnit tests reached only via Method.invoke; Integer never reaches isEquals
- [`b397_ClassPathManager.findSubclassesFor__ClassRealmAdapter.getClassLoader`](review/soot/20_b397_ClassPathManager.findSubclassesFor__ClassRealmAdapter.getClassLoader.md) vs rep `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`: doPrivileged callback side effects on enclosing field not propagated
- [`b63_StatusLogger.getStackTraceElement__StackTraceElement.getClassName`](review/soot/21_b63_StatusLogger.getStackTraceElement__StackTraceElement.getClassName.md) vs rep `b305_Spawner.processOtherPluginLoadedAnnotation__ArrayList.i`: StackTraceElement[] from unmodeled native Thread.dumpThreads
- [`b250_TypeAdapter.adapterFor__Object.equals`](review/soot/23_b250_TypeAdapter.adapterFor__Object.equals.md) vs rep `b548_ogFactory.getCachedFactory__WeakHashtable.get`: Class receiver from unmodeled Field.getType/Method.getReturnType
- [`b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess`](review/soot/25_b504_AbsScriptEngine.executeScript__ActionProcessor.doProcess.md) vs rep `b252_ocalCache.<init>__CacheBuilder$2.get`: Class.newInstance receiver empty, not bridge method narrowing
- [`b95_NamespaceBinder.endElement__XercesBridge.XMLDocumentHandler_endPrefixMapping`](review/soot/28_b95_NamespaceBinder.endElement__XercesBridge.XMLDocumentHandler_endPrefixMapping.md) vs rep `b89_StringUtil.isEmpty__String.equals`: XercesBridge via Class.forName(name).newInstance, not annotation proxy
- [`b604_ClassPathManager.findSubclassesFor__Class.isInterface`](review/soot/30_b604_ClassPathManager.findSubclassesFor__Class.isInterface.md) vs rep `b281_PluginManagerImpl.addPluginsFrom__DiagnosisChannelDummy`: forName0 Java 8 signature mismatch in native model, not newInstance
- [`b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent`](review/soot/40_b340_JPushClient.sendMessage__CustomMessageParams.getMsgContent.md) vs rep `b154_HttpPostClient.parse__CustomMessageParams.getMsgContent`: attributed to receiver points-to imprecision, not bridge narrowing (unsure)

### Also worth a look: realm `same` but marked unsure

- OPAL [`b146_CalendarParser.parse__SAXParserImpl.reset`](review/opal/01_b146_CalendarParser.parse__SAXParserImpl.reset.md): SAXParserFactory.newInstance JAXP service lookup unmodeled (unsure)
- OPAL [`b325_OCPLinkManager.<init>__Class.getSimpleName`](review/opal/05_b325_OCPLinkManager._init___Class.getSimpleName.md): Iterator.next over EnumSet; unmodeled JDK collection contents (unsure)
- OPAL [`b337_TypeAdapter$ArrayAdapter.init__Class.getComponentType`](review/opal/26_b337_TypeAdapter_ArrayAdapter.init__Class.getComponentType.md): Class from unmodeled Field.getType/Method.getReturnType, not reflective Unsafe instance (unsure)
- OPAL [`b123_oader.getResource__ClassLoader.getResource`](review/opal/31_b123_oader.getResource__ClassLoader.getResource.md): Method.invoke return unmodeled for ClassLoader receiver, not abstract-type filter (unsure)
- OPAL [`b719_oader.getResource__ClassLoader.getResource`](review/opal/32_b719_oader.getResource__ClassLoader.getResource.md): Method.invoke return of getContextClassLoader unmodeled, not abstract-type filter (unsure)
- OPAL [`b188_DynamicCaseProcessor.doProcess__Class.newInstance`](review/opal/35_b188_DynamicCaseProcessor.doProcess__Class.newInstance.md): Class.newInstance getPossibleClasses fails on annotation-proxy return (unsure)
- SOOT [`b260_Test$2.translateName__String.substring`](review/soot/06_b260_Test_2.translateName__String.substring.md): String from native Field.getName receiver empty points-to (unsure)
- SOOT [`b17_EPackageImpl.createResource__EcoreResourceFactoryImpl.createResource`](review/soot/22_b17_EPackageImpl.createResource__EcoreResourceFactoryImpl.createResource.md): Class.newInstance yields no alloc (dynamicClasses empty); rep non-constant forName (unsure)

<!-- results:end -->
