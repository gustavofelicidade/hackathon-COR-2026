# EDA preliminar: gtfs_rio-de-janeiro/agency.txt

## Resumo
- Linhas analisadas: 5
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
| agency_id | 12 | alta | numeric | 0.00 | 1.0000 | transport | baixo missing | tipo numeric | sinal operacional de transporte | boa candidat... |
| agency_name | 9 | media | categorical | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte |
| agency_url | 9 | media | categorical | 0.00 | 0.4000 | transport | baixo missing | sinal operacional de transporte |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - agency_timezone (score=6)
  - agency_lang (score=3)

## Correlacoes numericas (absolutas)
- Menos de 2 colunas numericas com correlacao calculavel.

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.