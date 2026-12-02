"""Genera las figuras de las hipótesis (H1, H3 y H4) para el capítulo 6.

Salidas en `figs/`:
- h1_ejemplos.png: Δ (few_shot − zero_shot) por experimento y modelo.
- h3_especializacion.png: Δ (tipo sin info − no-info) medio por tipo y modelo.
- ranking_modelos.png: media de mejores y media global por modelo.
- aspectos_juez.png: aspectos del juez 1 por modelo.
- longitud_judge.png: puntaje de calidad por tramo de longitud y modelo.

Uso (desde la raíz del repo):
    python analysis/plot_hypotheses.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from plot_experiments import CONFIGS, DISPLAY, MODELS, TECHS, find_run


def load_results(model: str, use_info: str, cn: str) -> pd.DataFrame:
    return pd.read_csv(find_run(model, use_info, cn) + "results.csv")


def paired_delta(rows_a: pd.DataFrame, rows_b: pd.DataFrame, metric: str) -> tuple:
    """Δ medio (a − b), wins y losses emparejados por tweet."""
    a = rows_a.set_index("hate_speech")[metric]
    b = rows_b.set_index("hate_speech")[metric]
    joined = pd.concat([a.rename("a"), b.rename("b")], axis=1).dropna()
    diffs = joined["a"] - joined["b"]
    return float(diffs.mean()), int((diffs > 0).sum()), int((diffs < 0).sum())


def h1_figure() -> None:
    """Δ (few_shot − zero_shot) del puntaje de calidad, por experimento y modelo."""
    labels = [DISPLAY[c[0]].replace("\n", " ") for c in CONFIGS]
    x = np.arange(len(CONFIGS))
    width = 0.26
    fig, ax = plt.subplots(figsize=(12, 4.5))
    for k, (model, model_label, color) in enumerate(MODELS):
        values = []
        for _, use_info, cn in CONFIGS:
            rows = load_results(model, use_info, cn)
            delta, _, _ = paired_delta(
                rows[rows.prompt_type == "few_shot"],
                rows[rows.prompt_type == "zero_shot"],
                "judge_promedio",
            )
            values.append(delta)
        ax.bar(x + (k - 1) * width, values, width, label=model_label, color=color)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_ylabel("Δ quality score (few_shot − zero_shot)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/h1_ejemplos.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def h3_figure() -> None:
    """Δ medio (tipo sin info − no-info) del puntaje de calidad, por tipo y modelo."""
    types = [("A", "a_no_info"), ("B", "b_no_info"), ("C", "c_no_info")]
    x = np.arange(len(types))
    width = 0.26
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for k, (model, model_label, color) in enumerate(MODELS):
        values = []
        base = load_results(model, "", "")
        for _, typed in types:
            rows_typed = load_results(model, "", typed)
            deltas = []
            for t in TECHS:
                delta, _, _ = paired_delta(
                    rows_typed[rows_typed.prompt_type == t],
                    base[base.prompt_type == t],
                    "judge_promedio",
                )
                deltas.append(delta)
            values.append(float(np.mean(deltas)))
        ax.bar(x + (k - 1) * width, values, width, label=model_label, color=color)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"counter-narrative {t}" for t, _ in types])
    ax.set_ylabel("Δ quality score (typed − no-info)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/h3_especializacion.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def ranking_figure() -> None:
    """Media de mejores y media global del puntaje de calidad, por modelo."""
    all_configs = [(ui, cn) for _, ui, cn in CONFIGS]
    means_best, means_global = [], []
    for model, _, _ in MODELS:
        best_vals, global_vals = [], []
        for use_info, cn in all_configs:
            summary = pd.read_csv(find_run(model, use_info, cn) + "summary.csv")
            best_vals.append(summary["judge_promedio"].max())
            global_vals.extend(summary["judge_promedio"].dropna().tolist())
        means_best.append(float(np.mean(best_vals)))
        means_global.append(float(np.mean(global_vals)))

    x = np.arange(len(MODELS))
    width = 0.35
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(x - width / 2, means_best, width, label="Media de mejores", color="#0072B2")
    ax.bar(x + width / 2, means_global, width, label="Media global", color="#E69F00")
    ax.set_xticks(x)
    ax.set_xticklabels([label for _, label, _ in MODELS])
    ax.set_ylabel("quality score (judge 1)")
    ax.set_ylim(0.55, 0.95)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/ranking_modelos.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def style_figures() -> None:
    """Aspectos del juez 1 por modelo; y puntaje de calidad por tramo de longitud."""
    frames = []
    for model, _, _ in MODELS:
        parts = [load_results(model, ui, cn) for _, ui, cn in CONFIGS]
        df = pd.concat(parts, ignore_index=True)
        df["modelo"] = dict((m, lbl) for m, lbl, _ in MODELS)[model]
        df["palabras"] = df["generated_cn"].fillna("").str.split().str.len()
        frames.append(df)
    data = pd.concat(frames, ignore_index=True)

    # Aspectos
    aspects = [("judge_stance", "postura (stance)"), ("judge_informativeness", "informatividad"),
               ("judge_felicity", "felicity")]
    x = np.arange(len(aspects))
    width = 0.26
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for k, (model, model_label, color) in enumerate(MODELS):
        values = [data[data.modelo == model_label][asp].mean() for asp, _ in aspects]
        ax.bar(x + (k - 1) * width, values, width, label=model_label, color=color)
    ax.set_xticks(x)
    ax.set_xticklabels([name for _, name in aspects])
    ax.set_ylabel("Puntaje del aspecto (juez 1)")
    ax.set_ylim(0, 3.2)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/aspectos_juez.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Tramos de longitud
    bins = [(0, 40, "≤ 40"), (41, 60, "41–60"), (61, 80, "61–80")]
    x = np.arange(len(bins))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for k, (model, model_label, color) in enumerate(MODELS):
        sub = data[data.modelo == model_label]
        values = []
        for low, high, _ in bins:
            cell = sub[(sub.palabras >= low) & (sub.palabras <= high)]
            values.append(cell["judge_promedio"].mean())
        ax.bar(x + (k - 1) * width, values, width, label=model_label, color=color)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, _, lbl in bins])
    ax.set_xlabel("Palabras por respuesta")
    ax.set_ylabel("quality score (judge 1)")
    ax.set_ylim(0.5, 0.95)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("figs/longitud_judge.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    Path("figs").mkdir(exist_ok=True)
    h1_figure()
    h3_figure()
    ranking_figure()
    style_figures()
    print("figuras de hipótesis guardadas en figs/")


if __name__ == "__main__":
    main()
