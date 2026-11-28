#!/usr/bin/env python3
"""
Reproducible scientific plot generator for SCADA for Kubernetes.
Reads the bundled experimental summaries under figure_sources/data/ (or SCADA_RUNS_DIR)
and outputs IEEE two-column-width vector PDFs with grayscale-safe
hatching/markers and >= 7.5pt print legibility.
"""
import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SOURCE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SOURCE_DIR)
FIG_DIR = os.path.join(BASE_DIR, "figures")
RUNS_DIR = os.environ.get("SCADA_RUNS_DIR", os.path.join(SOURCE_DIR, "data"))
os.makedirs(FIG_DIR, exist_ok=True)

plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "DejaVu Sans",
    "font.size": 8.0,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.6,
    "ytick.labelsize": 7.6,
    "legend.fontsize": 7.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "hatch.linewidth": 0.6,
})

C_BLUE   = "#2b6cb0"
C_GREEN  = "#2f855a"
C_ORANGE = "#dd6b20"
C_RED    = "#c53030"
C_PURPLE = "#6b46c1"
C_GRAY   = "#718096"
C_TEAL   = "#319795"


def save_fig(fig, stem):
    pdf = os.path.join(FIG_DIR, f"{stem}.pdf")
    fig.savefig(pdf, format="pdf", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"Saved {pdf}")


def plot_provisioning():
    """Domain Provisioning duration-scaled timeline (clean single-column figure)."""
    seq = json.load(open(os.path.join(RUNS_DIR, "evaluation/e1-sequence.json")))
    states = seq["states"]

    fig, ax = plt.subplots(figsize=(3.45, 2.05))

    labels = ["New Dedicated\n(Cold)", "Shared\nReuse", "Dedicated\nReuse"]
    keys = ["cold", "shared", "dedicated"]
    y = np.arange(len(keys))
    bar_h = 0.50

    cold = states["cold"]
    ax.barh(0, cold["domainCreationSeconds"], height=bar_h, color=C_PURPLE, hatch="///", edgecolor="#222222", lw=0.4, label="Domain Create")
    ax.barh(0, cold["serverLaunchSeconds"], left=cold["domainCreationSeconds"], height=bar_h, color=C_ORANGE, hatch="...", edgecolor="#222222", lw=0.4, label="Server Launch")
    l2 = cold["domainCreationSeconds"] + cold["serverLaunchSeconds"]
    ax.barh(0, cold["backendPreparationSeconds"], left=l2, height=bar_h, color=C_RED, hatch="\\\\\\", edgecolor="#222222", lw=0.4, label="Backend Prep")
    l3 = cold["domainSetupSeconds"]
    ax.barh(0, cold["controllerSchedulingSeconds"], left=l3, height=bar_h, color=C_BLUE, edgecolor="#222222", lw=0.4, label="Controller & Sched")
    ax.barh(0, cold["applicationStartupSeconds"], left=l3 + cold["controllerSchedulingSeconds"], height=bar_h, color=C_GREEN, hatch="xxx", edgecolor="#222222", lw=0.4, label="App Startup")
    ax.text(cold["totalSeconds"] + 0.45, 0, f"{cold['totalSeconds']:.2f} s", va="center", fontsize=7.2, fontweight="bold")

    for i, k in enumerate(["shared", "dedicated"], start=1):
        st = states[k]
        ax.barh(i, st["controllerSchedulingSeconds"], height=bar_h, color=C_BLUE, edgecolor="#222222", lw=0.4)
        ax.barh(i, st["applicationStartupSeconds"], left=st["controllerSchedulingSeconds"], height=bar_h, color=C_GREEN, hatch="xxx", edgecolor="#222222", lw=0.4)
        ax.text(st["totalSeconds"] + 0.45, i, f"{st['totalSeconds']:.3f} s", va="center", fontsize=7.2, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlabel("Median Elapsed Time (s)", fontsize=7.5)
    ax.set_xlim(0, 31.5)
    ax.set_title("Request-to-Ready Latency Breakdown", fontsize=8.0)
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=6.1, ncol=1)

    fig.tight_layout()
    save_fig(fig, "fig5_e1_provisioning")


def plot_read_overhead():
    """Native vs Kubernetes steady-state 4 KiB SCADA reads: clean Bandwidth + P99 Latency comparison."""
    comp = json.load(open(os.path.join(RUNS_DIR, "e1-io-extended-261123/comparison.json")))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.25))
    modes = ["Native\n(n=31)", "Kubernetes\n(n=31)"]
    x = np.arange(2)

    # Panel (a): Read Bandwidth (zero-based y-axis for honest visual parity)
    bw_med = [comp["native"]["logicalReadGBps"]["median"], comp["kubernetes"]["logicalReadGBps"]["median"]]
    bw_min = [comp["native"]["logicalReadGBps"]["minimum"], comp["kubernetes"]["logicalReadGBps"]["minimum"]]
    bw_max = [comp["native"]["logicalReadGBps"]["maximum"], comp["kubernetes"]["logicalReadGBps"]["maximum"]]
    ax1.bar(x[0], bw_med[0], width=0.42, color=C_BLUE, alpha=0.88, edgecolor="#222222", lw=0.6)
    ax1.bar(x[1], bw_med[1], width=0.42, color=C_ORANGE, hatch="///", alpha=0.88, edgecolor="#222222", lw=0.6)
    ax1.errorbar(x, bw_med,
                 yerr=[[m - lo for m, lo in zip(bw_med, bw_min)], [hi - m for m, hi in zip(bw_med, bw_max)]],
                 fmt="none", ecolor="#111111", capsize=4, lw=1.1)
    for i, m in enumerate(bw_med):
        ax1.text(i, bw_max[i] + 0.06, f"{m:.3f} GB/s", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(modes)
    ax1.set_ylim(0, 2.55)
    ax1.set_ylabel("Logical 4 KiB Read BW (GB/s)")
    ax1.set_title("(a) Steady-State Read Throughput (higher is better)")

    # Panel (b): Sampled GPU-side P99 Latency Upper Bound
    p99_med = [comp["native"]["p99MsUpperBound"]["median"], comp["kubernetes"]["p99MsUpperBound"]["median"]]
    p99_min = [comp["native"]["p99MsUpperBound"]["minimum"], comp["kubernetes"]["p99MsUpperBound"]["minimum"]]
    p99_max = [comp["native"]["p99MsUpperBound"]["maximum"], comp["kubernetes"]["p99MsUpperBound"]["maximum"]]
    ax2.bar(x[0], p99_med[0], width=0.42, color=C_BLUE, alpha=0.88, edgecolor="#222222", lw=0.6)
    ax2.bar(x[1], p99_med[1], width=0.42, color=C_ORANGE, hatch="///", alpha=0.88, edgecolor="#222222", lw=0.6)
    ax2.errorbar(x, p99_med,
                 yerr=[[m - lo for m, lo in zip(p99_med, p99_min)], [hi - m for m, hi in zip(p99_med, p99_max)]],
                 fmt="none", ecolor="#111111", capsize=4, lw=1.1)
    for i, m in enumerate(p99_med):
        ax2.text(i, p99_max[i] + 0.30, f"{m:.3f} ms", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(modes)
    ax2.set_ylim(0, 13.0)
    ax2.set_ylabel("Sampled portal.get() P99 (ms)")
    ax2.set_title("(b) Sampled P99 Latency Upper Bound (lower is better)")

    fig.tight_layout(w_pad=1.6)
    save_fig(fig, "fig6_e1_io")


def plot_scheduling_results():
    """Allocation Validity (16 layouts) & Fixed 32-Client BW/Hops (2-col)."""
    p1 = json.load(open(os.path.join(RUNS_DIR, "e2-phase1-validity-20261124-16layouts/summary.json")))
    p1_map = {r["policy"]: r for r in p1}
    hops = json.load(open(os.path.join(RUNS_DIR, "e2-socket-numa/aggregate-hops.json")))

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(7.1, 2.25),
                                        gridspec_kw={"width_ratios": [1.35, 1.0, 1.0]})

    pols = ["Independent\n(No Pair)", "Compat-Only\nDRA", "Ours\n(Locality)"]
    rates = [p1_map["independent"]["invalidPairRate"] * 100.0,
             p1_map["unprioritized"]["invalidPairRate"] * 100.0,
             p1_map["ordered"]["invalidPairRate"] * 100.0]
    counts = [p1_map["independent"]["invalidPairs"],
              p1_map["unprioritized"]["invalidPairs"],
              p1_map["ordered"]["invalidPairs"]]
    x1 = np.arange(3)
    hatches1 = ["///", "...", ""]
    cols1 = [C_RED, C_BLUE, C_GREEN]
    for i in range(3):
        ax1.bar(x1[i], rates[i], width=0.50, color=cols1[i], hatch=hatches1[i], edgecolor="#222222", lw=0.6)
        ax1.text(x1[i], rates[i] + 2.5, f"{rates[i]:.1f}%\n({counts[i]}/512)", ha="center", va="bottom", fontsize=7.1, fontweight="bold")
    ax1.set_xticks(x1)
    ax1.set_xticklabels(pols, fontsize=7.2)
    ax1.set_ylim(0, 68)
    ax1.set_ylabel("Invalid Pair Rate (%)")
    ax1.set_title("(a) Validity: 16 Layouts (n=512)")

    bw_vals = [hops["referenceBandwidthGBps"]["unprioritized"], hops["referenceBandwidthGBps"]["ordered"]]
    x2 = np.arange(2)
    ax2.bar(x2[0], bw_vals[0], width=0.46, color=C_BLUE, hatch="...", edgecolor="#222222", lw=0.6)
    ax2.bar(x2[1], bw_vals[1], width=0.46, color=C_GREEN, edgecolor="#222222", lw=0.6)
    for i, v in enumerate(bw_vals):
        ax2.text(i, v + 5, f"{v:.0f} GB/s", ha="center", va="bottom", fontsize=7.4, fontweight="bold")
    ax2.annotate("+92%", xy=(0.74, 190), xytext=(0.18, 152), ha="center", fontsize=7.6, fontweight="bold", color=C_GREEN,
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.2))
    ax2.set_xticks(x2)
    ax2.set_xticklabels(["Compat-Only", "Ours"], fontsize=7.3)
    ax2.set_ylim(0, 232)
    ax2.set_ylabel("Aggregate BW (GB/s)")
    ax2.set_title("(b) Aggregate BW (32 Clients)")

    hop_vals = [hops["policies"]["unprioritized"]["totalHops"], hops["policies"]["ordered"]["totalHops"]]
    ax3.bar(x2[0], hop_vals[0], width=0.46, color=C_BLUE, hatch="...", edgecolor="#222222", lw=0.6)
    ax3.bar(x2[1], hop_vals[1], width=0.46, color=C_GREEN, edgecolor="#222222", lw=0.6)
    for i, v in enumerate(hop_vals):
        ax3.text(i, v + 4, f"{v} hops", ha="center", va="bottom", fontsize=7.4, fontweight="bold")
    ax3.annotate("−60%", xy=(0.95, 86), xytext=(0.55, 134), ha="center", fontsize=7.6, fontweight="bold", color=C_GREEN,
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.1))
    ax3.set_xticks(x2)
    ax3.set_xticklabels(["Compat-Only", "Ours"], fontsize=7.3)
    ax3.set_ylim(0, 195)
    ax3.set_ylabel("Aggregate Route Hops")
    ax3.set_title("(c) Route Hops (32 Clients)")

    fig.tight_layout(w_pad=1.25)
    save_fig(fig, "fig7_e2_results")


def plot_isolation():
    """Multi-Tenant SCADA I/O Isolation (2-col)."""
    e3 = json.load(open(os.path.join(RUNS_DIR, "e3-selected/scada-noisy-neighbor-summary.json")))["rows"]
    b_counts = [1, 2, 4, 6]

    def extract(mode, field, fmin, fmax):
        med, lo, hi = [], [], []
        for b in b_counts:
            r = [x for x in e3 if x["mode"] == mode and x["bClients"] == b][0]
            med.append(r[field])
            lo.append(r[field] - r[fmin])
            hi.append(r[fmax] - r[field])
        return np.array(med), np.array([lo, hi])

    mig_ret, mig_ret_err = extract("mig", "A_retention_percent", "A_retention_min_percent", "A_retention_max_percent")
    mps_ret, mps_ret_err = extract("mps", "A_retention_percent", "A_retention_min_percent", "A_retention_max_percent")
    mig_p99, mig_p99_err = extract("mig", "A_p99_slowdown_ratio", "A_p99_slowdown_min", "A_p99_slowdown_max")
    mps_p99, mps_p99_err = extract("mps", "A_p99_slowdown_ratio", "A_p99_slowdown_min", "A_p99_slowdown_max")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.65))

    ax1.axhline(100.0, color="#888888", linestyle=":", lw=0.9)
    ax1.errorbar(b_counts, mig_ret, yerr=mig_ret_err, marker="o", markersize=5, capsize=3,
                 color=C_GREEN, lw=1.6, label="MIG-Backed Domains (2× 3g.40gb)")
    ax1.errorbar(b_counts, mps_ret, yerr=mps_ret_err, marker="s", markersize=5, capsize=3,
                 color=C_RED, linestyle="--", lw=1.6, label="Shared-MPS Domains (Full H100)")
    for b, vm, vp in zip(b_counts, mig_ret, mps_ret):
        ax1.annotate(f"{vm:.1f}%", (b, vm), textcoords="offset points", xytext=(0, 7),
                     ha="center", va="bottom", fontsize=7.1, color=C_GREEN, fontweight="bold")
        ax1.annotate(f"{vp:.1f}%", (b, vp), textcoords="offset points", xytext=(0, -11),
                     ha="center", va="top", fontsize=7.1, color=C_RED, fontweight="bold")
    ax1.set_xticks(b_counts)
    ax1.set_xlim(0.45, 6.55)
    ax1.set_xlabel("Tenant B Concurrent SCADA Readers")
    ax1.set_ylabel("Tenant A Throughput Retention (%)")
    ax1.set_ylim(72, 110)
    ax1.set_title("(a) Tenant A Throughput Retention (higher is better)")

    ax2.axhline(1.0, color="#888888", linestyle=":", lw=0.9)
    ax2.errorbar(b_counts, mig_p99, yerr=mig_p99_err, marker="o", markersize=5, capsize=3,
                 color=C_GREEN, lw=1.6, label="MIG-Backed Domains")
    ax2.errorbar(b_counts, mps_p99, yerr=mps_p99_err, marker="s", markersize=5, capsize=3,
                 color=C_RED, linestyle="--", lw=1.6, label="Shared-MPS Domains")
    for b, vm, vp in zip(b_counts, mig_p99, mps_p99):
        ax2.annotate(f"{vm:.2f}×", (b, vm), textcoords="offset points", xytext=(0, -11),
                     ha="center", va="top", fontsize=7.1, color=C_GREEN, fontweight="bold")
        ax2.annotate(f"{vp:.2f}×", (b, vp), textcoords="offset points", xytext=(0, 7),
                     ha="center", va="bottom", fontsize=7.1, color=C_RED, fontweight="bold")
    ax2.set_xticks(b_counts)
    ax2.set_xlim(0.45, 6.55)
    ax2.set_xlabel("Tenant B Concurrent SCADA Readers")
    ax2.set_ylabel("Tenant A P99 Slowdown (T2 / T1)")
    ax2.set_ylim(0.88, 1.50)
    ax2.set_title("(b) Tenant A P99 Slowdown (lower is better)")
    # Keep the legend outside both data panels so it cannot cover annotations.
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.03),
               ncol=2, frameon=True, framealpha=0.95, fontsize=7.0)

    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=1.5)
    save_fig(fig, "fig8_e3_isolation")


def plot_index_reuse():
    """Named Slab SIFT10M stacked phase-time breakdown (intuitive 'Write Index to SCADA' label)."""
    e4 = json.load(open(os.path.join(RUNS_DIR, "evaluation/e4-summary.json")))
    gmap = {(g["strategy"], g["mode"]): g for g in e4["groups"]}

    roles = [
        ("Initial Writer", ("reuse", "build")),
        ("Subsequent Pod\n(Rebuild)", ("rebuild", "build")),
        ("Subsequent Pod\n(Reopen)", ("reuse", "open")),
    ]

    const = [gmap[k]["constructionSeconds"]["median"] for _, k in roles]
    open_c = [gmap[k]["openCacheSeconds"]["median"] for _, k in roles]
    stage = [gmap[k]["stagingIncludingSyncSeconds"]["median"] for _, k in roles]
    query = [gmap[k]["queryBatchSeconds"]["median"] for _, k in roles]
    other = [gmap[k]["otherQueryProcessSeconds"]["median"] for _, k in roles]
    totals = [gmap[k]["completedWorkSeconds"]["median"] for _, k in roles]

    x = np.arange(len(roles))
    w = 0.48

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.65), gridspec_kw={"width_ratios": [1.15, 1.25]})

    h1 = ax1.bar(x, const, width=w, color=C_RED, hatch="\\\\\\", edgecolor="#222222", lw=0.5, label="DiskANN Build")
    b1 = np.array(const)
    h2 = ax1.bar(x, open_c, width=w, bottom=b1, color=C_BLUE, edgecolor="#222222", lw=0.5, label="SCADA Open/Cache")
    b2 = b1 + np.array(open_c)
    h3 = ax1.bar(x, stage, width=w, bottom=b2, color=C_ORANGE, hatch="...", edgecolor="#222222", lw=0.5, label="Write Index to SCADA")
    b3 = b2 + np.array(stage)
    h4 = ax1.bar(x, query, width=w, bottom=b3, color=C_GREEN, hatch="xxx", edgecolor="#222222", lw=0.5, label="Query Batch (256q)")
    b4 = b3 + np.array(query)
    h5 = ax1.bar(x, other, width=w, bottom=b4, color=C_GRAY, hatch="///", edgecolor="#222222", lw=0.5, label="Other Process")

    for i, tot in enumerate(totals):
        ax1.text(i, b4[i] + other[i] + 8, f"{tot:.2f} s", ha="center", va="bottom", fontsize=7.4, fontweight="bold")
    ax1.annotate("≈134× lower\ncompleted work", xy=(2.0, 26), xytext=(2.0, 145), ha="center",
                 fontsize=7.3, fontweight="bold", color=C_GREEN,
                 arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.2))
    ax1.set_xticks(x)
    ax1.set_xticklabels([r[0] for r in roles], fontsize=7.2)
    ax1.set_xlim(-0.5, 2.55)
    ax1.set_ylim(0, 385)
    ax1.set_ylabel("Median Phase Duration (s)")
    ax1.set_title("(a) Full Scale (Construction Dominates)")

    ax2.bar(x, open_c, width=w, color=C_BLUE, edgecolor="#222222", lw=0.5)
    zb1 = np.array(open_c)
    ax2.bar(x, stage, width=w, bottom=zb1, color=C_ORANGE, hatch="...", edgecolor="#222222", lw=0.5)
    zb2 = zb1 + np.array(stage)
    ax2.bar(x, query, width=w, bottom=zb2, color=C_GREEN, hatch="xxx", edgecolor="#222222", lw=0.5)
    zb3 = zb2 + np.array(query)
    ax2.bar(x, other, width=w, bottom=zb3, color=C_GRAY, hatch="///", edgecolor="#222222", lw=0.5)

    for i in range(3):
        s_non = open_c[i] + stage[i] + query[i] + other[i]
        q_ms = query[i] * 1000.0
        ax2.text(i, s_non + 0.16, f"{s_non:.2f} s\n(Query: {q_ms:.1f} ms)", ha="center", va="bottom", fontsize=6.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels([r[0] for r in roles], fontsize=7.2)
    ax2.set_xlim(-0.5, 2.55)
    ax2.set_ylim(0, 6.9)
    ax2.set_ylabel("Non-Construction Time (s)")
    ax2.set_title("(b) Zoomed Non-Construction Phases")

    fig.legend([h1, h2, h3, h4, h5],
               ["DiskANN Build", "SCADA Open/Cache", "Write Index to SCADA", "Query Batch (256q)", "Other Process"],
               loc="upper center", bbox_to_anchor=(0.5, 1.04), ncol=5, frameon=True, framealpha=0.95, fontsize=6.7)

    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=1.3)
    save_fig(fig, "fig9_e4_reuse")


if __name__ == "__main__":
    plot_provisioning()
    plot_read_overhead()
    plot_scheduling_results()
    plot_isolation()
    plot_index_reuse()
    print("All 5 reproducible experimental plots regenerated cleanly.")
