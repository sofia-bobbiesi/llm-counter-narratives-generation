# Evaluación humana — resumen

## Datos

- Envíos: 4 | Evaluadores: 4 | Votos válidos: 200
- Votos descartados (elección inválida): 0

## Resultados agregados

| Métrica | Valor |
| --- | --- |
| human_gen_rate (votos) | 0.690 |
| human_gen_rate (sin empates) | 0.821 (IC95% 0.757–0.872) |
| binomial vs 0.5 (dos colas) | p = 0.0000 |
| mayoría por ítem = generated | 0.840 |
| acuerdo con juez 2 (mayoría por ítem) | 0.840 |
| Spearman judge_promedio × gen_rate por ítem | 0.175 |
| Kappa de Fleiss (G/H/E) | -0.002 |
| Sesgo de posición (A entre no-empates) | 0.464 |

## Por técnica

| técnica | ítems | gen_rate media | votos empate |
| --- | --- | --- | --- |
| tam | 7 | 0.786 | 4 |
| zero_shot | 18 | 0.722 | 10 |
| system_message | 4 | 0.688 | 2 |
| care | 11 | 0.659 | 9 |
| super_prompt | 7 | 0.643 | 4 |
| one_shot | 2 | 0.500 | 2 |
| few_shot | 1 | 0.500 | 1 |

## Por experimento

| experimento | ítems | gen_rate media |
| --- | --- | --- |
| no-info_c | 9 | 0.750 |
| no-info_a | 1 | 0.750 |
| premises_no-strategy | 5 | 0.750 |
| no-info_c_no_info | 8 | 0.719 |
| no-info_no-strategy | 4 | 0.688 |
| collective_no-strategy | 4 | 0.688 |
| all_no-strategy | 6 | 0.667 |
| no-info_a_no_info | 6 | 0.625 |
| no-info_b_no_info | 2 | 0.625 |
| no-info_b | 5 | 0.600 |

## Por ítem

| ítem | gen | hum | emp | mayoría | juez1 |
| --- | --- | --- | --- | --- | --- |
| 1 | 3 | 0 | 1 | generated | 1.00 |
| 2 | 3 | 1 | 0 | generated | 0.92 |
| 3 | 4 | 0 | 0 | generated | 1.00 |
| 4 | 3 | 1 | 0 | generated | 0.92 |
| 5 | 3 | 0 | 1 | generated | 0.92 |
| 6 | 3 | 1 | 0 | generated | 1.00 |
| 7 | 3 | 1 | 0 | generated | 0.92 |
| 8 | 3 | 0 | 1 | generated | 0.92 |
| 9 | 2 | 1 | 1 | generated | 0.92 |
| 10 | 2 | 1 | 1 | generated | 1.00 |
| 11 | 3 | 1 | 0 | generated | 1.00 |
| 12 | 2 | 1 | 1 | generated | 0.92 |
| 13 | 4 | 0 | 0 | generated | 1.00 |
| 14 | 3 | 0 | 1 | generated | 0.92 |
| 15 | 3 | 1 | 0 | generated | 1.00 |
| 16 | 3 | 0 | 1 | generated | 1.00 |
| 17 | 4 | 0 | 0 | generated | 1.00 |
| 18 | 3 | 1 | 0 | generated | 1.00 |
| 19 | 2 | 1 | 1 | generated | 0.92 |
| 20 | 3 | 0 | 1 | generated | 1.00 |
| 21 | 0 | 2 | 2 | tie | 0.92 |
| 22 | 1 | 2 | 1 | human | 1.00 |
| 23 | 4 | 0 | 0 | generated | 1.00 |
| 24 | 4 | 0 | 0 | generated | 1.00 |
| 25 | 4 | 0 | 0 | generated | 1.00 |
| 26 | 3 | 0 | 1 | generated | 1.00 |
| 27 | 3 | 1 | 0 | generated | 1.00 |
| 28 | 1 | 0 | 3 | tie | 1.00 |
| 29 | 2 | 1 | 1 | generated | 1.00 |
| 30 | 1 | 1 | 2 | tie | 1.00 |
| 31 | 3 | 0 | 1 | generated | 0.92 |
| 32 | 1 | 1 | 2 | tie | 1.00 |
| 33 | 4 | 0 | 0 | generated | 1.00 |
| 34 | 2 | 2 | 0 | tie | 1.00 |
| 35 | 3 | 0 | 1 | generated | 1.00 |
| 36 | 3 | 1 | 0 | generated | 1.00 |
| 37 | 4 | 0 | 0 | generated | 1.00 |
| 38 | 4 | 0 | 0 | generated | 1.00 |
| 39 | 3 | 0 | 1 | generated | 0.92 |
| 40 | 3 | 0 | 1 | generated | 1.00 |
| 41 | 3 | 1 | 0 | generated | 1.00 |
| 42 | 3 | 0 | 1 | generated | 1.00 |
| 43 | 1 | 1 | 2 | tie | 1.00 |
| 44 | 2 | 1 | 1 | generated | 1.00 |
| 45 | 4 | 0 | 0 | generated | 1.00 |
| 46 | 1 | 2 | 1 | human | 1.00 |
| 47 | 3 | 1 | 0 | generated | 1.00 |
| 48 | 2 | 1 | 1 | generated | 1.00 |
| 49 | 4 | 0 | 0 | generated | 1.00 |
| 50 | 3 | 1 | 0 | generated | 1.00 |
