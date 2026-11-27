"""Build the final paper (Word) from results/ and figures/.

Usage:  python -m report.build_report      -> report/AI_Study_Scheduler_Final_Report.docx
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from report.acm_docx import ACMDoc, C, SANS
from report import content as T

OUT = "report/AI_Study_Scheduler_Final_Report.docx"


def stats():
    df = pd.read_csv("results/eval_weeks.csv")
    sm = df.groupby(["config", "student"]).agg(
        adherence=("adherence", "mean"), miss=("deadlines_missed", "sum"),
        due=("deadlines_due", "sum"), balance=("balance_std", "mean"),
        ret=("reward", "sum"), solve=("solve_time", "mean")).reset_index()
    sm["miss_rate"] = sm.miss / sm.due.clip(lower=1)
    R = {"n_students": int(df.student.nunique()), "n_weeks": int(len(df)),
         "violations": int((~df.hard_ok.astype(bool)).sum()),
         "solver_weeks": int((df.config != "naive").sum()),
         "fallback": int((df.status == "GREEDY_FALLBACK").sum()),
         "shortfall_weeks": int((df.shortfall > 0).sum())}
    for c, g in sm.groupby("config"):
        for m in ["adherence", "miss_rate", "balance", "ret", "solve"]:
            v = g[m].values
            R[f"{c}_{m}"] = float(v.mean())
            R[f"{c}_{m}_ci"] = float(1.96 * v.std(ddof=1) / np.sqrt(len(v)))
    piv = sm.pivot(index="student", columns="config")
    for best in ["ppo", "sac", "static"]:
        if best not in sm.config.unique():
            continue
        for base in ["static", "naive", "random"]:
            if base == best:
                continue
            for m in ["ret", "adherence", "miss_rate", "balance"]:
                a, b = piv[m][best], piv[m][base]
                try:
                    p = wilcoxon(a, b).pvalue
                except ValueError:
                    p = 1.0
                R[f"p_{best}_{base}_{m}"] = float(p)
                R[f"win_{best}_{base}_{m}"] = float(((a < b) if m in ("miss_rate", "balance") else (a > b)).mean())
    # density split
    df["high"] = df.density_now >= 3
    for c, g in df.groupby("config"):
        for h, gg in g.groupby("high"):
            k = "hi" if h else "lo"
            R[f"{c}_{k}_adh"] = float(gg.groupby("student").adherence.mean().mean())
            R[f"{c}_{k}_rew"] = float(gg.groupby("student").reward.mean().mean())
    R["frac_high"] = float(df[df.config == "static"].high.mean())
    for c in ["ppo", "sac"]:
        if f"{c}_hi_rew" in R:
            R[f"{c}_gain_hi"] = R[f"{c}_hi_rew"] - R["static_hi_rew"]
            R[f"{c}_gain_lo"] = R[f"{c}_lo_rew"] - R["static_lo_rew"]
    # learned-weight correlations with hidden traits
    for algo in ["ppo", "sac"]:
        d = df[df.config == algo]
        if d.empty:
            continue
        W = np.log10(np.array([json.loads(w) for w in d.weights]))
        g = pd.DataFrame(W, columns=T.TERMS).assign(student=d.student.values,
                                                    fat=d.fatigue_sens.values, en=d.energy_sens.values,
                                                    ov=d.overload_sens.values, pr=d.procrastination.values,
                                                    week=d.week.values)
        s = g.groupby("student").mean()
        R[f"{algo}_r_fat_spacing"] = float(np.corrcoef(s.fat, s.spacing)[0, 1])
        R[f"{algo}_r_en_energy"] = float(np.corrcoef(s.en, s.energy)[0, 1])
        R[f"{algo}_r_ov_balance"] = float(np.corrcoef(s.ov, s.balance)[0, 1])
        R[f"{algo}_r_ov_overload"] = float(np.corrcoef(s.ov, s.overload)[0, 1])
        R[f"{algo}_w_std_within"] = float(g.groupby("student")[T.TERMS].std().mean().mean())
        R[f"{algo}_w_mean"] = {t: float(10 ** g[t].mean()) for t in T.TERMS}
        hi = d.density_now.values >= 3
        R[f"{algo}_w_hi"] = {t: float(10 ** g[t][hi].mean()) for t in T.TERMS}
        R[f"{algo}_w_lo"] = {t: float(10 ** g[t][~hi].mean()) for t in T.TERMS}
        R[f"{algo}_w_first"] = {t: float(10 ** g[t][g.week == 0].mean()) for t in T.TERMS}
        R[f"{algo}_w_last"] = {t: float(10 ** g[t][g.week == g.week.max()].mean()) for t in T.TERMS}
    tr = {}
    for algo in ["ppo", "sac"]:
        try:
            ms = [pd.read_csv(f, skiprows=1) for f in (f"results/train_{algo}.monitor.csv",
                  f"results/train_{algo}_v3.monitor.csv") if os.path.exists(f)]
            tr[algo] = (sum(len(m) for m in ms), int(sum(m.l.sum() for m in ms)),
                        float(sum(m.t.max() for m in ms) / 60))
        except FileNotFoundError:
            pass
    R["train"] = tr
    rep = pd.read_csv("results/replication_eval.csv")
    rs = rep.groupby(["config", "student"]).agg(
        ret=("reward", "sum"), adherence=("adherence", "mean"), miss=("deadlines_missed", "sum"),
        due=("deadlines_due", "sum"), balance=("balance_std", "mean")).reset_index()
    rs["miss_rate"] = rs.miss / rs.due.clip(lower=1)
    R["rep_n"] = int(rs.student.nunique())
    rp = rs.pivot(index="student", columns="config")
    for c in rs.config.unique():
        for m in ["ret", "adherence", "miss_rate", "balance"]:
            R[f"rep_{c}_{m}"] = float(rp[m][c].mean())
            if c != "static":
                R[f"rep_p_{c}_{m}"] = float(wilcoxon(rp[m][c], rp[m]["static"]).pvalue)
    b = json.load(open("results/solve_benchmark.json"))
    R["bench_mean_ms"], R["bench_p95_ms"], R["bench_n"] = b["mean_ms"], b["p95_ms"], b["n"]
    R["bench_fallback"] = b["status"].get("GREEDY_FALLBACK", 0) / b["n"]
    return R


def fmt(R, key, d=3):
    return f"{R[key]:.{d}f}"


def build():
    R = stats()
    D = ACMDoc()

    # ---------------- title block (one column)
    D.para(T.TITLE, size=18, font=SANS, bold=True, align=C, after=8)
    t = D.doc.add_table(rows=1, cols=2)
    for cell, a in zip(t.rows[0].cells, T.AUTHORS):
        p = cell.paragraphs[0]
        p.alignment = C
        D._runs(p, a["name"], size=12, font=SANS)
        for ln in a["affil"]:
            q = cell.add_paragraph(); q.alignment = C
            D._runs(q, ln, size=10, font=SANS)
        q = cell.add_paragraph(); q.alignment = C
        D._runs(q, a["email"], size=12, font=SANS)
    D.para("", after=10)

    # ---------------- two-column body
    D.two_column()
    D.copyright_box(T.COPYRIGHT)
    D.unnumbered("Abstract")
    D.body(T.abstract(R))
    D.unnumbered("CCS Concepts")
    D.body(T.CCS)
    D.unnumbered("Keywords")
    D.body(T.KEYWORDS)

    for sec in T.sections(R):
        kind = sec[0]
        if kind == "section":
            D.section(sec[1])
        elif kind == "sub":
            D.subsection(sec[1])
        elif kind == "p":
            D.body(sec[1])
        elif kind == "bullets":
            D.bullets(sec[1])
        elif kind == "eq":
            D.equation(sec[1], sec[2])
        elif kind == "fig":            # column-width figure
            D.figure(sec[1], sec[2], width=3.25)
        elif kind == "widefig":        # spans both columns
            D.one_column()
            D.figure(sec[1], sec[2], width=6.9)
            D.two_column()
        elif kind == "widetable":      # spans both columns
            D.one_column()
            D.table(sec[1], sec[2], sec[3], size=sec[4] if len(sec) > 4 else 8)
            D.two_column()
        elif kind == "table":
            D.table(sec[1], sec[2], sec[3], size=sec[4] if len(sec) > 4 else 8)
        elif kind == "colbreak":
            D.column_break()

    D.unnumbered("References")
    for i, ref in enumerate(T.REFERENCES, 1):
        D.reference(i, ref)
    D.one_column()          # continuous break balances the two reference columns
    D.save(OUT)
    import shutil
    try:
        shutil.copyfile(OUT, "AI_Study_Scheduler_Final_Report.docx")
    except Exception:
        pass
    print("wrote", OUT)
    return R


if __name__ == "__main__":
    build()
