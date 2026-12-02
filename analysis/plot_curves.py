"""Genera las figuras de las curvas de few-shot (3 modelos, 3 métricas).

Lee los `summary.csv` de `outputs_curves/<modelo>/*_fs<n>/` y produce una
figura de tres paneles (juez 1, juez 2 y BERT-F1) en `figs/`.

Uso (desde la raíz del repo):
    python analysis/plot_curves.py
"""

from pathlib import Path
import glob

import matplotlib.pyplot as plt
import pandas as pd

from plot_experiments import MODELS as _MODELS

# (directorio, etiqueta, color, marcador): los modelos de `plot_experiments`
# con un marcador por curva.
MODELS = [model + (marker,) for model, marker in zip(_MODELS, ("o", "s", "^"))]
NS = [1, 3, 5, 10]
PANELS = [
    ("judge_promedio", "Judge 1 — quality score"),
    ("judge2_gen_rate", "Judge 2 — preference rate"),
    ("BERT-F1", "BERT-F1"),
]


def load(model: str, n: int) -> pd.Series:
    files = glob.glob(f"outputs_curves/{model}/*_fs{n}/summary.csv")
    if not files:
        raise FileNotFoundError(f"No se encontró la curva {model} para n={n}")
    return pd.read_csv(files[0]).iloc[0]


def main() -> None:
    Path("figs").mkdir(exist_ok=True)
    data = {model: {n: load(model, n) for n in NS} for model, _, _, _ in MODELS}

    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6))
    for ax, (metric, title) in zip(axes, PANELS):
        for model, label, color, marker in MODELS:
            values = [data[model][n][metric] for n in NS]
            ax.plot(
                NS, values, marker=marker, color=color, label=label,
                linewidth=2, markersize=6,
            )
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("Number of in-context examples (n)")
        ax.set_ylabel("Metric value")
        ax.set_xticks(NS)
        ax.grid(True, alpha=0.3)
        ax.tick_params(labelsize=9)

    axes[0].legend(fontsize=9, frameon=False)
    fig.tight_layout()

    png = "figs/curvas_fewshot.png"
    fig.savefig(png, dpi=300, bbox_inches="tight")
    print(f"guardado: {png}")


if __name__ == "__main__":
    main()
