# EDA preliminar: gtfs_rio-de-janeiro/stops.txt

## Resumo
- Linhas analisadas: 7683
- Colunas: 13
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (7/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (5/10)
- Tags detectadas: spatial|temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| stop_lon | 13 | alta | numeric | 0.00 | 0.9751 | spatial|transport | baixo missing | tipo numeric | sinal espacial | sinal operacional de transporte |
| stop_lat | 13 | alta | numeric | 0.00 | 0.9505 | spatial|transport | baixo missing | tipo numeric | sinal espacial | sinal operacional de transporte |
| stop_id | 10 | media | text | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| stop_name | 7 | media | text | 0.00 | 0.6803 | transport | baixo missing | sinal operacional de transporte |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - stop_code (93.09%)
  - stop_desc (94.09%)
  - stop_timezone (100.00%)
  - platform_code (93.64%)
  - stop_url (100.00%)
  - parent_station (93.38%)
  - zone_id (100.00%)
  - wheelchair_boarding (100.00%)
- Baixo sinal para modelagem (prioridade baixa):
  - location_type (score=6)
  - stop_code (score=1)
  - stop_desc (score=1)
  - stop_timezone (score=1)
  - platform_code (score=-1)
  - stop_url (score=-2)
  - parent_station (score=-3)
  - zone_id (score=-4)
  - wheelchair_boarding (score=-6)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| stop_lon | stop_lat | 0.2327 |
| stop_lat | location_type | -0.0656 |
| stop_lon | location_type | -0.0566 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.