# EDA preliminar: gtfs_rio-de-janeiro/fare_rules.txt

## Resumo
- Linhas analisadas: 494
- Colunas: 3
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (3/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (1/10)
- Tags detectadas: transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| route_id | 10 | media | text | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| fare_id | 7 | media | categorical | 0.00 | 0.0263 | - | baixo missing | boa candidata a chave de join |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - agency_id (94.13%)
- Baixo sinal para modelagem (prioridade baixa):
  - agency_id (score=5)

## Correlacoes numericas (absolutas)
- Menos de 2 colunas numericas com correlacao calculavel.

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.