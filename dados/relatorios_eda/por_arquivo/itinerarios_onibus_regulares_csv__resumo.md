# EDA preliminar: Itinerarios_onibus_Regulares.csv

## Resumo
- Linhas analisadas: 989
- Colunas: 12
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): forte (9/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (7/10)
- Tags detectadas: impact|spatial|temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| direcao | 10 | media | numeric | 0.00 | 0.0020 | transport | baixo missing | tipo numeric | sinal operacional de transporte |
| fid | 9 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join | chave quase un... |
| shape_id | 9 | media | text | 0.00 | 1.0000 | spatial | baixo missing | sinal espacial | boa candidata a chave de join | chave quase ... |
| SHAPE__Length | 7 | media | numeric | 0.00 | 0.9899 | spatial | baixo missing | tipo numeric | sinal espacial | cardinalidade muito alta |
| servico | 7 | media | text | 0.00 | 0.5167 | transport | baixo missing | sinal operacional de transporte |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - data_inicio (100.00%)
  - descricao_desvio (100.00%)
  - data_fim (100.00%)
- Baixo sinal para modelagem (prioridade baixa):
  - extensao (score=6)
  - destino (score=5)
  - consorcio (score=5)
  - tipo_rota (score=5)
  - data_inicio (score=-3)
  - descricao_desvio (score=-3)
  - data_fim (score=-3)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| SHAPE__Length | extensao | 1.0000 |
| direcao | fid | -0.0688 |
| direcao | SHAPE__Length | 0.0223 |
| direcao | extensao | 0.0223 |
| fid | SHAPE__Length | -0.0038 |
| fid | extensao | -0.0038 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.