# Extract each successful paper-subset OPAL representative's source changes (annotated_sa_tool vs
# pristine tools/opal) as line hunks -> hunks.json, rep_diffs.json.
import sys, json, difflib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from paths import PAPER_SCRIPTS, TOOLS  # noqa: E402
sys.path.insert(0, str(PAPER_SCRIPTS))
import RQ1_table as T  # noqa: E402  (reads $CGRIZZ_RESULTS)
ORIG = TOOLS / "opal"
cats = T.discover_cats_programs()
rel = {"cats": lambda p: p in cats, "njr": lambda p: p in T.NJR_25, "xcorpus": lambda p: p in T.XCORPUS_SUBSET}
hunks, reps, counts = [], {}, {}
for bench in T.BENCHS:
    d = T.results_dir("opal", bench)
    for prog in sorted(p for p in d.iterdir() if p.is_dir() and rel[bench](p.name)):
        for e in sorted(T.edge_dirs(prog)):
            r = T.read_json(e / "pipeline_result.json")
            if not r or not r.get("success"): continue
            at = e / "annotated_sa_tool"
            if not at.is_dir(): print("no annotated tool", e); continue
            counts[bench] = counts.get(bench, 0) + 1
            tag = prog.name[:14] + "/" + e.name.split("_")[0]
            files = []
            for f in at.rglob("*.scala"):
                rp = f.relative_to(at); o = ORIG / rp
                if "target" in rp.parts or not o.exists(): 
                    if not o.exists() and "target" not in rp.parts: print("NEW FILE", tag, rp)
                    continue
                a = o.read_text().splitlines(keepends=True); b = f.read_text().splitlines(keepends=True)
                if a == b: continue
                files.append(str(rp))
                sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
                for op, i1, i2, j1, j2 in sm.get_opcodes():
                    if op == "equal": continue
                    hunks.append({"rep": str(e), "tag": tag, "file": str(rp), "op": op, "i1": i1, "i2": i2,
                                  "old": "".join(a[i1:i2]), "new": "".join(b[j1:j2])})
            reps[str(e)] = files
print(counts, "reps", len(reps), "hunks", len(hunks))
json.dump(hunks, open("hunks.json", "w"), indent=1); json.dump(reps, open("rep_diffs.json", "w"), indent=1)
from collections import Counter
print(Counter(h["file"].split("/")[-1] for h in hunks)); print(Counter(h["op"] for h in hunks))
print("reps with no changes:", [k for k, v in reps.items() if not v])
