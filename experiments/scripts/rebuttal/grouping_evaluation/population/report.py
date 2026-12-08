#!/usr/bin/env python3
"""
Results of the grouping evaluation: 100 judged edges = WALA 20 + OPAL 36 + Soot 44.

  - WALA: 20 edges drawn (seeded) from its successful reruns, allocated to its
    groups proportionally (same stratification rule as OPAL/Soot) -> wala/sample20.csv
  - OPAL/Soot: every successful rerun of the stratified sample.
  - review/<tool>/<nn>_<edge>.md: representative vs member report, side by side.
  - README.md: the block between the results markers is regenerated.

    python population/report.py            (keeps existing review pages)
    python population/report.py --force    (regenerates them: drops manual review notes)
"""
import csv, json, math, os, random, re, sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from run_rebuttal import run_dir  # noqa: E402
from paths import remap  # noqa: E402

SEED = 2027
N_TOOL = {"wala": 20, "opal": 36, "soot": 44}   # judged edges
DESIGN_N = {"wala": 20, "opal": 38, "soot": 46}  # allocation the strata were built with
START, END = "<!-- results:start -->", "<!-- results:end -->"


def largest_remainder(total, sizes):
    q = [total * s / sum(sizes) for s in sizes]
    a = [int(x) for x in q]
    for i in sorted(range(len(q)), key=lambda i: q[i] - a[i], reverse=True)[:total - sum(a)]:
        a[i] += 1
    return a


def ok(r):
    d = run_dir(r)
    return bool(d and (d / "pipeline_result.json").exists() and json.loads((d / "pipeline_result.json").read_text()).get("success"))


def link(path, frm):
    """Relative, percent-encoded link from page `frm` to `path` ($, <init> etc. in edge names)."""
    return quote(os.path.relpath(Path(path).resolve(), frm.parent))


def strata(tool, groups):
    gs = groups[tool]
    thr = sum(g["size"] for g in gs) / DESIGN_N[tool]
    st_of = {Path(g["representative"]).name: (Path(g["representative"]).name if g["size"] >= thr else "pool") for g in gs}
    N_h = defaultdict(int)
    for g in gs:
        N_h[st_of[Path(g["representative"]).name]] += g["size"]
    return st_of, N_h


def report_block(rep):
    try:
        return json.loads(Path(rep).read_text())
    except Exception as e:
        return {"error": str(e)}


def side(title, rpt, report_path, run_path, page):
    tl = rpt.get("toolLimitation", {})
    tl = tl if isinstance(tl, dict) else {"reason": tl}
    out = [f"## {title}", "",
           f"- edge: `{rpt.get('caller', '?')}` → `{rpt.get('target', '?')}`",
           f"- pattern_class: `{rpt.get('pattern_class', '?')}`",
           f"- full report: [unsoundness_report.json]({link(report_path, page)}) · run dir: [{Path(run_path).name[:60]}]({link(run_path, page)})", ""]
    for k, v in tl.items():
        out += [f"**toolLimitation.{k}**", "", v if isinstance(v, str) else f"```\n{json.dumps(v, indent=1)}\n```", ""]
    ev = rpt.get("evidence", [])
    if ev:
        out += ["**evidence**", ""] + [f"- {e}" for e in (ev if isinstance(ev, list) else [ev])] + [""]
    return out


def main():
    groups = json.loads((ROOT / "population" / "groups.json").read_text())
    size = {t: {Path(g["representative"]).name: g["size"] for g in groups[t]} for t in groups}
    cases = {}
    for tool in ["wala", "opal", "soot"]:
        verd = {(v["member_program"], v["member_boundary_id"]): v for v in csv.DictReader(open(ROOT / tool / "verdicts.csv"))}
        st_of, N_h = strata(tool, groups)
        runs = [r for r in json.loads((ROOT / tool / "runs.json").read_text()) if ok(r)]
        rows = []
        for r in runs:
            m = r["member"]
            v = verd[(m["program"], m["boundary_id"])]
            rows.append({"run": r, "verdict": v, "stratum": st_of[Path(r["representative"]).name]})
        if tool == "wala":   # proportional, seeded subsample of 20
            rng = random.Random(f"{SEED}-wala-20")
            names = sorted(N_h, key=lambda s: -N_h[s])
            alloc = dict(zip(names, largest_remainder(N_TOOL["wala"], [N_h[s] for s in names])))
            pick = []
            for s in names:
                pool = sorted([x for x in rows if x["stratum"] == s], key=lambda x: x["run"]["member"]["boundary_id"])
                assert len(pool) >= alloc[s], (s, len(pool), alloc[s])
                pick += rng.sample(pool, alloc[s])
            rows = pick
            with open(ROOT / "wala" / "sample20.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["stratum", "group_size", "member_program", "member_boundary_id"])
                for x in rows:
                    w.writerow([x["stratum"], size[tool][Path(x["run"]["representative"]).name], x["run"]["member"]["program"], x["run"]["member"]["boundary_id"]])
        assert len(rows) == N_TOOL[tool], (tool, len(rows))
        rows.sort(key=lambda x: (-size[tool][Path(x["run"]["representative"]).name], x["run"]["representative"], x["run"]["member"]["boundary_id"]))
        cases[tool] = (rows, N_h)

    # review pages. They carry the manual review (realm_results.py reads it), so existing
    # pages are kept unless --force is given.
    force = "--force" in sys.argv
    for tool, (rows, _) in cases.items():
        d = ROOT / "review" / tool
        d.mkdir(parents=True, exist_ok=True)
        keep = any(d.glob("*.md")) and not force
        if keep:
            print(f"review/{tool}: keeping the existing (reviewed) pages; --force regenerates them")
        else:
            for p in d.glob("*.md"):
                p.unlink()
        for i, x in enumerate(rows, 1):
            r, v = x["run"], x["verdict"]
            m = r["member"]
            page = d / f"{i:02d}_{re.sub(r'[^A-Za-z0-9._-]', '_', m['boundary_id'])[:80]}.md"
            x["page"] = page
            if keep:
                continue
            mem_dir = run_dir(r)
            lines = [f"# {tool.upper()} #{i}: `{m['boundary_id']}`", "",
                     f"- member program: `{m['program']}` ({m['bench']}, {'cross-program' if m['cross_program'] else 'same program as representative'})",
                     f"- representative: `{Path(r['representative']).name}` (group of {size[tool][Path(r['representative']).name]}, stratum `{x['stratum'][:60]}`)",
                     f"- draft verdict: strict **{v['verdict']}**, realm **{v['verdict_same_realm']}**",
                     f"- note: {v['note']}", ""]
            rep_dir = remap(r["representative"])
            lines += side("Representative", report_block(rep_dir + "/unsoundness_report.json"),
                          rep_dir + "/unsoundness_report.json", rep_dir, page)
            lines += side("Group member", report_block(mem_dir / "unsoundness_report.json"),
                          mem_dir / "unsoundness_report.json", mem_dir, page)
            page.write_text("\n".join(lines))

    # results block
    readme = ROOT / "README.md"
    B = [START, "", "## Results (100 judged edges: WALA 20, OPAL 36, Soot 44)", "",
         "Draft verdicts (to be reviewed) are in `<tool>/verdicts.csv`. The 20 WALA edges used are listed in `wala/sample20.csv`.",
         "A verdict of strict `same` means the member has the same specific tool mechanism as the representative, so fixing the "
         "representative's cause would fix the member. A verdict of realm `same` means the same broader family of limitation. "
         "The estimates weight each stratum by its share of grouped edges. The intervals are 95% and use the variance observed in each stratum. "
         "Failed reruns (including all 26 Apache POI `StandardRecord` edges in the two largest groups) are not judged, "
         "so the estimates assume failed edges behave like successful ones.", ""]
    est_rows, totals = [], {}
    for tool, (rows, N_h) in cases.items():
        N = sum(N_h.values())
        obs = defaultdict(lambda: [0, 0, 0])
        for x in rows:
            o = obs[x["stratum"]]
            o[0] += 1; o[1] += x["verdict"]["verdict"] == "same"; o[2] += x["verdict"]["verdict_same_realm"] == "same"
        res = []
        for c in (1, 2):
            covered = sum(N_h[s] for s in obs)
            e = sum(N_h[s] * o[c] / o[0] for s, o in obs.items()) / covered
            var = sum((N_h[s] / N) ** 2 * (o[c] / o[0]) * (1 - o[c] / o[0]) / max(o[0] - 1, 1) * (1 - o[0] / N_h[s]) for s, o in obs.items())
            res.append((e, 1.96 * math.sqrt(var)))
        totals[tool] = (N, res)
        est_rows.append(f"| {tool.upper()} | {N} | {len(rows)} | {sum(x['verdict']['verdict']=='same' for x in rows)} | "
                        f"{sum(x['verdict']['verdict_same_realm']=='same' for x in rows)} | {res[0][0]:.0%} ±{res[0][1]*100:.0f} | {res[1][0]:.0%} ±{res[1][1]*100:.0f} |")
    NT = sum(v[0] for v in totals.values())
    ov = []
    for i in range(2):
        e = sum(v[0] * v[1][i][0] for v in totals.values()) / NT
        m = 1.96 * math.sqrt(sum((v[0] / NT) ** 2 * (v[1][i][1] / 1.96) ** 2 for v in totals.values()))
        ov.append((e, m))
    B += ["| Tool | Grouped edges | Judged | Strict same | Realm same | Est. strict | Est. realm |", "|---|---|---|---|---|---|---|"] + est_rows
    B += [f"| **All** | {NT} | 100 | {sum(sum(x['verdict']['verdict']=='same' for x in c[0]) for c in cases.values())} | "
          f"{sum(sum(x['verdict']['verdict_same_realm']=='same' for x in c[0]) for c in cases.values())} | "
          f"**{ov[0][0]:.0%} ±{ov[0][1]*100:.0f}** | **{ov[1][0]:.0%} ±{ov[1][1]*100:.0f}** |", ""]

    B += ["### Per group", ""]
    for tool, (rows, N_h) in cases.items():
        B += [f"**{tool.upper()}**", "", "| Stratum | Grouped edges | Judged | Strict same | Realm same |", "|---|---|---|---|---|"]
        by = defaultdict(list)
        for x in rows:
            by[x["stratum"]].append(x)
        for s in sorted(by, key=lambda s: (s == "pool", -N_h[s])):
            xs = by[s]
            B.append(f"| `{s[:70]}` | {N_h[s]} | {len(xs)} | {sum(x['verdict']['verdict']=='same' for x in xs)} | {sum(x['verdict']['verdict_same_realm']=='same' for x in xs)} |")
        B.append("")

    B += ["### To review: members NOT in the same realm as their representative", "",
          "Each link opens a page with both reports side by side, plus links to the full JSON reports and run folders.", ""]
    for tool, (rows, _) in cases.items():
        bad = [x for x in rows if x["verdict"]["verdict_same_realm"] != "same"]
        B += [f"**{tool.upper()}** ({len(bad)} of {len(rows)})", ""]
        for x in bad:
            m = x["run"]["member"]
            B.append(f"- [`{m['boundary_id'][:90]}`]({quote(str(x['page'].relative_to(ROOT)))}) vs rep `{Path(x['run']['representative']).name[:60]}`: {x['verdict']['note']}")
        B.append("")
    uns = [(t, x) for t, (rows, _) in cases.items() for x in rows if "unsure" in x["verdict"]["note"] and x["verdict"]["verdict_same_realm"] == "same"]
    if uns:
        B += ["### Also worth a look: realm `same` but marked unsure", ""]
        for t, x in uns:
            B.append(f"- {t.upper()} [`{x['run']['member']['boundary_id'][:90]}`]({quote(str(x['page'].relative_to(ROOT)))}): {x['verdict']['note']}")
        B.append("")
    B += [END]

    text = readme.read_text()
    block = "\n".join(B)
    if START in text:
        text = text[:text.index(START)] + block + text[text.index(END) + len(END):]
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    readme.write_text(text)
    print("\n".join(est_rows), f"\noverall strict {ov[0][0]:.0%} ±{ov[0][1]*100:.0f}, realm {ov[1][0]:.0%} ±{ov[1][1]*100:.0f}")


if __name__ == "__main__":
    main()
