# Evaluación humana — configuraciones

Cada configuración se representa con su mejor técnica según el juez 1, así que el contraste mide  *configuración + mejor técnica*.

## Datos

- Envíos: 4 | Evaluadores: 4 | Votos válidos: 200
- Votos descartados (elección inválida): 0

## Por contraste

| contraste | ítems | técnica focal | técnica base | votos focal | votos base | empates | tasa focal (sin empates) | IC95% | p |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- | ---: |
| a vs a_no_info | 9 | tam | tam | 16 | 18 | 2 | 0.471 | 0.315–0.633 | 0.8642 |
| all vs no-info | 9 | few_shot | care | 16 | 15 | 5 | 0.516 | 0.348–0.680 | 1.0000 |
| b vs b_no_info | 8 | care | care | 12 | 14 | 6 | 0.462 | 0.288–0.645 | 0.8450 |
| c vs c_no_info | 8 | zero_shot | tam | 15 | 12 | 5 | 0.556 | 0.373–0.724 | 0.7011 |
| collective vs no-info | 8 | care | care | 14 | 9 | 9 | 0.609 | 0.408–0.778 | 0.4049 |
| premises vs no-info | 8 | few_shot | care | 17 | 12 | 3 | 0.586 | 0.407–0.745 | 0.4583 |

## Por configuración

| configuración | ítems | victorias | derrotas | empates | tasa de victoria | IC95% |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| a | 9 | 16 | 18 | 2 | 0.471 | 0.315–0.633 |
| a_no_info | 9 | 18 | 16 | 2 | 0.529 | 0.367–0.685 |
| all | 9 | 16 | 15 | 5 | 0.516 | 0.348–0.680 |
| b | 8 | 12 | 14 | 6 | 0.462 | 0.288–0.645 |
| b_no_info | 8 | 14 | 12 | 6 | 0.538 | 0.355–0.712 |
| c | 8 | 15 | 12 | 5 | 0.556 | 0.373–0.724 |
| c_no_info | 8 | 12 | 15 | 5 | 0.444 | 0.276–0.627 |
| collective | 8 | 14 | 9 | 9 | 0.609 | 0.408–0.778 |
| no-info | 25 | 36 | 47 | 17 | 0.434 | 0.332–0.541 |
| premises | 8 | 17 | 12 | 3 | 0.586 | 0.407–0.745 |

## Sesgo de posición y acuerdo

| Métrica | Valor |
| --- | --- |
| Votos A entre no empates | 0.618 |
| Kappa de Fleiss (focal/base/empate) | 0.046 |
| Acuerdo con el juez 1 (mayoría por ítem) | 0.692 (13 ítems) |
| Spearman Δjuez1 × tasa focal por ítem | 0.548 |

## Longitud

| Estrato por signo | ítems | votos | tasa focal | IC95% |
| --- | ---: | ---: | ---: | --- |
| focal más larga | 14 | 47 | 0.362 | 0.240–0.505 |
| igual longitud | 2 | 7 | 0.571 | 0.250–0.842 |
| focal más corta | 34 | 116 | 0.595 | 0.504–0.680 |

| Estrato por magnitud | ítems | votos | tasa focal | IC95% |
| --- | ---: | ---: | ---: | --- |
| \|Δ\| ≤ 15 | 25 | 83 | 0.566 | 0.459–0.668 |
| \|Δ\| > 15 | 25 | 87 | 0.494 | 0.392–0.597 |

## Por ítem

| ítem | contraste | config focal | config base | votos focal | votos base | empates | mayoría | juez1 focal | juez1 base |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 1 | all vs no-info | all | no-info | 1 | 3 | 0 | baseline | 0.917 | 0.917 |
| 2 | a vs a_no_info | a | a_no_info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 3 | all vs no-info | all | no-info | 2 | 1 | 1 | focal | 0.917 | 0.917 |
| 4 | a vs a_no_info | a | a_no_info | 1 | 2 | 1 | baseline | 0.917 | 0.917 |
| 5 | all vs no-info | all | no-info | 3 | 1 | 0 | focal | 0.917 | 0.917 |
| 6 | premises vs no-info | premises | no-info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 7 | c vs c_no_info | c | c_no_info | 4 | 0 | 0 | focal | 1.000 | 1.000 |
| 8 | collective vs no-info | collective | no-info | 2 | 1 | 1 | focal | 0.917 | 0.583 |
| 9 | premises vs no-info | premises | no-info | 3 | 1 | 0 | focal | 0.917 | 0.917 |
| 10 | premises vs no-info | premises | no-info | 1 | 2 | 1 | baseline | 0.833 | 0.833 |
| 11 | premises vs no-info | premises | no-info | 1 | 2 | 1 | baseline | 0.917 | 0.917 |
| 12 | b vs b_no_info | b | b_no_info | 1 | 3 | 0 | baseline | 1.000 | 0.917 |
| 13 | collective vs no-info | collective | no-info | 2 | 1 | 1 | focal | 0.917 | 0.917 |
| 14 | all vs no-info | all | no-info | 0 | 3 | 1 | baseline | 0.917 | 0.917 |
| 15 | c vs c_no_info | c | c_no_info | 1 | 2 | 1 | baseline | 1.000 | 0.917 |
| 16 | premises vs no-info | premises | no-info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 17 | a vs a_no_info | a | a_no_info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 18 | b vs b_no_info | b | b_no_info | 2 | 1 | 1 | focal | 0.917 | 0.917 |
| 19 | all vs no-info | all | no-info | 2 | 1 | 1 | focal | 0.917 | 0.667 |
| 20 | premises vs no-info | premises | no-info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 21 | a vs a_no_info | a | a_no_info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 22 | b vs b_no_info | b | b_no_info | 1 | 1 | 2 | tie | 1.000 | 0.917 |
| 23 | b vs b_no_info | b | b_no_info | 3 | 0 | 1 | focal | 0.917 | 0.917 |
| 24 | collective vs no-info | collective | no-info | 2 | 1 | 1 | focal | 0.917 | 0.667 |
| 25 | c vs c_no_info | c | c_no_info | 1 | 3 | 0 | baseline | 1.000 | 0.917 |
| 26 | a vs a_no_info | a | a_no_info | 0 | 4 | 0 | baseline | 0.833 | 0.917 |
| 27 | collective vs no-info | collective | no-info | 0 | 3 | 1 | baseline | 0.917 | 0.917 |
| 28 | a vs a_no_info | a | a_no_info | 4 | 0 | 0 | focal | 0.917 | 0.917 |
| 29 | b vs b_no_info | b | b_no_info | 1 | 3 | 0 | baseline | 0.917 | 0.917 |
| 30 | b vs b_no_info | b | b_no_info | 1 | 1 | 2 | tie | 0.583 | 0.917 |
| 31 | a vs a_no_info | a | a_no_info | 0 | 4 | 0 | baseline | 0.667 | 0.917 |
| 32 | b vs b_no_info | b | b_no_info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 33 | c vs c_no_info | c | c_no_info | 3 | 0 | 1 | focal | 0.917 | 1.000 |
| 34 | c vs c_no_info | c | c_no_info | 0 | 4 | 0 | baseline | 0.917 | 1.000 |
| 35 | collective vs no-info | collective | no-info | 1 | 2 | 1 | baseline | 0.917 | 0.917 |
| 36 | a vs a_no_info | a | a_no_info | 3 | 1 | 0 | focal | 0.917 | 0.917 |
| 37 | b vs b_no_info | b | b_no_info | 1 | 3 | 0 | baseline | 0.917 | 0.917 |
| 38 | c vs c_no_info | c | c_no_info | 2 | 0 | 2 | tie | 0.917 | 0.917 |
| 39 | premises vs no-info | premises | no-info | 2 | 1 | 1 | focal | 0.917 | 0.917 |
| 40 | collective vs no-info | collective | no-info | 2 | 1 | 1 | focal | 0.917 | 0.917 |
| 41 | c vs c_no_info | c | c_no_info | 1 | 2 | 1 | baseline | 0.917 | 1.000 |
| 42 | collective vs no-info | collective | no-info | 3 | 0 | 1 | focal | 0.917 | 0.458 |
| 43 | c vs c_no_info | c | c_no_info | 3 | 1 | 0 | focal | 1.000 | 0.917 |
| 44 | all vs no-info | all | no-info | 3 | 1 | 0 | focal | 0.917 | 0.917 |
| 45 | all vs no-info | all | no-info | 2 | 2 | 0 | tie | 0.917 | 0.917 |
| 46 | all vs no-info | all | no-info | 3 | 0 | 1 | focal | 0.917 | 0.917 |
| 47 | collective vs no-info | collective | no-info | 2 | 0 | 2 | tie | 0.917 | 0.917 |
| 48 | all vs no-info | all | no-info | 0 | 3 | 1 | baseline | 0.917 | 0.917 |
| 49 | a vs a_no_info | a | a_no_info | 2 | 1 | 1 | focal | 1.000 | 1.000 |
| 50 | premises vs no-info | premises | no-info | 4 | 0 | 0 | focal | 0.917 | 0.917 |

## Notas

- La estratificación por longitud usa la mediana de |Δ palabras| como corte; es descriptiva y no controla por otras variables.
