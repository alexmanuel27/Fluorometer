"""Calibración de extractos a 680 nm. Requiere numpy, scipy y matplotlib.

Colocar este archivo junto a la carpeta dataCruda y ejecutar:
    python calibracion_daniela_corregida.py
Para indicar otra ruta (la carpeta que contiene 90° y 180°):
    python calibracion_daniela_corregida.py --datos "D:/ruta/dataCruda"
Para un extracto nuevo, usar las medias crudas de muestra y blanco de su sesión:
    python calibracion_daniela_corregida.py --intensidad-90 80 --blanco-90 0.88

Las dos figuras se guardan en resultados_calibracion_680. Los patrones sample01
a sample20 corresponden, en orden, a 0.15, 0.30, ..., 3.00 µg/mL.
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t


CONCENTRACIONES = np.arange(1, 21) * 0.15
ESTILOS = {"90°": ("#2A9D8F", "o"), "180°": ("#E76F51", "^")}
TINTA, GRIS = "#264653", "#6C757D"


def leer_csv(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def cargar_mediciones(carpeta):
    blancos = []
    for i in range(1, 4):
        ruta = carpeta / f"blank{i}.csv"
        lecturas = [float(f["680_nm"]) for f in leer_csv(ruta) if f["reading"].isdigit()]
        if len(lecturas) != 10 or not np.isfinite(lecturas).all():
            raise ValueError(f"{ruta}: se esperaban diez lecturas válidas de blanco a 680 nm.")
        blancos.append(np.mean(lecturas))

    muestras = []
    for i in range(1, len(CONCENTRACIONES) + 1):
        replicas = []
        for j in range(1, 4):
            ruta = carpeta / f"sample{i:02}_{j}-spectrum.csv"
            filas = [f for f in leer_csv(ruta) if float(f["wavelength_nm"]) == 680]
            if len(filas) != 1 or int(filas[0]["n"]) != 10:
                raise ValueError(f"{ruta}: se esperaba la media de diez lecturas a 680 nm.")
            replicas.append(float(filas[0]["mean_intensity"]))
        muestras.append(replicas)
    if not np.isfinite(muestras).all():
        raise ValueError(f"{carpeta}: hay intensidades de muestra no finitas.")
    blanco = np.mean(blancos)
    return blanco, np.std(blancos, ddof=1), np.mean(muestras, axis=1) - blanco, np.std(muestras, axis=1, ddof=1)


def ajustar(concentraciones, senal):
    # Orden de coeficientes: a, b, d; señal corregida = a*C² + b*C + d.
    coef = np.polyfit(concentraciones, senal, 2)
    extremos = CONCENTRACIONES[[0, -1]]
    if np.any(np.polyval(np.polyder(coef), extremos) <= 0):
        raise ValueError("La curva no es creciente en todo el rango de calibración.")
    return coef


def invertir(coef, senal):
    """Resuelve a*C² + b*C + d = señal en la rama creciente, sin recortar el resultado."""
    a, b, d = coef
    raices = np.roots([a, b, d - senal])
    crecientes = [r.real for r in raices if np.isreal(r) and 2*a*r.real + b > 0]
    if len(crecientes) != 1:
        raise ValueError(f"La señal corregida {senal:g} no tiene una solución real en la rama creciente.")
    return crecientes[0]


def analizar(concentraciones, senal):
    coef = ajustar(concentraciones, senal)
    residuos = senal - np.polyval(coef, concentraciones)
    # La media de las tres réplicas se retira completa en cada iteración.
    predicciones = np.empty_like(concentraciones)
    for i in range(len(concentraciones)):
        entrenamiento = np.arange(len(concentraciones)) != i
        parcial = ajustar(concentraciones[entrenamiento], senal[entrenamiento])
        predicciones[i] = invertir(parcial, senal[i])
    rmse = np.sqrt(np.mean((predicciones - concentraciones)**2))
    return coef, residuos, predicciones, rmse


def graficar_curva(ax, concentraciones, senal, sd, sd_blanco, coef, residuos, color, marca):
    puntos = np.linspace(concentraciones.min(), concentraciones.max(), 200)
    valores = np.polyval(coef, puntos)
    diseno = np.vander(concentraciones, 3)
    grilla = np.vander(puntos, 3)
    gl = len(concentraciones) - 3
    cov = np.linalg.inv(diseno.T @ diseno) * (residuos @ residuos / gl)
    ancho = t.ppf(.975, gl) * np.sqrt(np.sum((grilla @ cov) * grilla, axis=1))
    pendiente = np.polyval(np.polyder(coef), concentraciones.min())
    ax.errorbar(concentraciones, senal, yerr=sd, fmt=marca, color=color, ms=4, capsize=2,
                label="Extract mean ± SD (3 acquisitions)")
    ax.errorbar(0, 0, yerr=sd_blanco, fmt="o", mfc="white", color=GRIS, ms=4, capsize=2,
                label="Session blank (excluded from fit)")
    ax.plot(puntos, valores, color=color, label=f"Quadratic fit · slope at 0.15 µg/mL = {pendiente:.2f} a.u./(µg/mL)")
    ax.fill_between(puntos, valores-ancho, valores+ancho, color=color, alpha=.2, label="95% CI for mean response")
    ax.legend(fontsize=8, loc="upper left")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--datos", type=Path, help="Carpeta dataCruda descomprimida")
    parser.add_argument("--salida", type=Path, default=Path("resultados_calibracion_680"))
    parser.add_argument("--intensidad-90", type=float, help="Media cruda de una muestra nueva, 90°/680 nm")
    parser.add_argument("--blanco-90", type=float, help="Media cruda del blanco de la misma sesión, 90°/680 nm")
    args = parser.parse_args()
    if (args.intensidad_90 is None) != (args.blanco_90 is None):
        parser.error("Para predecir se necesitan --intensidad-90 y --blanco-90 juntos.")
    if args.intensidad_90 is not None and not np.isfinite([args.intensidad_90, args.blanco_90]).all():
        parser.error("La muestra y su blanco deben ser valores finitos.")
    base = Path(__file__).resolve().parent
    datos = args.datos
    if datos is None:
        datos = next((p / "dataCruda" for p in (base, base.parent, Path.cwd()) if (p / "dataCruda").is_dir()), None)
    if datos is None or not datos.is_dir():
        parser.error("Indica con --datos la carpeta dataCruda que contiene 90° y 180°.")

    fig1, ejes = plt.subplots(2, 2, figsize=(13, 8), sharex=True, sharey="row",
                              gridspec_kw={"height_ratios": [2, 1]}, layout="constrained")
    fig2, paridad = plt.subplots(1, 2, figsize=(10, 5), sharex=True, sharey=True, layout="constrained")
    c = CONCENTRACIONES
    for columna, (angulo, (color, marca)) in enumerate(ESTILOS.items()):
        blanco, sd_blanco, senal, sd = cargar_mediciones(datos / angulo)
        coef, residuos, pred, rmse = analizar(c, senal)
        uso = "selected for prediction" if angulo == "90°" else "comparison"
        print(f"{angulo} | blanco = {blanco:.6f} a.u. | S = {coef[0]:.8f} C² + {coef[1]:.8f} C + {coef[2]:.8f}"
              f" | RMSE por nivel excluido = {rmse:.4f} µg/mL")
        curva, res = ejes[:, columna]
        curva.set_title(f"{angulo} · 680 nm")
        graficar_curva(curva, c, senal, sd, sd_blanco, coef, residuos, color, marca)
        res.axhline(0, color=GRIS, lw=1)
        res.errorbar(c, residuos, yerr=sd, fmt=marca, ms=4, capsize=2, color=color)
        res.set_xlabel("Reference chlorophyll a (µg/mL)")
        ax = paridad[columna]
        ax.plot([0,3.05], [0,3.05], "--", color=GRIS, lw=1)
        ax.scatter(c, pred, marker=marca, color=color, s=22)
        ax.set(title=f"{angulo} · {uso}", xlabel="Reference chlorophyll a (µg/mL)", aspect="equal")
        ax.text(.04,.94,f"Leave-one-level-out RMSE = {rmse:.4f} µg/mL", transform=ax.transAxes, color=TINTA)
        if angulo == "90°" and args.intensidad_90 is not None:
            neta = args.intensidad_90 - args.blanco_90
            if np.polyval(coef, c[0]) <= neta <= np.polyval(coef, c[-1]):
                print(f"Muestra nueva, 90°/680 nm: {invertir(coef, neta):.4f} µg/mL.")
            else:
                print("Muestra nueva fuera del rango de la curva (0.15–3.00 µg/mL).")

    ejes[0,0].set_ylabel("Signal − session blank (a.u.)")
    ejes[1,0].set_ylabel("Observed − fitted signal (a.u.)")
    paridad[0].set_ylabel("Held-out concentration (µg/mL)")
    args.salida.mkdir(parents=True, exist_ok=True)
    for fig, nombre in [(fig1, "Fig1_Calibration_Residuals"), (fig2, "Fig2_Parity_Held_Out")]:
        ruta = args.salida / f"{nombre}.png"
        fig.savefig(ruta, dpi=300)
        plt.close(fig)
        print(f"Figura guardada en {ruta}")


if __name__ == "__main__":
    main()
