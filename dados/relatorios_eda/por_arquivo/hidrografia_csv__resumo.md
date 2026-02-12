# EDA preliminar: Hidrografia.csv

## Resumo
- Linhas analisadas: 3663
- Colunas: 17
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): moderado (5/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): moderado (7/10)
- Tags detectadas: spatial|temporal|weather

## Features recomendadas (alta/media)
| coluna | score | prioridade | tipo | missing_% | unique_ratio | tags | observacoes |
|---|---:|---|---|---:|---:|---|---|
| cod_hidro | 13 | alta | numeric | 32.49 | 0.1324 | spatial|weather | tipo numeric | sinal espacial | sinal de chuva/hidrologia | boa candidata a c... |
| meio_ambientegisadminHidrografiafid | 11 | alta | numeric | 0.00 | 1.0000 | spatial|weather | baixo missing | tipo numeric | sinal espacial | sinal de chuva/hidrologia | c... |
| hidro_foz | 11 | alta | numeric | 32.90 | 0.0505 | spatial|weather | tipo numeric | sinal espacial | sinal de chuva/hidrologia |
| cod_bairro | 10 | media | numeric | 17.28 | 0.0311 | spatial | missing moderado | tipo numeric | sinal espacial | boa candidata a chave de join |
| nom_hidro | 10 | media | categorical | 32.49 | 0.0945 | spatial|weather | sinal espacial | sinal de chuva/hidrologia |
| last_edited_date | 7 | media | categorical | 0.00 | 0.0014 | temporal | baixo missing | sinal temporal | pouca variacao informacional |
| st_lengthshape | 7 | media | numeric | 0.06 | 0.9975 | spatial | baixo missing | tipo numeric | sinal espacial | cardinalidade muito alta |
| nom_bairro | 7 | media | categorical | 17.28 | 0.0311 | spatial | missing moderado | sinal espacial |

## Colunas para limpeza/validacao
- Baixo sinal para modelagem (prioridade baixa):
  - compriment (score=6)
  - ap (score=6)
  - rp (score=6)
  - coberto (score=4)
  - last_edited_user (score=4)
  - gerencia (score=4)
  - globalid (score=1)
  - created_date (score=1)
  - created_user (score=-2)

## Correlacoes numericas (absolutas)
| coluna_a | coluna_b | correlacao |
|---|---|---:|
| st_lengthshape | compriment | 0.9958 |
| ap | rp | 0.9938 |
| cod_bairro | rp | 0.9461 |
| cod_bairro | ap | 0.9460 |
| meio_ambientegisadminHidrografiafid | rp | -0.6780 |
| meio_ambientegisadminHidrografiafid | ap | -0.6712 |
| meio_ambientegisadminHidrografiafid | cod_bairro | -0.6212 |
| cod_hidro | hidro_foz | 0.3029 |

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.