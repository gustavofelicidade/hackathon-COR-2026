# EDA preliminar: gtfs_rio-de-janeiro/shapes.txt

## Resumo
- Linhas analisadas: 362461
- Colunas: 5
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (2/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (2/10)
- Tags detectadas: spatial

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| shape_dist_traveled | 9 | media | numeric | 0.00 | 0.9061 | spatial | baixo missing | tipo numeric | sinal espacial |
| shape_pt_lon | 9 | media | numeric | 0.00 | 0.1078 | spatial | baixo missing | tipo numeric | sinal espacial |
| shape_pt_lat | 9 | media | numeric | 0.00 | 0.0762 | spatial | baixo missing | tipo numeric | sinal espacial |
| shape_pt_sequence | 9 | media | numeric | 0.00 | 0.0029 | spatial | baixo missing | tipo numeric | sinal espacial |
| shape_id | 9 | media | categorical | 0.00 | 0.0027 | spatial | baixo missing | sinal espacial | boa candidata a chave de join | pouca variac... |

## Colunas para limpeza/validacao
- Sem alertas principais.

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| shape_dist_traveled | shape_pt_sequence | 0.9067 |
| shape_pt_lon | shape_pt_lat | 0.2163 |
| shape_pt_lat | shape_pt_sequence | -0.1231 |
| shape_dist_traveled | shape_pt_lon | -0.1174 |
| shape_dist_traveled | shape_pt_lat | -0.0781 |
| shape_pt_lon | shape_pt_sequence | -0.0573 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.