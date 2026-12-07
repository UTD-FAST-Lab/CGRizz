# Full-warning OPAL (rebuilt 2026-10-28)

Base: `AgenticCGEval/tools/opal` (pristine OPAL @fa37a36181, the copy the pipeline annotates).
On top of it, the root-cause annotations of all 44 successful OPAL representatives
(`results_opal_{cats,njr,xcorpus}`, paper subsets: cats 12, njr 29, xcorpus 3) were applied as
hunks against the base, in original line order (inserts at the same anchor stacked in
representative order; identical text at the same anchor -- shared counter/flag declarations --
applied once). Only 8 files under `OPAL/tac/src/main/scala` differ from the base.

Not applied (3 hunks): nekohtml b340 (its counter declaration, increment and check in
CallGraphAnalysis.handleVirtualCall @155/156/171) -- subsumed by Unsafe4 b84, which emits the same
label `reflection_indirect_instantiation` at the same dispatch point under a weaker condition
(any empty-receiver call vs. b340's empty-receiver interface call).

Behaviour-neutral non-probe edits kept as the representatives wrote them:
- CallGraphSerializer (elevator b125): `targets.partition` -> `targets.toSeq.partition`
  (same edges written; Iterator.partition buffers the same elements).
- AbstractPointsToAnalysis (MidiToPhaseShift b81): the return points-to `collect` is hoisted into
  a val and reused (same values).

`FULL_WARNING_MANIFEST.json` lists every hunk: representative, file, base line, warning labels,
kept / dropped_reason. Compile-checked in `jcg_image_annotation`
(`sbt "project ThreeAddressCode" compile`, success); all 41 warning labels present in the
bytecode; probe state is local counters/flags only (no writes to analysis state, no
return/throw). 43/44 representatives keep a labelled probe (b340 is covered by b84).

Replaces the broken merge in `paper_results/tools/opal` (does not compile: in
CallGraphAnalysis.handleVirtualCall the `typeIterator.foreachType(...) {` header is repeated once
per representative, leaving unclosed braces), which was left untouched; a copy of it is in
`../paper_merge_broken_copy`. Merge inputs/script: `../build_check/` (extract.py, merge.py,
hunks.json, extra_drops.json, compile.log, paper_compile.log).
