"""Paquete `cn_pipeline`: pipeline de generación de contra-narrativas contra el
discurso de odio mediante técnicas de prompt-engineering.

Módulos:
    config        -- configuración de experimentos (dataclass, loader, CLI).
    prompts       -- biblioteca de prompts (basada en la guía Legal Prompts).
    data          -- carga y preparación del corpus ASOHMO/CONEAS.
    generation    -- carga de modelos, armado de prompts y generación.
    evaluation    -- métricas automáticas (BLEU/ROUGE/BERTScore).
    llm_judge     -- juez 1: LLM-as-judge con rúbrica de cuatro aspectos.
    judge_results -- aplica el juez 1 sobre corridas ya generadas (fase 2).
    pipeline      -- orquestación de un experimento completo.
"""

__version__ = "0.1.0"
