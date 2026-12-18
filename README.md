# llm-counter-narratives-generation

Generación de contra-narrativas contra el discurso de odio mediante técnicas de *prompt-engineering* con LLMs, sobre el corpus CONEAS/ASOHMO en español.

## Estructura del repo

```text
cn_pipeline/              Paquete con el pipeline
  config.py                 Configuración de un experimento (JSON + overrides por CLI)
  data.py                   Carga del corpus e información argumentativa por configuración
  prompts.py                Plantillas de las siete técnicas e instrucciones por tipo
  generation.py             Carga de modelos, armado de prompts y generación
  evaluation.py             Métricas automáticas (BLEU, ROUGE, BERTScore)
  llm_judge.py              Juez 1: rúbrica de cuatro aspectos
  judge_results.py          Aplica el juez 1 sobre corridas ya generadas
  pipeline.py               Orquestación de una corrida
run_cross.py              Cruce completo: 10 configuraciones × 7 técnicas, por modelo
run_curves.py             Curva de few-shot (1, 3, 5 y 10 ejemplos, muestreo anidado)
validate_judge.py         Juez 2: comparación ciega por pares contra las referencias humanas
analysis/                 Análisis de resultados
  compare_experiments.py    Reporte por modelo (jueces + métricas automáticas)
  compare_models.py         Comparación entre modelos (compacto, detalle, signos, ranking)
  plot_experiments.py       Figuras del cruce (mapas de calor y barras)
  plot_curves.py            Figura de la curva de few-shot
  plot_hypotheses.py        Figuras de las hipótesis
human_eval/
  human_vs_generated/       Evaluación ciega: generadas vs referencias humanas
  generated_vs_generated/   Evaluación ciega: dos configuraciones generadas
configs/                  Un JSON por modelo (config_gemma, config_llama, config_mistral)
dataset/                  Corpus y utilidades
  dataset_stats.py          Estadísticas del corpus
  ASOHMO/spanish/           Corpus (test, train, dev)
outputs/                  Resultados del cruce, un directorio por corrida
outputs_curves/           Resultados de la curva de few-shot (un curve_summary.csv por modelo)
reports/                  Reportes de analysis/compare_*.py y human_eval/*/analyze_*.py
```

## Instalación

```bash
pip install -r requirements.txt
```

- La generación requiere **GPU**. En CPU corre, pero es muy lento.
- Modelos *gated* de HuggingFace (p. ej. Llama): aceptar la licencia en la web y
  `export HF_TOKEN=hf_...` (o `huggingface-cli login`).
- El análisis (`analysis/`, `human_eval/`) solo necesita `pandas`, `numpy` y
  `matplotlib`: se puede reproducir sin GPU a partir de `outputs/`.

## Flujo de los experimentos

Todos los comandos se ejecutan desde la raíz del repo.

```bash
# 1. Generación + métricas automáticas (sin juez). Resumible: saltea las corridas
#    que ya tienen summary.csv; --force las vuelve a correr.
python run_cross.py --models gemma,llama,mistral
python run_curves.py --models gemma,llama,mistral
# Smoke test: python run_cross.py --models gemma --prompt_types zero_shot --max_samples 2

# 2. Juez 1 (puntaje de calidad) sobre cada corrida generada.
export LLM_JUDGE_API_KEY=<token>
python -m cn_pipeline.judge_results --config configs/config_gemma.json \
  --run_dir outputs/gemma-4-12B-it/gemma-4-12B-it_spanish_all_no-strategy_seed42 --resume

# 3. Juez 2 (tasa de preferencia) sobre cada corrida generada.
python validate_judge.py paircompare \
  --run_dir outputs/gemma-4-12B-it/gemma-4-12B-it_spanish_all_no-strategy_seed42
```

Una corrida individual, con el juez 1 en el mismo paso, se lanza con
`python -m cn_pipeline.pipeline --config configs/config_gemma.json`
(`--skip_judge` para omitirlo; `--help` lista todos los overrides).

## Configuración

Configs en `configs/*.json`, un JSON por modelo. Campos principales:
`model_name`, `prompt_types` (técnicas, ver `cn_pipeline/prompts.py`),
`cn_strategy` (`""` | `a` | `b` | `c` | `*_no_info`), `use_extra_info`
(`""` | `collective` | `premises` | `all`), `fewshot_examples`, `seed`,
`max_samples` y `quantization` (`null` | `"8bit"`).

Información argumentativa que se anexa al tweet en cada configuración:

| Configuración | Componentes |
| --- | --- |
| `all`, tipo `a` | colectivo, propiedad, justificación, conclusión y pivote |
| `collective`, tipo `b` | colectivo y propiedad |
| `premises`, tipo `c` | justificación, conclusión y pivote |
| `no-info`, `*_no_info` | ninguno |

En las corridas con tipo (`cn_strategy` no vacío) el tipo determina la
información y `use_extra_info` se ignora; además, solo se usan como ejemplos y
referencias las contra-narrativas de ese tipo.

## Salidas

`outputs/<modelo>/<run_id>/`, con `<run_id>` = `<modelo>_<idioma>_<info>_<cn-strategy>_seed<seed>`

- `results.csv`: una fila por `<tweet, técnica>` con la generación, las métricas
  automáticas (BLEU, ROUGE-1/2/L, BERT-F1), las columnas `judge_*` del juez 1
  (`judge_promedio` es el puntaje de calidad) y `judge2_*` del juez 2.
- `summary.csv`: promedios por técnica (`judge2_gen_rate` es la tasa de preferencia).
- `config.json`: configuración usada (reproducibilidad).
- `anecdotal.txt`: volcado legible (ignorado por git).

`outputs_curves/<modelo>/<run_id>_fs<N>/` tiene la misma estructura, un
directorio por cantidad de ejemplos.

## Notas

- El corpus de `dataset/` proviene de
  [ConeasDataset/CONEAS](https://github.com/ConeasDataset/CONEAS): es una copia
  del subconjunto `dataset/ASOHMO/spanish` (commit `071003ca`).
- El parser del corpus y la inyección de información argumentativa se adaptan de
  [DamiFur/counter-narratives-generation](https://github.com/DamiFur/counter-narratives-generation).
