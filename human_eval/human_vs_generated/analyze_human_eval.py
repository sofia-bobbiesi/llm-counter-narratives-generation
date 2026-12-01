"""Análisis de las respuestas del formulario de evaluación humana.

Convierte el CSV exportado de la planilla de respuestas del formulario en las
mismas categorías del juez 2 y calcula los contrastes:

- Tasa de preferencia por la generada (`human_gen_rate`, análogo de
  `judge2_gen_rate`), a nivel de voto y por mayoría de ítem, con IC de Wilson.
- Binomial exacta dos colas vs 0.5 sobre los votos sin empate (¿la preferencia
  es distinguible del azar?).
- Acuerdo con el juez 2 (por construcción, el juez 2 = `generated` en todos los
  ítems seleccionados) y, por referencia, con `judge2_verdict` del ítem.
- Correlación de Spearman entre `judge_promedio` del ítem (juez 1) y la tasa
  local de preferencia por la generada.
- Kappa de Fleiss (acuerdo entre evaluadores; de Cohen si son 2) sobre las
  categorías generada/humana/empate.
- Sesgo de posición: proporción de votos "A" y "B" entre los no empates.

Las columnas de la planilla se emparejan por título si incluyen "(ítem N)"
(formularios viejos) o, si no, por orden de creación (elección y luego motivo,
2 columnas por ítem, con chequeos): el formulario no debe editarse después de
creado.

Uso (desde la raíz del repo):
    python human_eval/human_vs_generated/analyze_human_eval.py --responses human_eval/human_vs_generated/respuestas.csv
"""

from __future__ import annotations

import argparse
import math
import os
import re
from collections import Counter

import pandas as pd

CHOICE_RE = re.compile(r"[íi]tem\s*(\d+)")
VALID_CHOICES = {"a": "A", "b": "B", "empate": "Empate"}

CATS = ["generated", "human", "tie"]
Z95 = 1.959963984540054


# ---------------------------------------------------------------------------
# Parsing de la planilla
# ---------------------------------------------------------------------------
def _is_meta_column(col: str, alias_col: str | None) -> bool:
    """Columnas que no son de ítem: alias, cronograma/timestamp y correo."""
    if alias_col is not None and col == alias_col:
        return True
    low = col.lower()
    return any(tag in low for tag in
               ("alias", "iniciales", "cronograma", "timestamp",
                "marca temporal", "correo", "email"))


def load_responses(responses_csv: str, expected_items: int | None = None) -> pd.DataFrame:
    """Lee el CSV del formulario y lo lleva a formato largo por ítem.

    1 fila por (envío, ítem): evaluador, item_id, elección cruda (A/B/Empate)
    y motivo opcional. Los envíos con alias repetido cuentan una sola vez
    (queda el último); envíos sin alias cuentan como evaluadores distintos.

    El mapeo de columnas es híbrido: si los títulos incluyen "(ítem N)" se usa
    ese número (formularios viejos); si no, se asume el orden de creación —
    por ítem: elección y después motivo — con chequeo de cantidad de columnas
    y de que las de elección contengan solo A/B/Empate. Por eso el formulario
    no debe editarse (reordenar/insertar/borrar preguntas) después de creado.
    """
    df = pd.read_csv(responses_csv, dtype=str, keep_default_na=False)
    if df.empty:
        raise SystemExit(f"{responses_csv} no tiene respuestas.")

    choice_col, motivo_col, alias_col = {}, {}, None
    for col in df.columns:
        low = col.lower()
        if "alias" in low or "iniciales" in low:
            alias_col = col
            continue
        match = CHOICE_RE.search(col)
        if not match:
            continue
        iid = int(match.group(1))
        if "motivo" in low:
            motivo_col[iid] = col
        else:
            choice_col[iid] = col
    mapping = "títulos"

    if not choice_col:
        # Sin números en los títulos: 2 columnas por ítem en orden de creación.
        mapping = "orden"
        extra = [c for c in df.columns if not _is_meta_column(c, alias_col)]
        if expected_items is not None and len(extra) != 2 * expected_items:
            raise SystemExit(
                f"Se esperaban {2 * expected_items} columnas de ítem y hay "
                f"{len(extra)}: ¿se insertó, borró o reordenó alguna pregunta "
                f"del formulario? ({responses_csv})")
        if len(extra) % 2 != 0:
            raise SystemExit(
                f"Cantidad impar de columnas de ítem ({len(extra)}) en "
                f"{responses_csv}: no se pueden emparejar elección/motivo.")
        n_items = len(extra) // 2
        for k in range(n_items):
            choice_col[k + 1] = extra[2 * k]
            motivo_col[k + 1] = extra[2 * k + 1]
        for iid, col in choice_col.items():
            values = {v.strip().lower() for v in df[col] if v.strip()}
            unknown = values - set(VALID_CHOICES)
            if unknown:
                raise SystemExit(
                    f"La columna '{col}' no parece de elección "
                    f"(valores inesperados: {sorted(unknown)[:3]}).")

    records = []
    email_col = next((c for c in df.columns
                      if "correo" in c.lower() or "email" in c.lower()), None)
    for pos, (_, row) in enumerate(df.iterrows()):
        evaluator = str(row.get(alias_col, "") or "").strip()
        if not evaluator and email_col:
            evaluator = str(row.get(email_col, "") or "").strip()
        if not evaluator:
            evaluator = f"Anónimo {pos + 1}"
        records.append((pos, evaluator, row))

    # Última respuesta por evaluador identificado (re-envíos): queda la más
    # reciente; los anónimos cuentan como evaluadores distintos.
    last_pos = {}
    for pos, evaluator, _ in records:
        if not evaluator.startswith("Anónimo"):
            last_pos[evaluator] = pos

    long_rows = []
    skipped = Counter()
    for pos, evaluator, row in records:
        if evaluator not in last_pos or last_pos[evaluator] == pos:
            for iid, col in sorted(choice_col.items()):
                raw = str(row.get(col, "") or "").strip().lower()
                choice = VALID_CHOICES.get(raw)
                if choice is None:
                    skipped[raw or "<vacío>"] += 1
                    continue
                long_rows.append({
                    "evaluator": evaluator,
                    "submission": pos,
                    "item_id": iid,
                    "choice": choice,
                    "motivo": str(row.get(motivo_col.get(iid, ""), "") or "").strip(),
                })
    long = pd.DataFrame(long_rows)
    if long.empty:
        raise SystemExit("Ningún voto válido en el CSV (¿columnas de ítem parseadas?)")
    long.attrs["skipped"] = dict(skipped)
    long.attrs["n_submissions"] = len(df)
    return long


def to_verdicts(long: pd.DataFrame, answer_key: pd.DataFrame) -> pd.DataFrame:
    """Mapea la elección A/B/Empate a generated/human/tie vía `answer_key`."""
    key = dict(zip(answer_key["item_id"].astype(int), answer_key["gen_side"]))
    missing = set(long["item_id"]) - set(key)
    if missing:
        raise SystemExit(f"answer_key no cubre los ítems {sorted(missing)}")
    side = long["item_id"].map(key)
    long["verdict"] = pd.Series(pd.NA, index=long.index, dtype="object")
    is_gen = side == long["choice"]
    is_tie = long["choice"] == "Empate"
    long.loc[is_tie, "verdict"] = "tie"
    long.loc[~is_tie, "verdict"] = is_gen.map({True: "generated", False: "human"})
    return long


# ---------------------------------------------------------------------------
# Estadísticos
# ---------------------------------------------------------------------------
def wilson_ci(k: int, n: int, z: float = Z95) -> tuple:
    """Intervalo de Wilson al 95% para una proporción."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def binom_two_sided_p(n: int, k: int, p: float = 0.5) -> float:
    """Test binomial exacto dos colas (cola menor duplicada, tope en 1)."""
    if n == 0:
        return 1.0
    def cdf(m: int) -> float:
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(m + 1))
    tail = min(cdf(k), cdf(n - k))
    return min(1.0, 2 * tail)


def majority_verdict(counts: dict) -> str:
    """Veredicto por mayoría sobre generated/human/tie; empates -> 'tie'."""
    top = max(counts.values())
    leaders = {c for c, v in counts.items() if v == top}
    if len(leaders) == 1:
        return leaders.pop()
    return "tie"


def fleiss_kappa(table: dict) -> float:
    """Kappa de Fleiss sobre `table`: item_id -> lista de categorías elegidas.

    Solo ítems donde votó la totalidad de evaluadores (condición del índice).
    """
    n_per = {len(c) for c in table.values()}
    if len(n_per) != 1 or next(iter(n_per)) < 2:
        raise SystemExit("Kappa de Fleiss requiere 2+ evaluadores y votación completa.")
    N = next(iter(n_per))
    n_items = len(table)
    cats = CATS

    # Proporción esperada por categoría y acuerdo observado medio.
    p_j = {c: sum(Counter(v)[c] for v in table.values()) / (N * n_items) for c in cats}
    P_e = sum(p_j[c] ** 2 for c in cats)
    P_bar = sum(
        sum(Counter(v)[c] * (Counter(v)[c] - 1) for c in cats) / (N * (N - 1))
        for v in table.values()
    ) / n_items
    if P_e >= 1.0:
        return 1.0
    return (P_bar - P_e) / (1 - P_e)


# ---------------------------------------------------------------------------
# Agregados y reporte
# ---------------------------------------------------------------------------
def per_item_table(long: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Tabla por ítem: conteos, veredicto mayoritario y métricas del juez 1."""
    meta = items.set_index("item_id")
    rows = []
    for iid, grp in long.groupby("item_id"):
        counts = Counter(grp["choice"])
        verdict_counts = Counter(grp["verdict"])
        n = sum(counts.values())
        gen_votes = counts["A"] if meta.loc[iid, "gen_side"] == "A" else counts["B"]
        rows.append({
            "item_id": iid,
            "n_votes": n,
            "votes_gen": gen_votes,
            "votes_hum": n - gen_votes - counts["Empate"],
            "votes_tie": counts["Empate"],
            "gen_rate_item": gen_votes / n,
            "majority": majority_verdict(verdict_counts),
            "judge_promedio": meta.loc[iid, "judge_promedio"],
            "judge2_verdict": meta.loc[iid, "judge2_verdict"],
            "gen_side": meta.loc[iid, "gen_side"],
            "technique": meta.loc[iid, "technique"],
            "experiment": meta.loc[iid, "experiment"],
            "motivos": " || ".join(m for m in grp["motivo"].tolist() if m),
        })
    table = pd.DataFrame(rows)
    table["judge_promedio"] = pd.to_numeric(table["judge_promedio"])
    return table


def summarize(long: pd.DataFrame, per_item: pd.DataFrame) -> dict:
    """Métricas globales a partir del formato largo y la tabla por ítem."""
    n_v = len(long)
    n_gen = int((long["verdict"] == "generated").sum())
    n_hum = int((long["verdict"] == "human").sum())
    n_tie = int((long["verdict"] == "tie").sum())
    n_nt = n_gen + n_hum
    ci = wilson_ci(n_gen, n_nt)

    maj = per_item["majority"]
    maj_gen_rate = float((maj == "generated").mean())
    # Acuerdo contra el veredicto efectivo del juez 2 en cada ítem.
    agree_judge2 = float((maj == per_item["judge2_verdict"]).mean())

    # Spearman: juez 1 del ítem vs tasa local de preferencia por la generada.
    rho = None
    valid = per_item[per_item["n_votes"] > 0]
    if len(valid) >= 3:
        corr = valid["judge_promedio"].corr(valid["gen_rate_item"],
                                            method="spearman")
        rho = None if pd.isna(corr) else float(corr)

    # Kappa de Fleiss: solo ítems con la votación completa de todos.
    kappa = None
    raters = long["evaluator"].nunique()
    if raters >= 2:
        table = {}
        for iid, grp in long.groupby("item_id"):
            if len(grp) == raters:
                table[iid] = grp["verdict"].tolist()
        if len(table) >= 2:
            kappa = fleiss_kappa(table)

    pos_a = int((long["choice"] == "A").sum())
    return {
        "n_evaluadores": raters,
        "n_votos": n_v,
        "votos_generated": n_gen,
        "votos_human": n_hum,
        "votos_tie": n_tie,
        "human_gen_rate": n_gen / n_v if n_v else 0.0,
        "human_gen_rate_non_tie": n_gen / n_nt if n_nt else None,
        "wilson_ci": ci,
        "binomial_p": binom_two_sided_p(n_nt, n_gen),
        "majority_gen_rate": maj_gen_rate,
        "agree_judge2": agree_judge2,
        "spearman_rho": rho,
        "fleiss_kappa": kappa,
        "pos_bias_A": pos_a / n_nt if n_nt else None,
    }


def write_report(out_path: str, summary: dict, per_item: pd.DataFrame,
                 skipped: dict, n_submissions: int) -> None:
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    rho_txt = (f"{summary['spearman_rho']:.3f}"
               if summary["spearman_rho"] is not None else "n/a")
    kappa_txt = (f"{summary['fleiss_kappa']:.3f}"
                 if summary["fleiss_kappa"] is not None else "n/a")
    nontie = summary["human_gen_rate_non_tie"]
    lines = [
        "# Evaluación humana — resumen",
        "",
        "Respuestas del formulario ciego, convertidas a las "
        "categorías del juez 2 (`generated/human/tie`) vía `answer_key.csv`. El "
        "juez 2 eligió la CN generada en todos los ítems del pool, así que el "
        "contraste relevante es si las personas evaluadoras también la prefieren.",
        "",
        "## Datos",
        "",
        f"- Envíos: {n_submissions} | Evaluadores: {summary['n_evaluadores']} "
        f"| Votos válidos: {summary['n_votos']}",
        f"- Votos descartados (elección inválida): "
        f"{sum(skipped.values()) if skipped else 0}",
        "",
        "## Resultados agregados",
        "",
        "| Métrica | Valor |",
        "| --- | --- |",
        f"| human_gen_rate (votos) | {summary['human_gen_rate']:.3f} |",
        f"| human_gen_rate (sin empates) | {nontie:.3f} "
        f"(IC95% {summary['wilson_ci'][0]:.3f}–{summary['wilson_ci'][1]:.3f}) |",
        f"| binomial vs 0.5 (dos colas) | p = {summary['binomial_p']:.4f} |",
        f"| mayoría por ítem = generated | {summary['majority_gen_rate']:.3f} |",
        f"| acuerdo con juez 2 (mayoría por ítem) | {summary['agree_judge2']:.3f} |",
        f"| Spearman judge_promedio × gen_rate por ítem | {rho_txt} |",
        f"| Kappa de Fleiss (G/H/E) | {kappa_txt} |",
        f"| Sesgo de posición (A entre no-empates) | {summary['pos_bias_A']:.3f} |",
        "",
    ]

    by_technique = (per_item.groupby("technique")
                    .agg(n_items=("item_id", "size"),
                         gen_rate_media=("gen_rate_item", "mean"),
                         empates=("votes_tie", "sum"))
                    .sort_values("gen_rate_media", ascending=False))
    lines += ["## Por técnica", "",
              "| técnica | ítems | gen_rate media | votos empate |", "| --- | --- | --- | --- |"]
    lines += [f"| {t} | {int(r.n_items)} | {r.gen_rate_media:.3f} | {int(r.empates)} |"
              for t, r in by_technique.iterrows()]
    lines.append("")

    by_experiment = (per_item.groupby("experiment")
                     .agg(n_items=("item_id", "size"),
                          gen_rate_media=("gen_rate_item", "mean"))
                     .sort_values("gen_rate_media", ascending=False))
    lines += ["## Por experimento", "",
              "| experimento | ítems | gen_rate media |", "| --- | --- | --- |"]
    lines += [f"| {e} | {int(r.n_items)} | {r.gen_rate_media:.3f} |"
              for e, r in by_experiment.iterrows()]
    lines.append("")

    lines += ["## Por ítem", "",
              "| ítem | gen | hum | emp | mayoría | juez1 |",
              "| --- | --- | --- | --- | --- | --- |"]
    lines += [f"| {int(r.item_id)} | {int(r.votes_gen)} | {int(r.votes_hum)} | "
              f"{int(r.votes_tie)} | {r.majority} | {r.judge_promedio:.2f} |"
              for _, r in per_item.iterrows()]
    lines.append("")

    lines += [
        "## Notas",
        "",
        "- Mayoría por ítem: se requiere mayoría estricta; conteos empatados "
        "cuentan como 'tie' (conservador).",
        "- El kappa de Fleiss solo usa ítems con votación completa de todos los "
        "evaluadores; con 2 evaluadores equivale al de Cohen.",
        "- La correlación con el juez 1 usa la tasa de preferencia por la "
        "generada de cada ítem; con pocos votos por ítem es aproximada.",
        "- El sesgo de posición se controla con la asignación balanceada 25/25 "
        "de los ítems; desvíos grandes de 0.5 sugerirían preferencia "
        "por la posición A más que por la generada.",
        "",
    ]
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analiza las respuestas del formulario de evaluación humana.")
    parser.add_argument("--responses", required=True,
                        help="CSV exportado de la planilla de respuestas")
    parser.add_argument("--human_eval_dir", default=os.path.dirname(os.path.abspath(__file__)),
                        help="directorio con items.csv y answer_key.csv")
    parser.add_argument("--report", default="reports/summary_human_eval.md",
                        help="salida del reporte en markdown")
    parser.add_argument("--per_item", default=None,
                        help="CSV por ítem (default: <dir>/analysis_por_item.csv)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    answer_key = pd.read_csv(os.path.join(args.human_eval_dir, "answer_key.csv"))
    items = pd.read_csv(os.path.join(args.human_eval_dir, "items.csv"),
                        dtype=str, keep_default_na=False)
    items["item_id"] = items["item_id"].astype(int)

    long = load_responses(args.responses, expected_items=len(answer_key))

    long = to_verdicts(long, answer_key)
    per_item = per_item_table(long, items)
    summary = summarize(long, per_item)

    per_item_path = args.per_item or os.path.join(args.human_eval_dir,
                                                  "analysis_por_item.csv")
    per_item.to_csv(per_item_path, index=False)
    write_report(args.report, summary, per_item, long.attrs.get("skipped", {}),
                 long.attrs["n_submissions"])

    print(f"[OK] {summary['n_votos']} votos de {summary['n_evaluadores']} "
          f"evaluadores -> {args.report}")
    print(f"human_gen_rate (votos): {summary['human_gen_rate']:.3f} "
          f"(sin empates: {summary['human_gen_rate_non_tie']:.3f}, "
          f"binomial p={summary['binomial_p']:.4f})")
    if summary["fleiss_kappa"] is not None:
        print(f"kappa de Fleiss: {summary['fleiss_kappa']:.3f}")


if __name__ == "__main__":
    main()
