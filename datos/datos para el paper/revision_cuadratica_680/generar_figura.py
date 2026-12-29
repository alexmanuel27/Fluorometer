"""Reproduce Daniela's forward calibration and validate its inverse by held-out level."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.stats import t

OUT = Path(__file__).resolve().parent
MEANS = OUT.parent / "resultados" / "medias.csv"
INK, TEAL, CORAL, GRAY = "#264653", "#2A9D8F", "#E76F51", "#6C757D"


def design(c):
    return np.column_stack((np.ones_like(c), c, c**2))


def fit(c, signal):
    return np.linalg.lstsq(design(c), signal, rcond=None)[0]


def predict_held_out(c, signal):
    predictions = []
    for i, observed in enumerate(signal):
        train = np.arange(len(c)) != i
        intercept, slope, quadratic = fit(c[train], signal[train])
        # Each fitted response increases across the entire calibration range.
        assert np.all(slope + 2 * quadratic * c[[0, -1]] > 0)
        roots = np.roots([quadratic, slope, intercept - observed])
        rising = [r.real for r in roots if np.isreal(r) and slope + 2 * quadratic * r.real > 0]
        if len(rising) != 1:
            raise ValueError(f"No unique solution on the increasing branch at {c[i]}")
        predictions.append(rising[0])
    return np.array(predictions)


def main():
    with MEANS.open(encoding="utf-8-sig") as src:
        rows = [r for r in csv.DictReader(src) if r["nm"] == "680"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                         "axes.spines.right": False, "axes.spines.top": False,
                         "axes.edgecolor": GRAY, "pdf.fonttype": 42})
    fig, axes = plt.subplots(3, 2, figsize=(9.3, 9.0), sharex=True, sharey="row",
                             gridspec_kw={"height_ratios": [1.32, .76, 1.15]})
    fig.subplots_adjust(left=.113, right=.985, bottom=.08, top=.855, hspace=.36, wspace=.16)
    fig.suptitle("Chlorophyll a calibration at 680 nm", x=.113, y=.987,
                 ha="left", fontsize=18, fontweight="bold", color=INK)
    handles = [
        Line2D([], [], marker="o", markerfacecolor="white", markeredgecolor=GRAY, ls="", label="Session blank"),
        Line2D([], [], marker="o", ms=5, color=INK, ls="", label="Extract mean ± SD"),
        Line2D([], [], color=INK, label="Quadratic fit"),
        plt.Rectangle((0, 0), 1, 1, facecolor=GRAY, alpha=.2, edgecolor="none", label="95% CI of mean response")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.106,.952),
               ncol=4, frameon=False, handlelength=1.6, columnspacing=1.7)
    for col, (angle, color, marker) in enumerate([("90°", TEAL, "o"), ("180°", CORAL, "^")]):
        subset = sorted((r for r in rows if r["geometria"] == angle), key=lambda r:int(r["muestra"]))
        c, signal, sd = np.array([[float(r[key]) for key in
                                  ("concentracion_ug_mL", "delta_I", "DE_3_adquisiciones")]
                                 for r in subset]).T
        assert np.allclose(c, np.arange(21)*.15) and abs(signal[0]) < 1e-8
        blank_sd = sd[0]
        c, signal, sd = c[1:], signal[1:], sd[1:]
        beta = fit(c, signal)
        residual = signal - design(c) @ beta
        grid = np.linspace(c.min(), c.max(), 250)
        curve = design(grid) @ beta
        dof = len(c) - len(beta)
        cov = np.linalg.inv(design(c).T @ design(c)) * (residual @ residual) / dof
        ci = t.ppf(.975, dof) * np.sqrt(np.einsum("ij,jk,ik->i", design(grid), cov, design(grid)))
        prediction = predict_held_out(c, signal)
        rmse = np.sqrt(np.mean((prediction - c)**2))
        response_ax, residual_ax, prediction_ax = axes[:, col]
        response_ax.set_title(f"{'AB'[col]}   {angle}   |   Signal response", loc="left", color=INK, fontweight="bold")
        response_ax.fill_between(grid, curve-ci, curve+ci, color=color, alpha=.20, lw=0)
        response_ax.plot(grid, curve, color=color, lw=1.9)
        response_ax.errorbar(c, signal, yerr=sd, color=color, fmt=marker, ms=4.2, capsize=2, lw=.9)
        response_ax.errorbar(0, 0, yerr=blank_sd, color=GRAY, fmt="o", mfc="white", ms=4.8, capsize=2)
        response_ax.set_ylim(-7, 145)
        residual_ax.set_title(f"{'CD'[col]}   Signal residuals", loc="left", color=INK, fontweight="bold")
        residual_ax.axhline(0, color=GRAY, lw=1)
        residual_ax.errorbar(c, residual, yerr=sd, fmt=marker, color=color, ms=4.2, capsize=2, lw=.9)
        max_res = max(abs(residual)+sd)
        assert max_res < 7
        residual_ax.set_ylim(-7,7)
        prediction_ax.set_title(f"{'EF'[col]}   Held-out concentration", loc="left", color=INK, fontweight="bold")
        prediction_ax.plot([0,3.1], [0,3.1], color=GRAY, ls="--", lw=1.1)
        prediction_ax.scatter(c,prediction, marker=marker, color=color, s=22, zorder=3)
        prediction_ax.text(.035,.91,f"RMSE = {rmse:.3f} µg/mL", transform=prediction_ax.transAxes, color=INK)
        prediction_ax.set_ylim(-.12,3.16)
        prediction_ax.set_xlabel("Reference chlorophyll a (µg/mL)")
        for ax in axes[:,col]:
            ax.set_xlim(-.09,3.10)
            ax.set_axisbelow(True)
            ax.grid(axis="y", alpha=.13, color=GRAY)
        print(angle, "intercept, slope, quadratic:", beta, "slope at first level:",beta[1]+.3*beta[2],
              "RMSE:",rmse,"residual range:",(min(residual),max(residual)),
              "first prediction:",prediction[0],"last prediction:",prediction[-1])
    axes[0,0].set_ylabel("Signal − session blank (a.u.)")
    axes[1,0].set_ylabel("Observed − fitted (a.u.)")
    axes[2,0].set_ylabel("Predicted concentration (µg/mL)")
    for extension in ["png","pdf"]:
        fig.savefig(OUT / f"calibracion_680_daniela.{extension}", dpi=260, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
