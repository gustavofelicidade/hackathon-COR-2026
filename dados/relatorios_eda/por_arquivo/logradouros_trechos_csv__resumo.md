# EDA preliminar: Logradouros_trechos.csv

## Resumo
- Linhas analisadas: 132112
- Colunas: 23
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (6/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (6/10)
- Tags detectadas: impact|spatial|temporal

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| cod_trecho | 12 | alta | numeric | 0.00 | 0.9999 | spatial | baixo missing | tipo numeric | sinal espacial | boa candidata a chave de join... |
| cod_bairro | 11 | alta | numeric | 0.29 | 0.0013 | spatial | baixo missing | tipo numeric | sinal espacial | boa candidata a chave de join |
| objectid | 9 | media | numeric | 0.00 | 1.0000 | - | baixo missing | tipo numeric | boa candidata a chave de join | chave quase un... |
| velocidade_regulamentada | 9 | media | numeric | 0.14 | 0.0001 | impact | baixo missing | tipo numeric | possivel variavel de impacto |
| last_edited_date | 8 | media | categorical | 0.00 | 0.0065 | temporal | baixo missing | sinal temporal |
| cod_tipo_logra | 8 | media | numeric | 0.65 | 0.0004 | - | baixo missing | tipo numeric | boa candidata a chave de join |
| bairro | 7 | media | categorical | 0.29 | 0.0013 | spatial | baixo missing | sinal espacial | pouca variacao informacional |
| cod_nobreza | 7 | media | numeric | 16.68 | 0.0009 | - | missing moderado | tipo numeric | boa candidata a chave de join |

## Colunas para limpeza/validacao
- Missing >= 80%:
  - nobreza (87.23%)
  - preposicao (88.69%)
- Baixo sinal para modelagem (prioridade baixa):
  - cl (score=6)
  - nome_mapa (score=6)
  - tipo_trecho (score=6)
  - tipo_logra_abr (score=4)
  - tipo_logra_ext (score=4)
  - oneway (score=4)
  - completo (score=3)
  - nome_parcial (score=3)
  - hierarquia (score=3)
  - np_fin_par (score=3)
  - np_ini_par (score=3)
  - np_fin_imp (score=3)
  - np_ini_imp (score=3)
  - nobreza (score=1)
  - preposicao (score=1)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| np_fin_par | np_ini_par | 0.9589 |
| np_fin_imp | np_ini_imp | 0.9193 |
| np_fin_par | np_ini_imp | 0.5897 |
| np_fin_par | np_fin_imp | 0.5802 |
| np_ini_par | np_ini_imp | 0.5702 |
| np_ini_par | np_fin_imp | 0.5487 |
| velocidade_regulamentada | cl | -0.5222 |
| cod_tipo_logra | np_ini_imp | -0.2944 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.