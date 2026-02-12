# EDA preliminar: gtfs_rio-de-janeiro/calendar.txt

## Resumo
- Linhas analisadas: 3
- Colunas: 10
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (5/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (3/10)
- Tags detectadas: temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| service_id | 11 | alta | categorical | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de join |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - monday (score=6)
  - tuesday (score=6)
  - wednesday (score=6)
  - thursday (score=6)
  - friday (score=6)
  - saturday (score=6)
  - sunday (score=6)
  - start_date (score=3)
  - end_date (score=3)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| monday | tuesday | 1.0000 |
| monday | wednesday | 1.0000 |
| monday | thursday | 1.0000 |
| monday | friday | 1.0000 |
| tuesday | wednesday | 1.0000 |
| tuesday | thursday | 1.0000 |
| tuesday | friday | 1.0000 |
| wednesday | thursday | 1.0000 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.