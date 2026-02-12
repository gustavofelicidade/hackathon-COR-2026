# EDA preliminar: Paradas.csv

## Resumo
- Linhas analisadas: 7679
- Colunas: 14
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (7/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (5/10)
- Tags detectadas: spatial|temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| stop_id | 10 | media | text | 0.00 | 1.0000 | transport | baixo missing | sinal operacional de transporte | boa candidata a chave de jo... |
| fid | 9 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join | chave quase un... |
| X | 7 | media | numeric | 0.00 | 1.0000 | spatial | baixo missing | tipo numeric | sinal espacial | cardinalidade muito alta |
| Y | 7 | media | numeric | 0.00 | 0.9999 | spatial | baixo missing | tipo numeric | sinal espacial | cardinalidade muito alta |
| stop_name | 7 | media | text | 0.00 | 0.6808 | transport | baixo missing | sinal operacional de transporte |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - stop_code (93.07%)
  - stop_desc (94.08%)
  - stop_timezone (100.00%)
  - platform_code (93.62%)
  - stop_url (100.00%)
  - parent_station (93.36%)
  - zone_id (100.00%)
  - wheelchair_boarding (100.00%)
- Baixo sinal para modelagem (prioridade baixa):
  - location_type (score=6)
  - stop_code (score=1)
  - stop_desc (score=1)
  - stop_timezone (score=1)
  - platform_code (score=-1)
  - stop_url (score=-2)
  - parent_station (score=-3)
  - zone_id (score=-4)
  - wheelchair_boarding (score=-6)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| fid | X | -0.6472 |
| fid | location_type | 0.2228 |
| X | Y | 0.2111 |
| fid | Y | -0.1847 |
| Y | location_type | -0.0644 |
| X | location_type | -0.0570 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.