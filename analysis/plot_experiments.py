"""Genera las figuras del cruce de experimentos (mapas de calor y barras).

Salidas en `figs/`:
- heatmap_judge.png / heatmap_bert.png: 3 paneles (un modelo cada uno),
  filas = experimentos, columnas = técnicas.
- modelos_mejor_juez.png: mejor `judge_promedio` por experimento y modelo.
- exp_<experimento>.png: barras por técnica y modelo.

Uso (desde la raíz del repo):
    python analysis/plot_experiments.py
"""

from pathlib import Path
import glob
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

MODELS = [
    ("Llama-3.2-3B-Instruct", "Llama 3.2 3B", "#0072B2"),
    ("Ministral-3-8B-Instruct-2512-BF16", "Ministral 8B", "#E69F00"),
    ("gemma-4-12B-it", "Gemma 12B", "#009E73"),
]
# (etiqueta, use_extra_info, cn_strategy)
CONFIGS = [
    ("all", "all", ""),
    ("collective", "collective", ""),
    ("premises", "premises", ""),
    ("no-info", "", ""),
    ("a", "", "a"),
    ("a_no_info", "", "a_no_info"),
    ("b", "", "b"),
    ("b_no_info", "", "b_no_info"),
    ("c", "", "c"),
    ("c_no_info", "", "c_no_info"),
]
TECHS = ["care", "few_shot", "one_shot", "super_prompt", "system_message", "tam", "zero_shot"]

DISPLAY = {
    "all": "all",
    "collective": "collective",
    "premises": "premises",
    "no-info": "no-info",
    "a": "counter-narrative A",
    "a_no_info": "counter-narrative A\n(no-info)",
    "b": "counter-narrative B",
    "b_no_info": "counter-narrative B\n(no-info)",
    "c": "counter-narrative C",
    "c_no_info": "counter-narrative C\n(no-info)",
}


def find_run(model: str, use_info: str, cn: str) -> str:
    """Directorio de la corrida de `model` con esa configuración (según su config.json)."""
    for d in glob.glob(f"outputs/{model}/*/"):
        with open(d + "config.json", encoding="utf-8") as f:
            cfg = json.load(f)
        if cfg.get("use_extra_info", "") == use_info and cfg.get("cn_strategy", "") == cn:
            return d
    raise FileNotFoundError(f"No se encontró {model} ({use_info!r}, {cn!r})")


def load(model: str, use_info: str, cn: str) -> pd.DataFrame:
    """`summary.csv` de la corrida, indexado por técnica."""
    return pd.read_csv(find_run(model, use_info, cn) + "summary.csv").set_index("prompt_type")


def heatmap(metric: str, fname: str, suptitle: str) -> None:
    matrices = {}
    for model, _, _ in MODELS:
        rows = []
        for _, use_info, cn in CONFIGS:
            summary = load(model, use_info, cn)
            rows.append([summary.at[t, metric] for t in TECHS])
        matrices[model] = np.array(rows, dtype=float)

    all_values = np.concatenate([m.ravel() for m in matrices.values()])
    vmin, vmax = np.nanmin(all_values), np.nanmax(all_values)
    midpoint = vmin + 0.5 * (vmax - vmin)

    fig, axes = plt.subplots(1, 3, figsize=(14, 5.6), sharey=True)
    labels = [DISPLAY[c[0]] for c in CONFIGS]
    image = None
    for ax, (model, model_label, _) in zip(axes, MODELS):
        matrix = matrices[model]
        image = ax.imshow(matrix, aspect="auto", cmap="viridis", vmin=vmin, vmax=vmax)
        ax.set_xticks(range(len(TECHS)))
        ax.set_xticklabels(TECHS, rotation=45, ha="right", fontsize=9)
        ax.set_title(model_label, fontsize=11)
        for i in range(matrix.shape[0]):
            best = np.nanmax(matrix[i])
            for j in range(matrix.shape[1]):
                value = matrix[i, j]
                if np.isnan(value):
                    continue
                text = f"{value:.2f}" + ("★" if value == best else "")
                color = "black" if value > midpoint else "white"
                ax.text(j, i, text, ha="center", va="center", fontsize=6.5, color=color)
    axes[0].set_yticks(range(len(labels)))
    axes[0].set_yticklabels(labels, fontsize=9)
    fig.suptitle(suptitle, fontsize=12)
    fig.colorbar(image, ax=axes, fraction=0.02, pad=0.02)
    fig.savefig(f"figs/{fname}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def model_bars() -> None:
    labels = [DISPLAY[c[0]] for c in CONFIGS]
    x = np.arange(len(labels))
    width = 0.26
    fig, ax = plt.subplots(figsize=(12, 4.5))
    for k, (model, model_label, color) in enumerate(MODELS):
        values = [load(model, ui, cn)["judge_promedio"].max() for _, ui, cn in CONFIGS]
        ax.bar(x + (k - 1) * width, values, width, label=model_label, color=color)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_ylabel("Best quality score (judge 1)")
    ax.set_ylim(0.55, 0.98)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/modelos_mejor_juez.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def per_experiment_bars() -> None:
    x = np.arange(len(TECHS))
    width = 0.26
    for exp, use_info, cn in CONFIGS:
        fig, ax = plt.subplots(figsize=(10, 3.8))
        for k, (model, model_label, color) in enumerate(MODELS):
            summary = load(model, use_info, cn)
            values = [summary.at[t, "judge_promedio"] for t in TECHS]
            ax.bar(x + (k - 1) * width, values, width, label=model_label, color=color)
        ax.set_xticks(x)
        ax.set_xticklabels(TECHS, rotation=30, ha="right")
        ax.set_ylim(0.5, 1.0)
        ax.set_ylabel("quality score (judge 1)")
        ax.set_title(f"Experiment: {DISPLAY[exp].replace(chr(10), ' ')}")
        ax.grid(axis="y", alpha=0.3)
        ax.legend(frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(f"figs/exp_{exp}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)


def main() -> None:
    Path("figs").mkdir(exist_ok=True)
    heatmap("judge_promedio", "heatmap_judge.png", "Judge 1 — quality score")
    heatmap("BERT-F1", "heatmap_bert.png", "BERT-F1")
    model_bars()
    per_experiment_bars()
    print("figuras guardadas en figs/")


if __name__ == "__main__":
    main()
