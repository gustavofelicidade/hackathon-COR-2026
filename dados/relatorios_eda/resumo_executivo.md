# Resumo executivo EDA (transporte + pluviometria)

## Datasets com maior aderencia aos desafios
| dataset | desafio_ii | desafio_iii | features_alta | features_media | amostrado |
|---|---:|---:|---:|---:|---|
| Itinerarios_onibus_Regulares.csv | 9 | 7 | 0 | 5 | nao |
| gtfs_rio-de-janeiro/stops.txt | 7 | 5 | 2 | 2 | nao |
| gtfs_rio-de-janeiro/stop_times.txt | 7 | 5 | 1 | 5 | sim |
| BRS_(Servicos rapido de onibus).csv | 7 | 5 | 0 | 9 | nao |
| Paradas.csv | 7 | 5 | 0 | 5 | nao |
| Logradouros_trechos.csv | 6 | 6 | 2 | 6 | nao |
| Hidrografia.csv | 5 | 7 | 3 | 5 | nao |
| gtfs_rio-de-janeiro/trips.txt | 5 | 3 | 2 | 5 | nao |
| gtfs_rio-de-janeiro/agency.txt | 5 | 3 | 1 | 2 | nao |
| gtfs_rio-de-janeiro/calendar.txt | 5 | 3 | 1 | 0 | nao |
| gtfs_rio-de-janeiro/calendar_dates.txt | 5 | 3 | 1 | 1 | nao |
| gtfs_rio-de-janeiro/frequencies.txt | 5 | 3 | 0 | 4 | nao |
| gtfs_rio-de-janeiro/fare_attributes.txt | 3 | 1 | 1 | 1 | nao |
| gtfs_rio-de-janeiro/routes.txt | 3 | 1 | 1 | 5 | nao |
| gtfs_rio-de-janeiro/fare_rules.txt | 3 | 1 | 0 | 2 | nao |
| Estacoes_Alerta_Rio.csv | 2 | 2 | 0 | 4 | nao |
| Sub_Bacias_Hidrogaficas.csv | 2 | 2 | 0 | 3 | nao |
| gtfs_rio-de-janeiro/feed_info.txt | 2 | 2 | 0 | 0 | nao |
| gtfs_rio-de-janeiro/shapes.txt | 2 | 2 | 0 | 5 | nao |

## Top features globais
| dataset | coluna | score | prioridade | tags |
|---|---|---:|---|---|
| gtfs_rio-de-janeiro/stops.txt | stop_lon | 13 | alta | spatial|transport |
| gtfs_rio-de-janeiro/stops.txt | stop_lat | 13 | alta | spatial|transport |
| Hidrografia.csv | cod_hidro | 13 | alta | spatial|weather |
| Logradouros_trechos.csv | cod_trecho | 12 | alta | spatial |
| gtfs_rio-de-janeiro/agency.txt | agency_id | 12 | alta | transport |
| gtfs_rio-de-janeiro/fare_attributes.txt | agency_id | 12 | alta | transport |
| gtfs_rio-de-janeiro/routes.txt | agency_id | 12 | alta | transport |
| gtfs_rio-de-janeiro/trips.txt | direction_id | 12 | alta | transport |
| Hidrografia.csv | meio_ambientegisadminHidrografiafid | 11 | alta | spatial|weather |
| gtfs_rio-de-janeiro/calendar.txt | service_id | 11 | alta | transport |
| gtfs_rio-de-janeiro/calendar_dates.txt | service_id | 11 | alta | transport |
| gtfs_rio-de-janeiro/stop_times.txt | trip_id | 11 | alta | transport |
| gtfs_rio-de-janeiro/trips.txt | route_id | 11 | alta | transport |
| Logradouros_trechos.csv | cod_bairro | 11 | alta | spatial |
| Hidrografia.csv | hidro_foz | 11 | alta | spatial|weather |
| BRS_(Servicos rapido de onibus).csv | nº_faixas | 10 | media | transport |
| Itinerarios_onibus_Regulares.csv | direcao | 10 | media | transport |
| Paradas.csv | stop_id | 10 | media | transport |
| gtfs_rio-de-janeiro/fare_rules.txt | route_id | 10 | media | transport |
| gtfs_rio-de-janeiro/frequencies.txt | trip_id | 10 | media | transport |
| gtfs_rio-de-janeiro/routes.txt | route_id | 10 | media | transport |
| gtfs_rio-de-janeiro/routes.txt | route_type | 10 | media | transport |
| gtfs_rio-de-janeiro/stop_times.txt | stop_sequence | 10 | media | transport |
| gtfs_rio-de-janeiro/stops.txt | stop_id | 10 | media | transport |
| gtfs_rio-de-janeiro/trips.txt | trip_id | 10 | media | transport |
| gtfs_rio-de-janeiro/trips.txt | shape_id | 10 | media | spatial |
| gtfs_rio-de-janeiro/trips.txt | service_id | 10 | media | transport |
| Hidrografia.csv | cod_bairro | 10 | media | spatial |
| Hidrografia.csv | nom_hidro | 10 | media | spatial|weather |
| BRS_(Servicos rapido de onibus).csv | SHAPE__Length | 9 | media | spatial |
| BRS_(Servicos rapido de onibus).csv | início_op | 9 | media | temporal |
| Estacoes_Alerta_Rio.csv | X | 9 | media | spatial |
| Estacoes_Alerta_Rio.csv | Y | 9 | media | spatial |
| Itinerarios_onibus_Regulares.csv | fid | 9 | media | - |
| Itinerarios_onibus_Regulares.csv | shape_id | 9 | media | spatial |
| Logradouros_trechos.csv | objectid | 9 | media | - |
| Paradas.csv | fid | 9 | media | - |
| Sub_Bacias_Hidrogaficas.csv | shape_Length | 9 | media | spatial |
| Sub_Bacias_Hidrogaficas.csv | shape_Area | 9 | media | spatial |
| gtfs_rio-de-janeiro/agency.txt | agency_name | 9 | media | transport |