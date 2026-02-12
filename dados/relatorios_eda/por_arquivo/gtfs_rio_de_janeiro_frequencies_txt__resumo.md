# EDA preliminar: gtfs_rio-de-janeiro/frequencies.txt

## Resumo
- Linhas analisadas: 16725
- Colunas: 5
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (5/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (3/10)
- Tags detectadas: temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| trip_id | 10 | media | text | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| end_time | 9 | media | gtfs_time | 0.00 | 0.0709 | temporal | baixo missing | tipo gtfs_time | sinal temporal |
| start_time | 9 | media | gtfs_time | 0.00 | 0.0646 | temporal | baixo missing | tipo gtfs_time | sinal temporal |
| headway_secs | 9 | media | numeric | 0.00 | 0.0072 | temporal | baixo missing | tipo numeric | sinal temporal |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - exact_times (score=3)

## Correlacoes numericas (absolutas)
- Menos de 2 colunas numericas com correlacao calculavel.

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.