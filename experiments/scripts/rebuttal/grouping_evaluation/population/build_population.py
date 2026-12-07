#!/usr/bin/env python3
"""
Sampling frame for the grouping evaluation: every *grouped* boundary of the
paper's RQ1 table, organised by the representative that grouped it.

Uses the same rules as scripts/paper/RQ1_table.py, so the totals match the
paper (WALA 196 + OPAL 463 + Soot 568 = 1227 grouped):
  - a grouped boundary is pruned by a successful boundary of the same tool,
  - it lives in a paper subset program (NJR_25 / cats / XCORPUS_SUBSET),
  - it has no verdict of its own, and is counted once (first report wins).
The representative itself may be outside the subsets (rep_in_subset=False;
65 Soot edges).

    python build_population.py   ->  groups.json
"""
import json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from paths import PAPER_SCRIPTS  # noqa: E402
sys.path.insert(0, str(PAPER_SCRIPTS))
import RQ1_table as T  # noqa: E402  (reads $CGRIZZ_RESULTS)

HERE = Path(__file__).resolve().parent


def main():
    cats = T.discover_cats_programs()

    def bench_of(p):
        if p in T.NJR_25: return "njr"
        if p in cats: return "cats"
        if p in T.XCORPUS_SUBSET: return "xcorpus"
        return None

    out = {}
    for tool in T.TOOLS:
        verdict = set()
        for b in T.BENCHS:
            d = T.results_dir(tool, b)
            if not d.exists(): continue
            for pd in d.iterdir():
                if pd.is_dir() and bench_of(pd.name) == b:
                    verdict.update((pd.name, e.name) for e in T.edge_dirs(pd) if (e / T.PIPELINE_FILE).exists())

        seen, groups = set(), defaultdict(list)
        for b in T.BENCHS:
            d = T.results_dir(tool, b)
            if not d.exists(): continue
            for rp in sorted(d.glob("*/*/*/*/" + T.PRUNING_FILE)):
                rep = rp.parent
                res = T.read_json(rep / T.PIPELINE_FILE)
                if not res or not res.get("success"): continue
                for e in (T.read_json(rp) or {}).get("pruned_boundaries", []):
                    k = (e.get("program_name"), e.get("boundary_id"))
                    if not k[0] or not k[1] or bench_of(k[0]) is None or k in verdict or k in seen:
                        continue
                    seen.add(k)
                    groups[str(rep)].append({"program": k[0], "bench": bench_of(k[0]), "boundary_id": k[1]})

        out[tool] = sorted(
            [{"representative": r, "rep_in_subset": bench_of(Path(r).parents[2].name) is not None,
              "size": len(m), "members": m} for r, m in groups.items()],
            key=lambda g: -g["size"])
        print(f"{tool}: {len(out[tool])} groups, {sum(g['size'] for g in out[tool])} grouped edges")

    (HERE / "groups.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
