# EDA preliminar: gtfs_rio-de-janeiro/trips.txt

## Resumo
- Linhas analisadas: 16833
- Colunas: 7
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (5/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (3/10)
- Tags detectadas: spatial|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| direction_id | 12 | alta | numeric | 0.00 | 0.0001 | transport | baixo missing | tipo numeric | sinal operacional de transporte | boa candidat... |
| route_id | 11 | alta | categorical | 0.00 | 0.0295 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de join |
| trip_id | 10 | media | text | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| shape_id | 10 | media | categorical | 0.00 | 0.0575 | spatial | baixo missing | sinal espacial | boa candidata a chave de join |
| service_id | 10 | media | categorical | 0.00 | 0.0002 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| trip_short_name | 9 | media | categorical | 0.00 | 0.0295 | transport | baixo missing | sinal operacional de transporte |
| trip_headsign | 9 | media | categorical | 0.00 | 0.0118 | transport | baixo missing | sinal operacional de transporte |

## Colunas para limpeza/validacao
- Sem alertas principais.

## Correlacoes numericas (absolutas)
- Menos de 2 colunas numericas com correlacao calculavel.

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.