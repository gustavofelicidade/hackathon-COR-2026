# EDA preliminar: gtfs_rio-de-janeiro/routes.txt

## Resumo
- Linhas analisadas: 497
- Colunas: 9
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (3/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (1/10)
- Tags detectadas: transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| agency_id | 12 | alta | numeric | 0.00 | 0.0101 | transport | baixo missing | tipo numeric | sinal operacional de transporte | boa candidat... |
| route_id | 10 | media | text | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| route_type | 10 | media | numeric | 0.00 | 0.0060 | transport | baixo missing | tipo numeric | sinal operacional de transporte |
| route_color | 9 | media | categorical | 0.00 | 0.0262 | transport | baixo missing | sinal operacional de transporte |
| route_text_color | 9 | media | categorical | 0.00 | 0.0060 | transport | baixo missing | sinal operacional de transporte |
| route_long_name | 7 | media | text | 0.00 | 0.7042 | transport | baixo missing | sinal operacional de transporte |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - fare_id (93.36%)
- Baixo sinal para modelagem (prioridade baixa):
  - route_short_name (score=5)
  - route_desc (score=4)
  - fare_id (score=1)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| agency_id | route_type | -0.0380 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.