import json, re, shutil, sys
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from paths import TOOLS  # noqa: E402
ORIG = TOOLS / "soot"
OUT = Path(sys.argv[1])
H = json.load(open("hunks.json"))
# (tag, file-basename, i1) -> reason it is not applied
DROP = {
  ("url088e9d87be_/b71",  "MethodPAG.java", 223): "duplicate of jpush b115 (same trigger: Class.getDeclaredFields() call while building the caller's PAG)",
  ("url088e9d87be_/b138", "MethodPAG.java", 223): "duplicate of jpush b115 (same trigger: Class.getDeclaredFields() call while building the caller's PAG)",
  ("url088e9d87be_/b71",  "MethodPAG.java", 28):  "import only needed by the dropped b71 hunk",
  ("url3426a97ee4_/b498", "MethodPAG.java", 223): "no probe (renames the loop variable only)",
}
DROP.update(json.load(open("extra_drops.json"))) if Path("extra_drops.json").exists() else None
DROP = {tuple(k.split("|")) if isinstance(k, str) else k: v for k, v in DROP.items()}
DROP = {(a, b, int(c)): v for (a, b, c), v in DROP.items()}
manifest, byfile = [], defaultdict(list)
for h in H:
    key = (h["tag"], h["file"].split("/")[-1], h["i1"])
    reason = DROP.get(key)
    if reason is None and h["op"] == "delete" and not h["old"].strip():
        reason = "blank-line deletion (no effect)"
    labels = sorted({a or b for a, b in re.findall(r'"\[UNSOUNDNESS\] "\s*\+\s*"([A-Za-z0-9_]+)"|\[UNSOUNDNESS\] ([a-z]+_[A-Za-z0-9_]+)', h["new"])})
    manifest.append({"representative": h["rep"], "file": "src/" + h["file"], "orig_line": h["i1"] + 1, "op": h["op"],
                     "labels": labels, "kept": reason is None, "dropped_reason": reason})
    if reason is None: byfile[h["file"]].append(h)
for rel, hs in byfile.items():
    a = (ORIG/"src"/rel).read_text().splitlines(keepends=True)
    out, pos, seen = [], 0, set()
    # inserts at i1 go before a replace starting at i1; stable within an anchor (rep order)
    for h in sorted(hs, key=lambda h: (h["i1"], h["op"] != "insert")):
        assert h["i1"] >= pos, ("overlap", rel, h["tag"], h["i1"], pos)
        out += a[pos:h["i1"]]; pos = h["i1"]
        k = (h["i1"], h["i2"], h["new"])
        if k in seen: continue            # identical text at the same anchor (imports, flags)
        seen.add(k)
        out.append(h["new"]); pos = h["i2"]
    out += a[pos:]
    (OUT/"src"/rel).write_text("".join(out))
    print(f"{rel.split('/')[-1]:32s} hunks={len(hs):2d}  [UNSOUNDNESS]={''.join(out).count('[UNSOUNDNESS]')}")
json.dump(manifest, open(OUT/"FULL_WARNING_MANIFEST.json", "w"), indent=1)
reps = {m["representative"] for m in manifest}
print("hunks kept", sum(m["kept"] for m in manifest), "dropped", sum(not m["kept"] for m in manifest), "| reps:", len(reps))
