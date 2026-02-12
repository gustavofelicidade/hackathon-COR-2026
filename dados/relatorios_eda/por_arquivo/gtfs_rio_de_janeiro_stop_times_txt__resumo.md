# EDA preliminar: gtfs_rio-de-janeiro/stop_times.txt

## Resumo
- Linhas analisadas: 250000
- Colunas: 8
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: sim
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (7/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (5/10)
- Tags detectadas: spatial|temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| trip_id | 11 | alta | categorical | 0.00 | 0.0162 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de join |
| stop_sequence | 10 | media | numeric | 0.00 | 0.0006 | transport | baixo missing | tipo numeric | sinal operacional de transporte |
| shape_dist_traveled | 9 | media | numeric | 0.00 | 0.1793 | spatial | baixo missing | tipo numeric | sinal espacial |
| arrival_time | 9 | media | gtfs_time | 0.00 | 0.0972 | temporal | baixo missing | tipo gtfs_time | sinal temporal |
| departure_time | 9 | media | gtfs_time | 0.00 | 0.0972 | temporal | baixo missing | tipo gtfs_time | sinal temporal |
| stop_id | 9 | media | text | 0.00 | 0.0281 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de join |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - stop_headsign (99.51%)
- Baixo sinal para modelagem (prioridade baixa):
  - timepoint (score=3)
  - stop_headsign (score=2)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| stop_sequence | shape_dist_traveled | 0.8638 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.