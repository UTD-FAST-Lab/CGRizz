#!/usr/bin/env python3
"""
Realm-level results after manual review -> review/realm_results.md

Reads the reviewed pages in review/<tool>/*.md. A member counts as realm `same` if
the draft realm is `same`, or if the reviewer appended "Same" after a `different`
draft realm on the "draft verdict" line.

    python population/realm_results.py
"""
import glob, json, math, re, sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "population"))
from report import strata  # noqa: E402

TOOLS = ["wala", "opal", "soot"]


def main():
    groups = json.loads((ROOT / "population" / "groups.json").read_text())
    rows, tot, diff_list = {}, {}, []
    for t in TOOLS:
        st_of, N_h = strata(t, groups)
        N = sum(N_h.values())
        obs = defaultdict(lambda: [0, 0])
        for p in sorted(glob.glob(str(ROOT / "review" / t / "*.md"))):
            s = Path(p).read_text()
            rep = re.search(r"- representative: `([^`]+)`", s).group(1)
            m = re.search(r"draft verdict: strict \*\*(\w+)\*\*, realm \*\*(\w+)\*\*(.*)", s)
            same = m.group(2) == "same" or "same" in m.group(3).lower()
            o = obs[st_of[rep]]
            o[0] += 1; o[1] += same
            if not same:
                bid = re.search(r"^# \w+ #\d+: `([^`]+)`", s, re.M).group(1)
                note = re.search(r"^- note: (.*)$", s, re.M).group(1)
                diff_list.append((t, bid, Path(p).relative_to(ROOT / "review"), rep, note))
        n, k = sum(o[0] for o in obs.values()), sum(o[1] for o in obs.values())
        e = sum(N_h[s] * o[1] / o[0] for s, o in obs.items()) / sum(N_h[s] for s in obs)
        var = sum((N_h[s] / N) ** 2 * (o[1] / o[0]) * (1 - o[1] / o[0]) / max(o[0] - 1, 1) * (1 - o[0] / N_h[s]) for s, o in obs.items())
        srs = 1.96 * math.sqrt((k / n) * (1 - k / n) / n * (N - n) / (N - 1))
        tot[t] = (N, n, k, e, 1.96 * math.sqrt(var), srs)
        rows[t] = (obs, N_h)

    NT = sum(v[0] for v in tot.values())
    n_all, k_all = sum(v[1] for v in tot.values()), sum(v[2] for v in tot.values())
    e_all = sum(v[0] * v[3] for v in tot.values()) / NT
    m_all = 1.96 * math.sqrt(sum((v[0] / NT) ** 2 * (v[4] / 1.96) ** 2 for v in tot.values()))
    srs_all = 1.96 * math.sqrt((k_all / n_all) * (1 - k_all / n_all) / n_all * (NT - n_all) / (NT - 1))

    L = ["# Grouping evaluation: realm-level results (after manual review)", "",
         "A grouped edge is counted as correct (realm `same`) when its root cause, found by an independent `single`-mode rerun, "
         "belongs to the same tool-limitation family as its representative's. Sample: 100 edges (WALA 20, OPAL 36, Soot 44), "
         "stratified by tool and group. Failed reruns are not judged; that includes 26 Apache POI `StandardRecord` edges in the two largest groups.", "",
         "## Overall", "",
         "| Tool | Grouped edges | Judged | Same realm | Different | Stratified estimate | Conservative (SRS) |",
         "|---|---|---|---|---|---|---|"]
    for t in TOOLS:
        N, n, k, e, m, srs = tot[t]
        L.append(f"| {t.upper() if t != 'soot' else 'Soot'} | {N} | {n} | {k} ({k/n:.0%}) | {n-k} | {e:.1%}" + (f" ±{m*100:.1f}" if m > 0 else " (±0†)") + f" | {k/n:.0%} ±{srs*100:.1f} |")
    L += [f"| **All** | **{NT}** | **{n_all}** | **{k_all} ({k_all/n_all:.0%})** | **{n_all-k_all}** | **{e_all:.1%} ±{m_all*100:.1f}** (≈{e_all*NT:.0f} of {NT}) | **{k_all/n_all:.0%} ±{srs_all*100:.1f}** |", "",
          "The stratified estimate weights each group's share of `same` edges by its number of grouped edges. The intervals are 95%. "
          "The conservative column treats the sample as a simple random sample (with the finite-population correction). "
          "† Every sampled WALA group came out all `same` or all `different`, so the within-group variance is 0 and the stratified interval "
          "understates the uncertainty; use the conservative interval for WALA.", ""]

    L += ["## Per group", ""]
    for t in TOOLS:
        obs, N_h = rows[t]
        L += [f"### {t.upper() if t != 'soot' else 'Soot'}", "",
              "| Group (representative) | Grouped edges | Sampled | Same realm | Different |", "|---|---|---|---|---|"]
        for s in sorted(obs, key=lambda s: (s == "pool", -N_h[s])):
            o = obs[s]
            name = "pool of small groups" if s == "pool" else f"`{s}`"
            L.append(f"| {name} | {N_h[s]} | {o[0]} | {o[1]} | {o[0]-o[1]} |")
        L += [f"| **Total** | **{sum(N_h.values())}** | **{sum(o[0] for o in obs.values())}** | **{sum(o[1] for o in obs.values())}** | **{sum(o[0]-o[1] for o in obs.values())}** |", ""]

    L += ["## Members in a different realm from their representative", ""]
    for t, bid, page, rep, note in diff_list:
        L.append(f"- {t.upper() if t != 'soot' else 'Soot'}: [`{bid}`]({quote(str(page))}) vs `{rep}`: {note}")
    L.append("")
    (ROOT / "review" / "realm_results.md").write_text("\n".join(L))
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
