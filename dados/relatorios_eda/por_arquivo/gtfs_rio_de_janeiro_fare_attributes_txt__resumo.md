# EDA preliminar: gtfs_rio-de-janeiro/fare_attributes.txt

## Resumo
- Linhas analisadas: 13
- Colunas: 7
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (3/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (1/10)
- Tags detectadas: transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| agency_id | 12 | alta | numeric | 0.00 | 0.3846 | transport | baixo missing | tipo numeric | sinal operacional de transporte | boa candidat... |
| fare_id | 7 | media | categorical | 0.00 | 1.0000 | - | baixo missing | boa candidata a chave de join |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - price (score=6)
  - payment_method (score=6)
  - transfers (score=5)
  - currency_type (score=-1)
  - transfer_duration (score=-3)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| agency_id | payment_method | -1.0000 |
| price | transfers | -0.9463 |
| agency_id | price | 0.2429 |
| price | payment_method | -0.2429 |
| agency_id | transfers | 0.0965 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.