# EDA preliminar: Sub_Bacias_Hidrogaficas.csv

## Resumo
- Linhas analisadas: 55
- Colunas: 8
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (2/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (2/10)
- Tags detectadas: spatial

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| shape_Length | 9 | media | numeric | 0.00 | 1.0000 | spatial | baixo missing | tipo numeric | sinal espacial |
| shape_Area | 9 | media | numeric | 0.00 | 1.0000 | spatial | baixo missing | tipo numeric | sinal espacial |
| objectid | 8 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - shi_cd (score=6)
  - shi_ar (score=6)
  - shi_nm_macro (score=5)
  - shi_nm (score=5)
  - shi_version (score=0)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| shape_Area | shi_ar | 0.9980 |
| shape_Length | shape_Area | 0.8831 |
| shape_Length | shi_ar | 0.8829 |
| objectid | shi_cd | 0.7921 |
| shape_Length | shi_cd | -0.2125 |
| shi_cd | shi_ar | -0.0922 |
| shape_Length | objectid | -0.0902 |
| shape_Area | shi_cd | -0.0897 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.