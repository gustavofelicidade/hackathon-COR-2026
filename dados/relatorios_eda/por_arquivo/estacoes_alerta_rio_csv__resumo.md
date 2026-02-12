# EDA preliminar: Estacoes_Alerta_Rio.csv

## Resumo
- Linhas analisadas: 33
- Colunas: 6
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (2/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (2/10)
- Tags detectadas: spatial

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| X | 9 | media | numeric | 0.00 | 1.0000 | spatial | baixo missing | tipo numeric | sinal espacial |
| Y | 9 | media | numeric | 0.00 | 1.0000 | spatial | baixo missing | tipo numeric | sinal espacial |
| cod | 8 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join |
| endereço | 8 | media | categorical | 0.00 | 0.9697 | spatial | baixo missing | sinal espacial |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - objectid_1 (score=6)
  - est (score=5)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| X | cod | -0.4390 |
| X | objectid_1 | 0.3798 |
| cod | objectid_1 | -0.2206 |
| Y | objectid_1 | -0.2106 |
| X | Y | 0.0777 |
| Y | cod | -0.0385 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.