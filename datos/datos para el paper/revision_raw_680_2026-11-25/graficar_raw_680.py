"""Grafica las 20 muestras originales a 680 nm, sin leer blancos ni oscuros.

Lee mean_intensity de las tres adquisiciones de cada muestra en dataCruda.zip
y las concentraciones de reCalibration_20samples.xlsx. No corrige, normaliza,
filtra ni ajusta los valores. La media y DE resumen las tres adquisiciones.
"""
from pathlib import Path
import csv
import io
import xml.etree.ElementTree as ET
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np


OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
GEOMETRIAS = [("90°", "#264653", "o"), ("180°", "#E76F51", "s")]


def main():
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(ROOT / "reCalibration_20samples.xlsx") as z:
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    cells = {c.get("r"): c.find("s:v", ns).text
             for c in sheet.findall(".//s:c", ns)
             if c.find("s:v", ns) is not None}
    ids = [int(cells[f"A{r}"]) for r in range(3, 23)]
    c = np.array([float(cells[f"D{r}"]) for r in range(3, 23)])
    assert ids == list(range(1, 21))
    assert np.allclose(c, np.arange(1, 21) * .15)

    intensidades = {}
    with zipfile.ZipFile(ROOT / "dataCruda.zip") as z:
        for g, _, _ in GEOMETRIAS:
            values = []
            for i in ids:
                adquisiciones = []
                for r in range(1, 4):
                    name = f"dataCruda/{g}/sample{i:02}_{r}-spectrum.csv"
                    rows = list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))))
                    canal = [row for row in rows if float(row["wavelength_nm"]) == 680]
                    assert len(canal) == 1 and int(canal[0]["n"]) == 10, name
                    adquisiciones.append(float(canal[0]["mean_intensity"]))
                values.append(adquisiciones)
            intensidades[g] = np.array(values)
            assert intensidades[g].shape == (20, 3)
            assert np.isfinite(intensidades[g]).all()

    records = []
    for k, i in enumerate(ids):
        row = {"muestra": f"sample{i:02}", "concentracion_referencia_ug_mL": c[k]}
        for g, _, _ in GEOMETRIAS:
            a = intensidades[g][k]
            row.update({f"I680_raw_{g}_adquisicion_{r}": a[r-1] for r in range(1, 4)})
            row[f"I680_raw_{g}_media"] = a.mean()
            row[f"I680_raw_{g}_DE"] = a.std(ddof=1)
        records.append(row)
    csv_path = OUT / "20_muestras_raw_680.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    # Verifica que el archivo entregado conserve las 120 intensidades originales.
    with csv_path.open(encoding="utf-8-sig") as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == 20
    for g, _, _ in GEOMETRIAS:
        restored = np.array([[float(row[f"I680_raw_{g}_adquisicion_{r}"])
                              for r in range(1, 4)] for row in saved])
        assert np.array_equal(restored, intensidades[g])

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "svg.fonttype": "none", "figure.facecolor": "white"})
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.4), sharex=True, sharey=True)
    for ax, (g, color, marker) in zip(axes, GEOMETRIAS):
        raw = intensidades[g]
        ax.scatter(np.repeat(c, 3), raw.ravel(), s=22, marker="o",
                   facecolors="none", edgecolors="#6C757D", linewidths=.8,
                   label="Adquisiciones originales", zorder=2)
        ax.errorbar(c, raw.mean(axis=1), yerr=raw.std(axis=1, ddof=1),
                    fmt=marker, color=color, markersize=5.5, elinewidth=1.2,
                    capsize=3, label="Media ± DE (3 adquisiciones)", zorder=3)
        ax.set(title=f"Configuración {g}", xlim=(0, 3.1), ylim=(0, 140),
               xlabel="Concentración de referencia (µg/mL)")
        ax.xaxis.set_major_locator(MultipleLocator(.5))
        ax.yaxis.set_major_locator(MultipleLocator(20))
        ax.tick_params(axis="y", labelleft=True)
        ax.grid(alpha=.18, color="#6C757D")
        ax.legend(loc="upper left", frameon=False, fontsize=9)
    axes[0].set_ylabel("Intensidad original a 680 nm (u. a.)")
    fig.suptitle("Extracto · 20 muestras · Intensidad raw a 680 nm", fontsize=15, y=.98)
    fig.text(.5, .025, "Sin corrección de blanco, oscuro o fondo · Sin normalización ni ajuste de curva",
             ha="center", fontsize=10, color="#264653")
    fig.tight_layout(rect=(0, .065, 1, .94), w_pad=2)
    for ext in ("png", "svg"):
        fig.savefig(OUT / f"20_muestras_raw_680_90_y_180.{ext}", dpi=240,
                    facecolor="white", bbox_inches="tight")
    plt.close(fig)
    for g, _, _ in GEOMETRIAS:
        means = intensidades[g].mean(axis=1)
        print(f"{g}: 20 muestras, 60 adquisiciones; primera={means[0]:.6f}; última={means[-1]:.6f}")
    print(f"Figura y tabla guardadas en {OUT}")


if __name__ == "__main__":
    main()
