"""All paper figures. Usage: python -m figures.make_figures [arch|all]"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

OUT = "figures/"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "legend.fontsize": 7,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": "#52514e", "axes.linewidth": 0.6,
    "xtick.color": "#52514e", "ytick.color": "#52514e", "axes.grid": True,
    "grid.color": "#e4e3df", "grid.linewidth": 0.5, "axes.axisbelow": True,
    "savefig.dpi": 300, "mathtext.fontset": "stix", "savefig.bbox": "tight",
})
INK, INK2 = "#0b0b0b", "#52514e"
# fixed entity -> colour (never by rank)
COL = {"ppo": "#2a78d6", "static": "#eb6834", "naive": "#1baf7a", "sac": "#eda100", "random": "#e87ba4"}
LABEL = {"naive": "Naive fixed", "static": "CP-SAT static", "random": "CP-SAT random w",
         "sac": "Bi-level SAC", "ppo": "Bi-level PPO"}
ORDER = ["naive", "static", "random", "sac", "ppo"]
TERMS = ["energy", "spacing", "balance", "urgency", "switching", "overload"]
TERM_COL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]


def save(fig, name):
    fig.savefig(OUT + name + ".png")
    fig.savefig(OUT + name + ".pdf")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 1
def fig_architecture():
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 52); ax.axis("off")

    def band(y, h, title, fc, top=True):
        ax.add_patch(FancyBboxPatch((1, y), 98, h, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc=fc, ec="#c3c2b7", lw=0.8))
        ax.text(2.5, y + h - 1.6 if top else y + 1.4, title, fontsize=8, weight="bold", color=INK,
                va="top" if top else "bottom")

    def box(x, y, w, h, title, sub, accent):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                                    fc="white", ec=accent, lw=1.1))
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center", fontsize=7.2,
                weight="bold", color=INK)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=6.3,
                color=INK2, linespacing=1.15)

    def arrow(x1, y1, x2, y2, txt=None, off=(0, 1.3), style="-|>", ls="-"):
        ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle=style, color=INK2,
                    lw=0.9, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=8))
        if txt:
            ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], txt, ha="center",
                    fontsize=6, color=INK2, style="italic")

    blue, orange = "#2a78d6", "#eb6834"
    band(30, 21, "UPPER LEVEL  -  RL policy shapes the objective (student behaviour)", "#eef4fc")
    band(5.5, 21, "LOWER LEVEL  -  CP-SAT guarantees feasibility (hard constraints)", "#fdf1ec", top=False)

    y1, h, w = 33, 11, 20.5
    X = [3, 27.5, 52, 76.5]
    box(X[0], y1, w, h, "Simulated Student", "traits: procrastination,\ndifficulty, energy curve", blue)
    box(X[1], y1, w, h, "State Encoder", "adherence contrasts, owed\nhours, deadline density", blue)
    box(X[2], y1, w, h, "RL Policy (PPO / SAC)", r"$\pi_\theta(a_t\,|\,s_t)$", blue)
    box(X[3], y1, w, h, "Weight Injection", r"$a_t \in [-1,1]^6$" + "\n" + r"$\rightarrow\ w_t \in [0.1,10]^6$", blue)
    for i in range(3):
        arrow(X[i] + w, y1 + h / 2, X[i + 1], y1 + h / 2)
    ax.text(X[2] - 2, y1 + h / 2 + 1.0, r"$s_t$", ha="center", fontsize=7, color=INK2)
    ax.text(X[3] - 2, y1 + h / 2 + 1.0, r"$a_t$", ha="center", fontsize=7, color=INK2)

    y2 = 11.5
    box(X[3], y2, w, h, "Hard Constraints", "classes, no overlap,\ndaily cap, deadlines", orange)
    box(X[2], y2, w, h, "CP-SAT Solver", r"min $\Sigma_i\, w_i\,v_i + M\cdot$slack" + "\n(greedy warm start)", orange)
    box(X[1], y2, w, h, "Weekly Schedule", "feasible by construction\n7 days x 14 slots", orange)
    box(X[0], y2, w, h, "Execution & Feedback", "adherence log,\ndeadline misses", orange)
    for i in (3, 2, 1):
        arrow(X[i], y2 + h / 2, X[i - 1] + w, y2 + h / 2)
    # weights drop into the solver
    arrow(X[3] + w / 2, y1, X[2] + w / 2 + 3, y2 + h)
    ax.text(88, 26.2, r"$w_t$ as objective" + "\ncoefficients", fontsize=6.2, color=INK2, style="italic")
    # next state (simulated or real student) and reward
    arrow(X[0] + 6, y2 + h, X[0] + 6, y1)
    ax.text(X[0] + 7.5, 27.4, "next-week state", fontsize=6.2, color=INK2, style="italic")
    ax.annotate("", (X[2] + 6, y1), (X[0] + w - 3, y2 + h), arrowprops=dict(arrowstyle="-|>", color=blue,
                lw=1.0, ls="--", mutation_scale=8))
    ax.text(X[1] - 3, 29.3, r"reward $r_t$ (policy update)", fontsize=6.2, color=blue, style="italic")
    ax.text(50, 1.5, "Evaluation: naive fixed  vs  CP-SAT static weights  vs  CP-SAT random weights  "
            "vs  bi-level RL-guided CP-SAT (PPO, SAC)", ha="center", fontsize=6.6, color=INK)
    save(fig, "fig1_architecture")


# ---------------------------------------------------------------- Figure 2
def fig_training():
    fig, ax = plt.subplots(figsize=(3.33, 2.1))
    for algo in ["sac", "ppo"]:
        parts = [pd.read_csv(f, skiprows=1) for f in (f"results/train_{algo}.monitor.csv",
                 f"results/train_{algo}_v3.monitor.csv") if os.path.exists(f)]
        x0 = 0
        for k, d in enumerate(parts):
            x = np.arange(len(d)) + x0
            r = d["r"].rolling(100, min_periods=20).mean()
            ax.plot(x, d["r"], color=COL[algo], alpha=0.08, lw=0.4)
            ax.plot(x, r, color=COL[algo], lw=1.6, label=LABEL[algo] if k == 0 else None)
            if k == 1:
                ax.axvline(x0, color=COL[algo], lw=0.8, ls="--")
            x0 += len(d)
    if any(os.path.exists(f"results/train_{a}_v3.monitor.csv") for a in ("ppo", "sac")):
        ax.text(0.98, 0.04, "dashed: resumed with\nexpected-completion reward", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=6, color=INK2)
        ax.legend(frameon=False, loc="lower left")
    ax.set_xlabel("Training episode (14-week semester)")
    ax.set_ylabel("Episode return")
    if not ax.get_legend():
        ax.legend(frameon=False, loc="lower right")
    save(fig, "fig2_training")


def _student_means(df):
    return df.groupby(["config", "student"]).agg(
        adherence=("adherence", "mean"),
        miss=("deadlines_missed", "sum"), due=("deadlines_due", "sum"),
        balance=("balance_std", "mean"), reward=("reward", "sum")).assign(
        miss_rate=lambda x: x.miss / x.due.clip(lower=1)).reset_index()


def _ci(v):
    return 1.96 * v.std(ddof=1) / np.sqrt(len(v))


# ---------------------------------------------------------------- Figure 3
def fig_main(df):
    sm = _student_means(df)
    cfgs = [c for c in ORDER if c in sm.config.unique()]
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.1))
    for ax, (col, title, fmt) in zip(axes, [("adherence", "Adherence rate (↑)", "{:.3f}"),
                                            ("miss_rate", "Deadline-miss rate (↓)", "{:.3f}"),
                                            ("balance", "Daily-load std, h (↓)", "{:.2f}")]):
        for i, c in enumerate(cfgs):
            v = sm[sm.config == c][col]
            ax.bar(i, v.mean(), width=0.72, color=COL[c], yerr=_ci(v), ecolor=INK2,
                   error_kw=dict(lw=0.7, capsize=2))
            ax.text(i, v.mean() + _ci(v), fmt.format(v.mean()), ha="center", va="bottom",
                    fontsize=6, color=INK)
        ax.set_xticks(range(len(cfgs)))
        ax.set_xticklabels([LABEL[c].replace(" ", "\n", 1) for c in cfgs], fontsize=6)
        ax.set_title(title)
        ax.grid(axis="x", visible=False)
        if col == "adherence":
            ax.set_ylim(0, 1.0)
    save(fig, "fig3_main_results")


# ---------------------------------------------------------------- Figure 4
def fig_density(df):
    df = df.copy()
    df["band"] = np.where(df.density_now >= 3, "High density\n(≥3 deadlines)", "Low density\n(≤2 deadlines)")
    cfgs = [c for c in ["naive", "static", "ppo", "sac"] if c in df.config.unique()]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.0))
    bands = ["Low density\n(≤2 deadlines)", "High density\n(≥3 deadlines)"]
    for ax, (col, title) in zip(axes, [("adherence", "Weekly adherence (↑)"), ("reward", "Weekly reward (↑)")]):
        wdt = 0.8 / len(cfgs)
        for j, c in enumerate(cfgs):
            for i, b in enumerate(bands):
                v = df[(df.config == c) & (df.band == b)].groupby("student")[col].mean()
                ax.bar(i + (j - (len(cfgs) - 1) / 2) * wdt, v.mean(), width=wdt * 0.92, color=COL[c],
                       yerr=_ci(v), ecolor=INK2, error_kw=dict(lw=0.6, capsize=1.5),
                       label=LABEL[c] if i == 0 else None)
        ax.set_xticks([0, 1]); ax.set_xticklabels(bands)
        ax.set_title(title); ax.grid(axis="x", visible=False)
    axes[0].set_ylim(0.5, 1.0)
    axes[1].legend(frameon=False, ncol=1, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    save(fig, "fig4_density")


# ---------------------------------------------------------------- Figure 5
def fig_schedule(best="ppo"):
    z = np.load("results/sample_schedules.npz")
    cm = z["class_mask"]
    a, b = z["static_0"], z[f"{best}_0"]
    wk = int(np.argmax([(a[k] != b[k]).sum() for k in range(len(a))]))   # week where plans differ most
    cats = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3), sharey=True)
    for ax, sch, name in zip(axes, [a[wk], b[wk]], ["CP-SAT static weights", f"Bi-level {best.upper()} weights"]):
        ax.set_xlim(0, 7); ax.set_ylim(14, 0); ax.grid(False)
        for d in range(7):
            for t in range(14):
                if cm[d, t]:
                    ax.add_patch(plt.Rectangle((d + 0.04, t + 0.04), 0.92, 0.92, fc="#e4e3df", ec="none"))
                    ax.text(d + 0.5, t + 0.55, "class", ha="center", va="center", fontsize=4.5, color=INK2)
                elif sch[d, t] >= 0:
                    s = int(sch[d, t])
                    ax.add_patch(plt.Rectangle((d + 0.04, t + 0.04), 0.92, 0.92, fc=cats[s], ec="none"))
                    ax.text(d + 0.5, t + 0.55, f"S{s+1}", ha="center", va="center", fontsize=5, color="white")
        ax.set_xticks(np.arange(7) + 0.5); ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
        ax.set_yticks(np.arange(0, 14, 2) + 0.5); ax.set_yticklabels([f"{8+h:02d}:00" for h in range(0, 14, 2)])
        ax.set_title(f"{name} (student 0, week {wk+1})")
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.tick_params(length=0)
    save(fig, "fig5_schedule")


# ---------------------------------------------------------------- Figure 6
def fig_weights(df, algo="ppo"):
    d = df[df.config == algo].copy()
    W = np.array([json.loads(w) for w in d.weights])
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.1))
    ax = axes[0]
    for i, t in enumerate(TERMS):
        m = pd.Series(np.log10(W[:, i])).groupby(d.week.values).mean()
        ax.plot(m.index + 1, m.values, color=TERM_COL[i], lw=1.6, marker="o", ms=2.5, label=t)
    ax.set_xlabel("Semester week"); ax.set_ylabel("mean log10 weight")
    ax.set_title(f"Learned weights over the semester ({algo.upper()})")
    ax.legend(frameon=False, ncol=1, fontsize=6, loc="center left", bbox_to_anchor=(1.0, 0.5))
    # adaptation to the weekly state: low- vs high-deadline-density weeks
    ax = axes[1]
    hi = d.density_now.values >= 3
    x = np.arange(len(TERMS))
    for k, (mask, lab, c) in enumerate([(~hi, "low density (≤2)", "#c3c2b7"),
                                        (hi, "high density (≥3)", "#2a78d6")]):
        ax.bar(x + (k - 0.5) * 0.38, np.log10(W[mask]).mean(axis=0), width=0.36, color=c, label=lab)
    ax.axhline(0, color=INK2, lw=0.6)
    ax.set_xticks(x); ax.set_xticklabels(TERMS)
    ax.set_ylabel("mean log10 weight"); ax.grid(axis="x", visible=False)
    ax.set_title("Learned weights by weekly deadline density")
    ax.legend(frameon=False, fontsize=6.5, loc="lower left")
    plt.tight_layout()
    save(fig, "fig6_weights")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    fig_architecture()
    if which == "all":
        df = pd.read_csv("results/eval_weeks.csv")
        rets = df.groupby("config").reward.mean()
        best = max([c for c in ("ppo", "sac") if c in rets.index], key=rets.get)
        fig_training(); fig_main(df); fig_density(df); fig_schedule(best)
        fig_weights(df, best)
    print("figures written")
