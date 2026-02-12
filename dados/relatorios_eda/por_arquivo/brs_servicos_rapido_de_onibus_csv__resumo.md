# EDA preliminar: BRS_(Servicos rapido de onibus).csv

## Resumo
- Linhas analisadas: 25
- Colunas: 16
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (7/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (5/10)
- Tags detectadas: spatial|temporal|transport

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| nº_faixas | 10 | media | numeric | 0.00 | 0.1200 | transport | baixo missing | tipo numeric | sinal operacional de transporte |
| SHAPE__Length | 9 | media | numeric | 0.00 | 1.0000 | spatial | baixo missing | tipo numeric | sinal espacial |
| início_op | 9 | media | datetime | 0.00 | 0.8800 | temporal | baixo missing | tipo datetime | sinal temporal |
| fid | 8 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join |
| id | 8 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join |
| fim | 8 | media | categorical | 0.00 | 0.8400 | temporal | baixo missing | sinal temporal |
| início | 8 | media | categorical | 0.00 | 0.8000 | temporal | baixo missing | sinal temporal |
| data_da_po | 8 | media | categorical | 8.00 | 0.8000 | temporal | baixo missing | sinal temporal |
| data_de_pu | 7 | media | categorical | 12.00 | 0.7600 | temporal | missing moderado | sinal temporal |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - ext__km_ (score=6)
  - ap (score=6)
  - portaria_s (score=6)
  - vias (score=5)
  - name (score=5)
  - corredor (score=5)
  - fid_ (score=0)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| SHAPE__Length | ext__km_ | 1.0000 |
| fid | id | 0.9777 |
| nº_faixas | fid | -0.5132 |
| nº_faixas | id | -0.4527 |
| fid | ext__km_ | -0.3564 |
| SHAPE__Length | fid | -0.3564 |
| id | ext__km_ | -0.3549 |
| SHAPE__Length | id | -0.3549 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.