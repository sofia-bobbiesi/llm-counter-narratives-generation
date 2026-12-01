"""Análisis de las respuestas del formulario de configuración.

Convierte el CSV exportado de la planilla de respuestas del formulario en
preferencias entre la configuración focal y la de base, y calcula:

- Tasa de preferencia por la focal, por contraste, sin empates, con IC de
  Wilson y binomial exacta vs 0.5.
- Tasa de victoria por configuración (apariciones como focal o base).
- Sesgo de posición (proporción de votos A entre no empates).
- Kappa de Fleiss sobre focal/base/empate.
- Acuerdo con el juez 1: qué configuración tiene mayor `judge_promedio` y en
  qué medida coincide con la mayoría humana.
- Preferencia por estratos de diferencia de longitud (signo y magnitud).

Uso (desde la raíz del repo):
    python human_eval/generated_vs_generated/analyze_human_eval_config.py \
        --responses human_eval/generated_vs_generated/respuestas.csv
"""

from __future__ import annotations

import argparse
import os
import sys
from collections import Counter

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "human_vs_generated"))

from analyze_human_eval import (  # noqa: E402
    binom_two_sided_p,
    load_responses,
    majority_verdict,
    wilson_ci,
)

CATS = ["focal", "baseline", "tie"]


def fleiss_kappa(table: dict, cats: list) -> float:
    """Kappa de Fleiss para categorías arbitrarias.

    `table`: item_id -> lista de categorías elegidas (votación completa).
    """
    n_per = {len(v) for v in table.values()}
    if len(n_per) != 1 or next(iter(n_per)) < 2:
        raise SystemExit("Kappa de Fleiss requiere 2+ evaluadores y votación completa.")
    n_raters = next(iter(n_per))
    n_items = len(table)
    p_j = {c: sum(Counter(v)[c] for v in table.values()) / (n_raters * n_items)
           for c in cats}
    p_e = sum(p_j[c] ** 2 for c in cats)
    p_bar = sum(
        sum(Counter(v)[c] * (Counter(v)[c] - 1) for c in cats)
        / (n_raters * (n_raters - 1))
        for v in table.values()
    ) / n_items
    if p_e >= 1.0:
        return 1.0
    return (p_bar - p_e) / (1 - p_e)


def load_items(directory: str) -> pd.DataFrame:
    items = pd.read_csv(os.path.join(directory, "items.csv"))
    items["item_id"] = items["item_id"].astype(int)
    return items


def add_verdicts(long: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    a_map = dict(zip(items["item_id"], items["config_a"]))
    b_map = dict(zip(items["item_id"], items["config_b"]))
    focal_map = dict(zip(items["item_id"], items["focal_config"]))
    long = long.copy()
    long["chosen_config"] = np.select(
        [long["choice"] == "A", long["choice"] == "B"],
        [long["item_id"].map(a_map), long["item_id"].map(b_map)],
        default="tie",
    )
    long["verdict"] = np.where(
        long["choice"] == "Empate", "tie",
        np.where(long["chosen_config"] == long["item_id"].map(focal_map),
                 "focal", "baseline"))
    return long


def side_value(items: pd.DataFrame, column_a: str, column_b: str) -> pd.Series:
    """Valor de una columna del lado focal, resolviendo A/B por ítem."""
    focal_is_a = items["config_a"] == items["focal_config"]
    return np.where(focal_is_a, items[column_a], items[column_b])


def side_value_base(items: pd.DataFrame, column_a: str, column_b: str) -> pd.Series:
    focal_is_a = items["config_a"] == items["focal_config"]
    return np.where(focal_is_a, items[column_b], items[column_a])


def per_item_table(long: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    meta = items.set_index("item_id")
    rows = []
    for item_id, grp in long.groupby("item_id"):
        counts = Counter(grp["choice"])
        verdicts = Counter(grp["verdict"])
        non_tie = verdicts["focal"] + verdicts["baseline"]
        rows.append({
            "item_id": item_id,
            "contrast": meta.loc[item_id, "contrast"],
            "focal_config": meta.loc[item_id, "focal_config"],
            "baseline_config": meta.loc[item_id, "baseline_config"],
            "n_votes": sum(counts.values()),
            "votes_A": counts["A"],
            "votes_B": counts["B"],
            "votes_tie": counts["Empate"],
            "votes_focal": verdicts["focal"],
            "votes_baseline": verdicts["baseline"],
            "focal_rate_item": verdicts["focal"] / non_tie if non_tie else np.nan,
            "majority": majority_verdict(verdicts),
            "judge_focal": meta.loc[item_id, "judge_focal"],
            "judge_baseline": meta.loc[item_id, "judge_baseline"],
            "len_focal": meta.loc[item_id, "len_focal"],
            "len_baseline": meta.loc[item_id, "len_baseline"],
            "delta_len": meta.loc[item_id, "len_focal"] - meta.loc[item_id, "len_baseline"],
            "motivos": " || ".join(m for m in grp["motivo"].tolist() if m),
        })
    return pd.DataFrame(rows)


def rate_with_ci(k: int, n: int) -> dict:
    ci = wilson_ci(k, n)
    return {
        "n": n,
        "k": k,
        "rate": (k / n) if n else np.nan,
        "ci_low": ci[0],
        "ci_high": ci[1],
        "p": binom_two_sided_p(n, k) if n else 1.0,
    }


def contrast_summary(per_item: pd.DataFrame, items_by_contrast: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for contrast, grp in per_item.groupby("contrast"):
        focal = int(grp["votes_focal"].sum())
        baseline = int(grp["votes_baseline"].sum())
        ties = int(grp["votes_tie"].sum())
        stats = rate_with_ci(focal, focal + baseline)
        meta = items_by_contrast.loc[contrast]
        rows.append({
            "contrast": contrast,
            "n_items": len(grp),
            "technique_focal": meta["technique_focal"],
            "technique_baseline": meta["technique_baseline"],
            "votes_focal": focal,
            "votes_baseline": baseline,
            "votes_tie": ties,
            **{f"focal_{k}": v for k, v in stats.items()},
        })
    return pd.DataFrame(rows)


def config_summary(per_item: pd.DataFrame) -> pd.DataFrame:
    configs = sorted(set(per_item["focal_config"]) | set(per_item["baseline_config"]))
    rows = []
    for config in configs:
        as_focal = per_item[per_item["focal_config"] == config]
        as_base = per_item[per_item["baseline_config"] == config]
        wins = int(as_focal["votes_focal"].sum() + as_base["votes_baseline"].sum())
        losses = int(as_focal["votes_baseline"].sum() + as_base["votes_focal"].sum())
        ties = int(as_focal["votes_tie"].sum() + as_base["votes_tie"].sum())
        stats = rate_with_ci(wins, wins + losses)
        rows.append({
            "config": config,
            "n_items": len(as_focal) + len(as_base),
            "wins": wins,
            "losses": losses,
            "ties": ties,
            **{f"win_{k}": v for k, v in stats.items()},
        })
    return pd.DataFrame(rows)


def length_summary(per_item: pd.DataFrame) -> tuple:
    """Preferencia focal por signo y por magnitud de la diferencia de longitud."""
    by_sign = []
    for label, mask in [
        ("focal más larga", per_item["delta_len"] > 0),
        ("igual longitud", per_item["delta_len"] == 0),
        ("focal más corta", per_item["delta_len"] < 0),
    ]:
        sub = per_item[mask]
        k = int(sub["votes_focal"].sum())
        n = int((sub["votes_focal"] + sub["votes_baseline"]).sum())
        by_sign.append({"stratum": label, **rate_with_ci(k, n), "items": len(sub)})

    delta = per_item["delta_len"].abs()
    median = float(delta.median()) if len(delta) else 0.0
    by_magnitude = []
    for label, mask in [
        (f"\\|Δ\\| ≤ {median:.0f}", delta <= median),
        (f"\\|Δ\\| > {median:.0f}", delta > median),
    ]:
        sub = per_item[mask]
        k = int(sub["votes_focal"].sum())
        n = int((sub["votes_focal"] + sub["votes_baseline"]).sum())
        by_magnitude.append({"stratum": label, **rate_with_ci(k, n), "items": len(sub)})
    return by_sign, by_magnitude


def judge_agreement(per_item: pd.DataFrame) -> dict:
    valid = per_item[
        per_item["majority"].isin(["focal", "baseline"])
        & per_item["judge_focal"].notna()
        & per_item["judge_baseline"].notna()
        & (per_item["judge_focal"] != per_item["judge_baseline"])
    ].copy()
    if valid.empty:
        return {"n": 0, "agreement": None, "rho": None}
    valid["judge_pref"] = np.where(valid["judge_focal"] > valid["judge_baseline"],
                                   "focal", "baseline")
    agreement = float((valid["judge_pref"] == valid["majority"]).mean())
    rating = valid["focal_rate_item"].dropna()
    rho = None
    if len(valid) >= 3:
        diff = valid.loc[rating.index, "judge_focal"] - valid.loc[rating.index, "judge_baseline"]
        corr = diff.corr(rating, method="spearman")
        rho = None if pd.isna(corr) else float(corr)
    return {"n": len(valid), "agreement": agreement, "rho": rho}


def write_report(path: str, summary: dict, contrasts: pd.DataFrame,
                 configs: pd.DataFrame, by_sign: list, by_magnitude: list,
                 judge: dict, per_item: pd.DataFrame, n_submissions: int,
                 skipped: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    lines = [
        "# Evaluación humana — configuraciones",
        "",
        "Respuestas del formulario ciego `generated_vs_generated`. Cada ítem "
        "compara dos contra-narrativas generadas por Ministral para el mismo "
        "tweet, provenientes de dos configuraciones distintas. Cada configuración se representa con su mejor "
        "técnica según el juez 1, así que el contraste mide el paquete "
        "*configuración + mejor técnica*.",
        "",
        "## Datos",
        "",
        f"- Envíos: {n_submissions} | Evaluadores: {summary['n_evaluadores']} "
        f"| Votos válidos: {summary['n_votos']}",
        f"- Votos descartados (elección inválida): {sum(skipped.values()) if skipped else 0}",
        "",
        "## Por contraste",
        "",
        "| contraste | ítems | técnica focal | técnica base | votos focal | votos base | empates | tasa focal (sin empates) | IC95% | p |",
        "| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- | ---: |",
    ]
    for _, row in contrasts.iterrows():
        lines.append(
            f"| {row.contrast} | {int(row.n_items)} | {row.technique_focal} | "
            f"{row.technique_baseline} | {int(row.votes_focal)} | "
            f"{int(row.votes_baseline)} | {int(row.votes_tie)} | "
            f"{row.focal_rate:.3f} | {row.focal_ci_low:.3f}–{row.focal_ci_high:.3f} | "
            f"{row.focal_p:.4f} |")
    lines += [
        "",
        "## Por configuración",
        "",
        "| configuración | ítems | victorias | derrotas | empates | tasa de victoria | IC95% |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for _, row in configs.iterrows():
        lines.append(
            f"| {row.config} | {int(row.n_items)} | {int(row.wins)} | {int(row.losses)} | "
            f"{int(row.ties)} | {row.win_rate:.3f} | "
            f"{row.win_ci_low:.3f}–{row.win_ci_high:.3f} |")
    lines += [
        "",
        "## Sesgo de posición y acuerdo",
        "",
        "| Métrica | Valor |",
        "| --- | --- |",
        f"| Votos A entre no empates | {summary['pos_bias_A']:.3f} |",
        f"| Kappa de Fleiss (focal/base/empate) | "
        f"{summary['fleiss_kappa']:.3f} |" if summary["fleiss_kappa"] is not None else
        "| Kappa de Fleiss (focal/base/empate) | n/a |",
        f"| Acuerdo con el juez 1 (mayoría por ítem) | "
        f"{judge['agreement']:.3f} ({judge['n']} ítems) |"
        if judge["agreement"] is not None else
        "| Acuerdo con el juez 1 (mayoría por ítem) | n/a |",
        f"| Spearman Δjuez1 × tasa focal por ítem | "
        f"{judge['rho']:.3f} |" if judge["rho"] is not None else
        "| Spearman Δjuez1 × tasa focal por ítem | n/a |",
        "",
        "## Longitud",
        "",
        "| Estrato por signo | ítems | votos | tasa focal | IC95% |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for row in by_sign:
        lines.append(
            f"| {row['stratum']} | {row['items']} | {row['n']} | "
            f"{row['rate']:.3f} | {row['ci_low']:.3f}–{row['ci_high']:.3f} |")
    lines += [
        "",
        "| Estrato por magnitud | ítems | votos | tasa focal | IC95% |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for row in by_magnitude:
        lines.append(
            f"| {row['stratum']} | {row['items']} | {row['n']} | "
            f"{row['rate']:.3f} | {row['ci_low']:.3f}–{row['ci_high']:.3f} |")
    lines += [
        "",
        "## Por ítem",
        "",
        "| ítem | contraste | config focal | config base | votos focal | votos base | empates | mayoría | juez1 focal | juez1 base |",
        "| ---: | --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: |",
    ]
    for _, row in per_item.iterrows():
        lines.append(
            f"| {int(row.item_id)} | {row.contrast} | {row.focal_config} | "
            f"{row.baseline_config} | {int(row.votes_focal)} | "
            f"{int(row.votes_baseline)} | {int(row.votes_tie)} | {row.majority} | "
            f"{row.judge_focal:.3f} | {row.judge_baseline:.3f} |")
    lines += [
        "",
        "## Notas",
        "",
        "- Mayoría por ítem: se requiere mayoría estricta; conteos empatados cuentan como `tie`.",
        "- El kappa de Fleiss solo usa ítems con votación completa de todos los evaluadores.",
        "- El acuerdo con el juez 1 compara la mayoría humana con la configuración de "
        "mayor `judge_promedio` del ítem; se excluyen ítems con puntajes iguales.",
        "- La estratificación por longitud usa la mediana de |Δ palabras| como corte; "
        "es descriptiva y no controla por otras variables.",
        "- Varios contrastes comparan técnicas distintas porque cada configuración se "
        "representa con su mejor técnica según el juez 1; leer el contraste como "
        "paquete configuración + técnica.",
        "",
    ]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def summarize(long: pd.DataFrame, per_item: pd.DataFrame) -> dict:
    n_votes = len(long)
    n_raters = long["evaluator"].nunique()
    non_tie = long[long["verdict"].isin(["focal", "baseline"])]
    pos_a = int((non_tie["choice"] == "A").sum())

    kappa = None
    if n_raters >= 2:
        table = {}
        for item_id, grp in long.groupby("item_id"):
            if len(grp) == n_raters:
                table[item_id] = grp["verdict"].tolist()
        if len(table) >= 2:
            kappa = fleiss_kappa(table, CATS)
    return {
        "n_evaluadores": n_raters,
        "n_votos": n_votes,
        "pos_bias_A": pos_a / len(non_tie) if len(non_tie) else 0.0,
        "fleiss_kappa": kappa,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analiza las respuestas del formulario de configuraciones.")
    parser.add_argument("--responses", required=True)
    parser.add_argument("--dir", default=os.path.dirname(os.path.abspath(__file__)),
                        help="directorio con items.csv y answer_key.csv")
    parser.add_argument("--report", default="reports/summary_human_eval_config.md")
    parser.add_argument("--per_item", default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    items = load_items(args.dir)
    for column in ["judge_promedio_a", "judge_promedio_b", "len_words_a", "len_words_b"]:
        items[column] = pd.to_numeric(items[column], errors="coerce")
    items["judge_focal"] = side_value(items, "judge_promedio_a", "judge_promedio_b")
    items["judge_baseline"] = side_value_base(items, "judge_promedio_a", "judge_promedio_b")
    items["len_focal"] = side_value(items, "len_words_a", "len_words_b")
    items["len_baseline"] = side_value_base(items, "len_words_a", "len_words_b")

    items["technique_focal"] = side_value(items, "technique_a", "technique_b")
    items["technique_baseline"] = side_value_base(items, "technique_a", "technique_b")
    by_contrast = (items.groupby("contrast")
                         .agg(technique_focal=("technique_focal", "first"),
                              technique_baseline=("technique_baseline", "first")))

    long = load_responses(args.responses, expected_items=len(items))
    long = add_verdicts(long, items)
    per_item = per_item_table(long, items)
    summary = summarize(long, per_item)
    contrasts = contrast_summary(per_item, by_contrast)
    configs = config_summary(per_item)
    by_sign, by_magnitude = length_summary(per_item)
    judge = judge_agreement(per_item)

    per_item_path = args.per_item or os.path.join(args.dir, "analysis_por_item.csv")
    per_item.to_csv(per_item_path, index=False)
    write_report(args.report, summary, contrasts, configs, by_sign, by_magnitude,
                 judge, per_item, long.attrs["n_submissions"],
                 long.attrs.get("skipped", {}))

    print(f"[OK] {summary['n_votos']} votos de {summary['n_evaluadores']} "
          f"evaluadores -> {args.report}")
    print(contrasts[["contrast", "focal_rate", "focal_p"]].to_string(index=False))


if __name__ == "__main__":
    main()
