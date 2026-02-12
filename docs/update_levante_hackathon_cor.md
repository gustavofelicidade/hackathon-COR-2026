# Update do Levante - Perguntas e Opcoes de Solucao (Hackathon COR)

Data de referencia: 2026-02-09  
Base: levantamento do time + EDA em `dados/relatorios_eda/`.

## 1) Perguntas atualizadas (o que devemos resolver)

### 1.1 Pergunta A (Gustavo) - RELEVANCIA: ALTA
Pergunta atualizada:  
Como recomendar, com 30 a 120 minutos de antecedencia, ajustes operacionais no SPPO (desvio, encurtamento, reforco de frota e comunicacao ao usuario) quando houver risco de alagamento/deslizamento/interrupcao, estimando impacto em linhas, paradas e passageiros?

Por que continua forte:
- Endereca diretamente Desafio II e Desafio III.
- Ja possui recorte temporal claro (30 a 120 min).
- Gera decisao operacional concreta (acao recomendada).
- E mensuravel (atraso, confiabilidade, numero de paradas impactadas, severidade de impacto).

Features-base confirmadas pelo EDA:
- GTFS/transporte: `route_id`, `trip_id`, `stop_id`, `shape_id`, `direction_id`, `arrival_time`, `departure_time`, `stop_sequence`, `headway_secs`.
- Espaciais: `stop_lat`, `stop_lon`, `X`, `Y`, `cod_bairro`, `cod_trecho`.
- Chuva/hidrologia: `cod_hidro`, `hidro_foz`, `nom_hidro`, localizacao de estacoes.

Dependencias externas para fechar o problema:
- Chuva observada/previsao em serie temporal (Alerta Rio/API).
- Ocorrencias COR historicas com carimbo de tempo e local.
- GPS em tempo real/historico de onibus (quando liberado no desafio).

---

### 1.2 Pergunta B (Joao Pedro) - RELEVANCIA: ALTA
Pergunta atualizada:  
Dado um estado meteorologico observado ou previsto em uma regiao e janela temporal, qual o impacto esperado (com incerteza) na operacao do SPPO e na viagem A->B em atraso, confiabilidade e probabilidade de desvio?

Por que continua forte:
- Endereca diretamente Desafio III e conecta com Desafio II.
- Entrega visao operador + usuario final.
- Permite mapa de risco explicavel (escala de 0 a 5).
- Escalavel para outros eventos nao meteorologicos (grandes eventos, bloqueios, etc).

Features-base confirmadas pelo EDA:
- `stops.txt` e `stop_times.txt` como espinha dorsal da modelagem operacional.
- `Itinerarios_onibus_Regulares.csv` para direcao/shape por servico.
- `Paradas.csv` e `Logradouros_trechos.csv` para granularidade territorial.

Dependencias externas para fechar o problema:
- Fluxo continuo de chuva e eventos.
- GPS e/ou ocorrencias viarias para rotular impacto real.

---

### 1.3 Pergunta C (Carlos Pereira) - RELEVANCIA: MEDIA (com ajuste)
Pergunta original focava em trafego historico para prever rotas mais rapidas.  
Pergunta ajustada para o edital:  
Como sugerir rotas operacionais mais resilientes para linhas com paradas pre-estabelecidas, minimizando alteracoes de percurso, quando houver risco de impacto por chuva/eventos?

Por que precisa ajuste:
- Sem dados robustos de trafego historico no momento, a versao "rota mais rapida" fica incompleta.
- Com os dados atuais, o foco mais aderente e "rota mais resiliente ao risco" (Desafio II/III), nao apenas velocidade.

Quando vira ALTA relevancia:
- Assim que o GPS historico e ocorrencias temporais estiverem completos para estimar tempo real de deslocamento por trecho.

## 2) O que os dados atuais sustentam agora

Base operacional mais forte (segundo EDA):
- `Itinerarios_onibus_Regulares.csv`
- `gtfs_rio-de-janeiro/stop_times.txt` (amostrado na EDA)
- `gtfs_rio-de-janeiro/stops.txt`
- `Paradas.csv`
- `BRS_(Servicos rapido de onibus).csv`

Base territorial/risco mais forte:
- `Hidrografia.csv`
- `Logradouros_trechos.csv`
- `Estacoes_Alerta_Rio.csv`

Gap principal atual:
- Ainda falta integrar em fluxo continuo: chuva em tempo real/previsao, ocorrencias COR estruturadas por tempo+espaco e GPS de onibus em producao.

## 3) Opcoes de ideia (alinhadas ao edital I, II, III)

### Opcao 1 - Radar de Risco Operacional SPPO (prioridade recomendada)
Alvo do edital:
- Desafio II + Desafio III (core)
- Extensao para Desafio I via indicadores de corredor

Entrega:
- Score de risco por linha, parada e trecho para os proximos 30/60/120 min.
- Previsao de impacto: atraso esperado, confiabilidade e chance de desvio.
- Recomendacao operacional: manter, reforcar, desviar, encurtar, comunicar.

Stack sugerida:
- Backend: FastAPI.
- Modelos: baseline (regras + regressao) e evolucao para Gradient Boosting/XGBoost.
- Frontend: React com mapa e timeline.
- LLM/LangChain: camada de explicabilidade e narrativa operacional, nao motor principal de previsao.

Endpoints exemplo:
- `GET /v1/risk/lines?horizon=30|60|120`
- `GET /v1/risk/stops?bbox=...&horizon=...`
- `GET /v1/impact/od?origem=...&destino=...&horizon=...`
- `POST /v1/recommendations/operations`
- `GET /v1/alerts/public`

Metricas de sucesso:
- MAE/RMSE de atraso previsto.
- AUC/F1 para classificacao de alto risco de desvio/interrupcao.
- Cobertura de alertas uteis (precision operacional).

---

### Opcao 2 - Simulador de Contingencia para Centro de Operacoes
Alvo do edital:
- Desafio II + Desafio III

Entrega:
- Simulacao "e se" para chuva forte em area X por janela Y.
- Estimativa de paradas/linhas impactadas e acoes recomendadas.
- Priorizacao de resposta por severidade e alcance.

Stack sugerida:
- FastAPI para simulacao e servico de cenario.
- React para painel de crise (mapa, ranking de risco, plano de acao).
- LLM opcional para gerar resumo executivo automatico ("situacao atual + sugestao de acao").

Metricas de sucesso:
- Tempo de resposta de cenario.
- Coerencia das recomendacoes com historico conhecido.

---

### Opcao 3 - Monitor de Corredores/BRS com eficiencia operacional (Desafio I)
Alvo do edital:
- Desafio I (principal) + II (secundario)

Entrega:
- Dashboard de eficiencia operacional por corredor/faixa (regularidade, headway, confiabilidade).
- Proxy energetico inicial (sem telemetria energetica real): variacao de velocidade, tempo de ciclo, paradas e congestao.
- Indicacao preditiva de maior custo operacional por periodo.

Stack sugerida:
- FastAPI + jobs periodicos.
- React dashboard.
- Evolucao para integrar dados energeticos reais, se liberados.

Metricas de sucesso:
- Erro de previsao de custo/consumo proxy por faixa de horario.
- Ganho de regularidade apos recomendacoes.

## 4) Arquitetura de referencia (pragmatica para hackathon)

Camada de dados:
- Ingestao local de GTFS, paradas, itinerarios, hidrografia, logradouros, estacoes.
- Conectores para APIs novas quando liberadas (GPS, chuva, ocorrencias).
- Feature store simples (Parquet) com snapshots por horario.

Camada de modelagem:
- Nivel 1 (MVP): regras + baseline estatistico.
- Nivel 2: modelos supervisionados para atraso, desvio e risco.
- Nivel 3: estimativa de incerteza (intervalo de confianca/quantis).

Camada de servico (FastAPI):
- Endpoints de risco, impacto OD, recomendacao operacional e alerta.
- Endpoint de explicacao (texto para operador e texto para usuario).

Camada de aplicacao (React):
- Mapa de risco por camada (linha/parada/trecho/bairro).
- Timeline 30/60/120 min.
- Painel de recomendacao com justificativa e nivel de confianca.

Camada LLM (LangChain):
- RAG com base no proprio resultado dos modelos + contexto operacional.
- Gera texto de comunicacao para operador e publico.
- Nao substituir previsao numerica do modelo.

## 5) Recomendacao objetiva para o time

Recomendacao principal: seguir com a Opcao 1 (Radar de Risco Operacional SPPO), pois:
- e a melhor convergencia entre os 3 levantamentos;
- encaixa com os dados ja mapeados;
- conversa diretamente com Desafios II e III;
- permite extensao para Desafio I sem pivot completo.

Recorte de MVP para apresentacao:
- Horizonte: 60 min (com 30 e 120 como extensao).
- Unidade de risco: parada + linha.
- Saida: score 0-5, atraso esperado, probabilidade de desvio, acao recomendada.

## 6) Proximos passos tecnicos imediatos

1. Fechar schema unificado de chaves (`route_id`, `trip_id`, `stop_id`, `shape_id`, coordenadas).  
2. Criar pipeline de features espaco-temporais com janelas de 30/60/120 min.  
3. Implementar baseline de risco e atraso com validacao temporal.  
4. Expor endpoints FastAPI para risco/impacto/recomendacao.  
5. Subir frontend React com mapa de risco e cards de decisao.  
6. Integrar LLM apenas para explicabilidade e mensagens de alerta.

## 7) Avaliacao da pasta `smtr2022` (varredura de referencia)

Objetivo da varredura:
- identificar reaproveitamento tecnico para o desafio atual;
- manter foco no plano principal deste documento (Desafios I, II e III com transporte + pluviometria).

### 7.1 O que vale reaproveitar

1. Pipeline em etapas (ingestao -> preprocessamento -> modelo -> inferencia continua):  
`smtr2022/Codigos/main.py:1`

2. Logica de engenharia de trechos entre paradas (`stop_id_origem` -> `stop_id_destino`) usando GPS + GTFS:  
`smtr2022/Codigos/Preprocessamento/brt_intervals_preprocessing.py:125`

3. Limpeza de outliers por trecho (IQR) para estabilidade do baseline:  
`smtr2022/Codigos/Preprocessamento/brt_intervals_preprocessing.py:152`

4. Baseline simples e rapido por dia-da-semana/hora (media/mediana por trecho), util para MVP:  
`smtr2022/Codigos/Predicao/modelo_media.py:39`  
`smtr2022/Codigos/Predicao/modelo_mediana.py:39`

5. Loop de inferencia em tempo quase real (batch a cada 30s), util como referencia de operacao:  
`smtr2022/ContinousPredictions.py:16`

6. Ideia de camada visual de operacao em mapa (predicao vs tempo real), adaptavel para React:  
`smtr2022/Dashboard/Componentes/AnalisePredicao/component.py:31`

### 7.2 O que NAO deve ser copiado como esta

1. Dependencia de BigQuery e credenciais locais antigas (pipeline nao reproduzivel sem segredo):  
`smtr2022/Codigos/Preprocessamento/brt_registros_preprocessing.py:16`  
`smtr2022/Codigos/Preprocessamento/brt_intervals_preprocessing.py:17`

2. Suposicoes BRT-especificas no formato de `trip_id` e sentido (nao valem para GTFS atual com UUID):  
`smtr2022/Codigos/utils.py:7`  
`smtr2022/Codigos/utils.py:54`  
`smtr2022/Codigos/Preprocessamento/brt_stops_preprocessing.py:35`

3. Acoplamento forte a nomes/colunas antigas da API de tempo real (`nomeItinerario`, `vei_nro_gestor`, etc.), exigindo camada de adaptacao:
`smtr2022/Codigos/Predictor.py:380`

4. Dashboard em Streamlit (bom para prototipo), mas para o plano atual o front-alvo e React.

### 7.3 Implicacao para o desafio atual

- A base conceitual de `smtr2022` e util para acelerar o modulo de impacto operacional (atraso/confiabilidade por trecho).
- O projeto atual precisa de uma camada nova de risco meteorologico (chuva + hidrologia + ocorrencias) que nao existe em `smtr2022`.
- Portanto: reaproveitar arquitetura e funcoes de feature engineering, mas reimplementar interfaces de dados, schema e servicos no stack novo (FastAPI + React + modulo de risco).

### 7.4 Acao recomendada com baixo risco

1. Portar apenas ideias e algoritmos de trecho/tempo (nao portar codigo bruto dependente de segredo).  
2. Criar um modulo novo `backend/transportes.py` para baseline de atraso por trecho inspirado em `smtr2022`.  
3. Integrar a esse baseline as features de risco meteorologico (estacao/pluvio/hidrografia/ocorrencia) para atender II e III.  
4. Expor via FastAPI e consumir no front React como camada de risco operacional.
