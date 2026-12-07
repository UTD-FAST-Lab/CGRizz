#!/usr/bin/env python3
"""
Seeded stratified sample (n = 100 over the 1227 grouped edges) -> <tool>/runs.json
and <tool>/reserve.json for OPAL and Soot. WALA is already covered by its
earlier size-proportional sample (wala/runs.json), so it is left untouched.

Design (see ../README.md): proportional allocation by tool, then by group.
Groups with >= N_tool/n_tool members are their own stratum; the rest are pooled
into one 'pool' stratum per tool, drawn at random over its edges.
Runs already in <tool>/runs.json without "drawn" (reused from the first sample)
count towards their stratum. Reserve = max(2, n_h) edges per stratum, continuing the
same shuffle, used in order (by driver.py) to replace reruns that fail.
Replacement entries ("replaces": <failed boundary_id>) are kept as they are.

    python make_sample.py      (re-running gives the same sample)
"""
import json, math, random, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent))
from paths import CONFIGS  # noqa: E402  (configs/all_programs)
SEED = 2027
N_TOTAL = 100
TOOL_CFG = {"wala": "WALA_0-CFA", "opal": "OPAL_0-CFA", "soot": "Soot_SPARK"}
SAMPLE_TOOLS = ["opal", "soot"]


def largest_remainder(total, sizes):
    q = [total * s / sum(sizes) for s in sizes]
    a = [int(x) for x in q]
    for i in sorted(range(len(q)), key=lambda i: q[i] - a[i], reverse=True)[:total - sum(a)]:
        a[i] += 1
    return a


def analyses(tool):
    out = {}
    for bench in ["cats", "njr", "xcorpus"]:
        for a in json.loads((CONFIGS / f"pipeline_config_{bench}_{TOOL_CFG[tool]}.json").read_text())["analyses"]:
            out[a["program_name"]] = a
    return out


def main():
    groups = json.loads((HERE / "groups.json").read_text())
    n_tool = dict(zip(groups, largest_remainder(N_TOTAL, [sum(g["size"] for g in groups[t]) for t in groups])))
    plan = {}
    for tool in SAMPLE_TOOLS:
        rng = random.Random(f"{SEED}-{tool}")
        gs, n = groups[tool], n_tool[tool]
        thr = sum(g["size"] for g in gs) / n
        strata = [{"name": Path(g["representative"]).name, "groups": [g]} for g in gs if g["size"] >= thr]
        strata.append({"name": "pool", "groups": [g for g in gs if g["size"] < thr]})
        alloc = largest_remainder(n, [sum(g["size"] for g in s["groups"]) for s in strata])

        cfg = analyses(tool)
        runs_path = ROOT / tool / "runs.json"
        current = json.loads(runs_path.read_text())
        existing = [r for r in current if not r.get("drawn")]  # keep only reused runs
        replacements = [r for r in current if r.get("replaces")]
        done = {(r["member"]["program"], r["member"]["boundary_id"]) for r in existing}
        # earlier entries carry no stratum; attach it from the population
        rep_of = {(m["program"], m["boundary_id"]): g for g in gs for m in g["members"]}

        def entry(m, g, stratum, rank):
            prog_dir = Path(g["representative"]).parents[2].name
            return {"tool": tool, "drawn": True, "tier": "pool" if stratum == "pool" else "group", "stratum": stratum,
                    "group_size": g["size"], "sample_rank": rank, "representative": g["representative"],
                    "member": {"program": m["program"], "bench": m["bench"], "boundary_id": m["boundary_id"],
                               "boundary_index": int(re.match(r"b(\d+)_", m["boundary_id"]).group(1)),
                               "cross_program": m["program"] != prog_dir},
                    "analysis": cfg[m["program"]]}

        runs, reserve = [], {}
        for s, n_h in zip(strata, alloc):
            members = [(m, g) for g in s["groups"] for m in g["members"]]
            prior = [r for r in existing if rep_of.get((r["member"]["program"], r["member"]["boundary_id"])) in s["groups"]]
            for i, r in enumerate(prior):
                runs.append(dict(r, tier="pool" if s["name"] == "pool" else "group", stratum=s["name"], sample_rank=i))
            fresh = [x for x in members if (x[0]["program"], x[0]["boundary_id"]) not in done]
            rng.shuffle(fresh)
            k = max(0, n_h - len(prior))
            r_k = max(2, n_h)
            runs += [entry(m, g, s["name"], len(prior) + i) for i, (m, g) in enumerate(fresh[:k])]
            reserve[s["name"]] = [entry(m, g, s["name"], len(prior) + k + i) for i, (m, g) in enumerate(fresh[k:k + r_k])]
            plan.setdefault(tool, []).append((s["name"], sum(g["size"] for g in s["groups"]), n_h, len(prior), k, len(reserve[s["name"]])))

        runs_path.write_text(json.dumps(runs + replacements, indent=1))
        (ROOT / tool / "reserve.json").write_text(json.dumps(reserve, indent=1))

    for tool, rows in plan.items():
        print(f"{tool}: n={n_tool[tool]}  new={sum(r[4] for r in rows)}  reused={sum(r[3] for r in rows)}  reserve={sum(r[5] for r in rows)}")
        for name, N_h, n_h, p, k, rk in rows:
            print(f"  {N_h:4d} edges  n={n_h:2d}  reused={p}  new={k:2d}  reserve={rk}  {name[:70]}")


if __name__ == "__main__":
    main()
