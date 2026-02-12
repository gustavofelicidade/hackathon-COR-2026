# EDA preliminar: gtfs_rio-de-janeiro/calendar_dates.txt

## Resumo
- Linhas analisadas: 30
- Colunas: 3
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (5/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (3/10)
- Tags detectadas: temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| service_id | 11 | alta | categorical | 0.00 | 0.0667 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de join |
| date | 9 | media | numeric | 0.00 | 0.5000 | temporal | baixo missing | tipo numeric | sinal temporal |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - exception_type (score=6)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| date | exception_type | 0.0000 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.