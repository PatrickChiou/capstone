"""Figure for the final report: cross-frame coherence, real data vs simulation.
Reads results from processing/sar_comparison_20261018/ablation/{twinfocus/res_cl, other_factors/e4_*}.
    RADAR_DATA=/path/to/radar_data python3 scripts/make_final_figures.py
"""
import glob, json, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
RD = os.environ.get("RADAR_DATA", os.path.join(os.path.dirname(__file__), "..", ".."))
AB = os.path.join(RD, "processing/sar_comparison_20261018/ablation")
OUT = os.path.join(os.path.dirname(__file__), "..", "figures")
CL = [json.load(open(f)) for f in glob.glob(f"{AB}/twinfocus/res_cl/*.json")]
E4 = [json.load(open(f)) for f in glob.glob(f"{AB}/other_factors/e4_*.json")]
def sim(sc, L): return float(np.median([r[f"ratio_L{L}"] for r in E4 if r["scenario"] == sc]))
plt.rcParams.update({"font.size": 7, "font.family": "serif", "axes.linewidth": .6})
fig, ax = plt.subplots(1, 2, figsize=(3.5, 1.85), gridspec_kw=dict(width_ratios=[1, 1.25]))
Lr = [2, 3, 5, 10, 20]
ax[0].plot(Lr, [np.median([c[f"L{L}"]["sharp_ratio_real_over_random"] for c in CL]) for L in Lr], "ko-", ms=3, lw=1.2, label="measured")
for sc, st, lab in (("perfect", "s--", "sim., exact pose"), ("noise_1", "^:", "sim., 1 mm error"), ("noise_2", "v-.", "sim., 2 mm error")):
    ax[0].plot([2, 5, 20], [sim(sc, L) for L in (2, 5, 20)], st, color="0.45", ms=3, lw=.9, label=lab)
ax[0].axhline(1, color="0.7", lw=.5); ax[0].set_xscale("log"); ax[0].set_xticks(Lr); ax[0].set_xticklabels(Lr); ax[0].minorticks_off()
ax[0].set_xlabel("frames combined"); ax[0].set_ylabel("real / random sharpness"); ax[0].legend(fontsize=5.2, frameon=False, loc="upper left")
ax[0].set_title("(a)", fontsize=7, loc="left")
sc = ["perfect", "height", "extended", "physical", "noise_0.5", "noise_1", "noise_2", "noise_4"]
lab = ["exact", "off-plane", "extended", "both", "0.5 mm", "1 mm", "2 mm", "4 mm"]
v = [sim(s, 20) for s in sc]; x = np.arange(len(sc))
ax[1].bar(x, v, color=["0.75"] * 4 + ["0.3"] * 4, width=.7)
ax[1].axhline(np.median([c["L20"]["sharp_ratio_real_over_random"] for c in CL]), color="k", ls="--", lw=.8, label="measured")
ax[1].set_xticks(x); ax[1].set_xticklabels(lab, fontsize=5.5, rotation=40, ha="right"); ax[1].set_ylabel("ratio, 20 frames"); ax[1].legend(fontsize=5.5, frameon=False)
ax[1].set_title("(b)", fontsize=7, loc="left")
plt.tight_layout(pad=.3); plt.savefig(os.path.join(OUT, "fig_crossframe.pdf")); print("ok", v)

# ---- fitted vs held-out blocks for the cross-frame corrections (twinfocus/res_dt) ----
R = [json.load(open(f)) for f in glob.glob(f"{AB}/twinfocus/res_dt/*.json")]
Rg = [r for r in R if r["gt_area_held"] > .005]
M = [("incoherent", "Stitch\n(no phase)"), ("hw_clock", "Original\n(HW clock)"), ("random_phase", "Random\nphase"),
     ("theta_AF_hw", "Sharpness\nautofocus"), ("dt_search_sharp_lam1.0", "Time offset\n+ Tikhonov"),
     ("dt_search_selfref_lam0.1", "Time offset\nself-ref."), ("control_search_on_scrambled", "Control:\nscrambled")]
fig, ax = plt.subplots(1, 2, figsize=(7.1, 1.9))
x = np.arange(len(M))
for j, (k, t) in enumerate((("sharp", "Sharpness $S$"), ("enrich", "Enrichment"))):
    RR = R if k == "sharp" else Rg
    f = [np.nanmedian([r["metrics"][m][f"fit_{k}"] for r in RR]) for m, _ in M]
    h = [np.nanmedian([r["metrics"][m][f"held_{k}"] for r in RR]) for m, _ in M]
    ax[j].bar(x - .2, f, .4, color="0.65", label="fitted blocks"); ax[j].bar(x + .2, h, .4, color="0.15", label="held-out blocks")
    ax[j].set_xticks(x); ax[j].set_xticklabels([l for _, l in M], fontsize=5.5); ax[j].set_ylabel(t)
    ax[j].set_title("(a)" if j == 0 else "(b)", fontsize=7, loc="left")
ax[0].legend(fontsize=6, frameon=False); ax[1].set_ylim(0, 2.6)
plt.tight_layout(pad=.3); plt.savefig(os.path.join(OUT, "fig_fit_heldout.pdf")); print("ok fit/heldout")
