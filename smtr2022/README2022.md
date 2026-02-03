# Predição de Chegada BRT - SMTR

Este repositório é relativo ao projeto parceria da UFRJ Analytica e Secretaria Municipal de Transportes do Rio de Janeiro.

## Estrutura

* **Notebooks:** Possuem nossas análises exploratórias para a criação dos códigos implementados. Ou seja, em teoria são os mesmos códigos utilizados em 'Codigos' mas com explicações passo a passo.
* **Notebooks Antigos:** Nossas antigas análise exploratórias.
* **Codigos:** Nossos códigos que serão utilizados na prática.
    * **Preprocessamento:** Arquivos que consomem dados dos arquivos brt gtfs e também do BigQuery, transformam e salvam em 'Dados' para uso posterior. Exemplos: unificacao dos dados de stops; coleta dos dados de registros historicos e tratamento; transformacao dos dados de registros para obter o delta tempo de cada trecho.
    * **Predicao:** Nossos modelos de predição.
    * **main.py:** Atualmente define nossa pipeline...
* **Dados:** Guarda todos os dados utilizados separados por suas categorias.

