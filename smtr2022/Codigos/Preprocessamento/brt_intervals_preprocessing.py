from datetime import datetime, date, time, timedelta
import pyarrow.parquet as pq
import pyarrow.compute as pc
import pandas as pd
import numpy as np
import json
import sys
import os

from google.oauth2 import service_account
from google.cloud import bigquery

from utils import transform_geopandas_df, distancias_ate_ponto

current_dir = os.path.dirname(__file__)

credentials = service_account.Credentials.from_service_account_file(os.path.join(current_dir, "../../Segredos/gcp-key.json"))
client = bigquery.Client(credentials=credentials)


def get_stops():
    df_stops_brt = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/brt_stops.csv"))
    df_stops_brt = df_stops_brt[['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'shape_dist_traveled', 'stop_sequence', 'stop_name', 'stop_lat', 'stop_lon', 'route_id', 'route_short_name', 'route_long_name']]
    # df_stops_brt = transform_geopandas_df(df_stops_brt, ['posicao'])
    return df_stops_brt


def get_estacao_parado(row, df_stops_trip):
    # O BRT trafega em média a 40km/h, que são ~11 m/s. Em um delay de 1 minuto temos ~700m trafegados e em 2 minutos ~1400m trafegados.
    # Se acontecer tráfego a 60km/h, que são ~17 m/s. Em um delay de 1 minuto teremos ~1020m trafegados e em 2 minutos ~2040m trafegados.
    # Porém, pudemos ver perda de estações quando o ônibus passava rápido com threshold de 400.
    # Colocaremos um threshold bem alto porque posteriormente fazemos uma análise de qual ponto está mais perto dentro desse raio, 
    # então serve só pra filtragem dos mais perto mesmo
    
    radius_threshold = 400

    estacoes = df_stops_trip[["stop_id", "stop_lon", "stop_lat", "stop_sequence"]]
    pontos = estacoes.apply(lambda row: (row["stop_lat"], row["stop_lon"]), axis=1)
    try:
        distancias = distancias_ate_ponto(pontos, (row.latitude, row.longitude))
    except:
        print(row)
        print((row.latitude, row.longitude))
        
    if distancias.min() < radius_threshold:
        stop_id = estacoes.iloc[distancias.idxmin()]["stop_id"]
        stop_index = estacoes.iloc[distancias.idxmin()]["stop_sequence"]
        is_stop_terminal = (True if (stop_index == 1 or stop_index == len(pontos)) else False)
        
        return pd.Series({
            "stop_id": stop_id,
            "stop_sequence": stop_index,
            "distance_to_station": distancias.min(),
            "is_stop_terminal": is_stop_terminal
        })
    
    else:
        return pd.Series(dtype=str)


def chegada_estacao(df_gps_mesma_estacao):
    """ Dado um trecho do df_gps com pontos na mesma estação, determinar a chegada e saida.
        Para pontos que nao sao terminais, pegaremos o de menor distancia ao ponto real e consideraremos chegada e saida.
        Para pontos terminais pegaremos o primeiro e ultimo existentes no trecho de pontos. """
    
    is_stop_terminal = df_gps_mesma_estacao.is_stop_terminal.iloc[0]
    stop_sequence = df_gps_mesma_estacao.stop_sequence.iloc[0]
    
    # TODO: Heuristica - possivel de melhorar
    if is_stop_terminal:
        if stop_sequence == 1:
            return df_gps_mesma_estacao.iloc[-1]    # ultimo (saindo)
        else:
            return df_gps_mesma_estacao.iloc[0]     # primeiro (chegando)
            
    else:
        ponto_mais_perto = df_gps_mesma_estacao.loc[df_gps_mesma_estacao.distance_to_station.idxmin()]
        
        return ponto_mais_perto


def tempo_percursos(df_passagem_grupo):
    """ Para um grupo de mesmo veiculo e servico, determinar as horas de 
        chegada e saida de cada estacao da rota e obter o deltatempo """
    
    df_passagem_grupo = df_passagem_grupo.sort_values("timestamp_gps").dropna(subset=["stop_sequence"])
    
    # Obtem os indices do momento que os stop_sequence mudam de indice
    muda_stop_sequence = (df_passagem_grupo.stop_sequence.diff().fillna(0) != 0)
    muda_stop_sequence.iloc[0] = True
    index_new_sequence = df_passagem_grupo[muda_stop_sequence].index

    # Obtem a chegada e saida para cada estacao
    df_gps_chegada_saida = []
    for i in range(1,len(index_new_sequence)):
        current = index_new_sequence[i]
        before = index_new_sequence[i-1]
        df_mesma_estacao = df_passagem_grupo.loc[before:current].iloc[:-1]
        linha_chegada = chegada_estacao(df_mesma_estacao)
        df_gps_chegada_saida.append(linha_chegada)
    current = index_new_sequence[len(index_new_sequence)-1]
    linha_chegada = chegada_estacao(df_passagem_grupo.loc[current:current])
    df_gps_chegada_saida.append(linha_chegada)
    
    df_gps_chegada_saida = pd.DataFrame(df_gps_chegada_saida)
    
    if len(df_gps_chegada_saida) == 0:
        return pd.DataFrame()
    else:
        return pd.DataFrame({
            "trip_id": df_gps_chegada_saida.trip_id.iloc[1:].values,
            "servico": df_gps_chegada_saida.iloc[0].servico,
            "direction": df_gps_chegada_saida.iloc[0].direction,
            "sentido": df_gps_chegada_saida.iloc[0].sentido,
            "stop_id_origem": df_gps_chegada_saida.stop_id.iloc[:-1].values,
            "stop_sequence_origem": df_gps_chegada_saida.stop_sequence.iloc[:-1].values,
            "stop_id_destino": df_gps_chegada_saida.stop_id.iloc[1:].values,
            "stop_sequence_destino": df_gps_chegada_saida.stop_sequence.iloc[1:].values,
            "tempo_saida": df_gps_chegada_saida.timestamp_gps.iloc[:-1].values,
            "tempo_chegada": df_gps_chegada_saida.timestamp_gps.iloc[1:].values,
            "delta_tempo": df_gps_chegada_saida.iloc[1:].reset_index().timestamp_gps - df_gps_chegada_saida.iloc[:-1].reset_index().timestamp_gps,
        }).sort_values("tempo_saida")


def get_intervals_by_trip(df_registros_brt, df_stops_brt):
    # Obtendo a tripid atual
    trip_id = df_registros_brt.iloc[0].trip_id

    # Obtendo as stops especificas dessa trip
    df_stops_trip = df_stops_brt[ (df_stops_brt.trip_id == trip_id) ]

    # Obtendo os instantes que o onibus passa perto das estacoes
    df_passagem = (
        pd.concat([df_registros_brt, df_registros_brt.apply(get_estacao_parado, args=[df_stops_trip], axis=1)], axis=1)
        .dropna(subset=["stop_id"])
    )

    # Obtendo os tempos entre trechos
    df_tempo_percursos = (
        df_passagem
        .groupby(["id_veiculo", "trip_id"])
        .apply(tempo_percursos)
        .reset_index(drop=True)
    )

    # Obtendo apenas as sequencias corretas
    df_tempo_percursos_correto = df_tempo_percursos[ df_tempo_percursos.stop_sequence_destino - df_tempo_percursos.stop_sequence_origem == 1.0 ]

    return df_tempo_percursos_correto


def drop_outliers(df):
    """ Remove outliers do delta_tempo usando a técnica da distancia interquartil """
    
    if len(df) > 1:
        iqr = df["delta_tempo"].dt.total_seconds().quantile(0.75) - df["delta_tempo"].dt.total_seconds().quantile(0.25)
        lim = np.abs((df["delta_tempo"].dt.total_seconds() - df["delta_tempo"].dt.total_seconds().median()) / iqr) < 1.5
        df = df[lim]
    
    # TODO: Deixar como variavel de ambiente 
    lim_horas = df["delta_tempo"].dt.total_seconds() < 60*90
    
    return df[lim_horas]


def save_intervals():
    # ATENCAO: Aqui tive que quebrar em um for porque localmente nao consigo puxar todos os dados
    # Poderiamos usar o spark para tratar os dados.

    df_registros_brt = pq.read_table(os.path.join(current_dir, "../../Dados/registros_brt/"))
    unique_tripid = pc.unique(df_registros_brt["trip_id"])

    print(f"Trip ids identificados {unique_tripid.tolist()}")

    df_trechos = pd.DataFrame()
    df_stops_brt = get_stops()

    for tripid in unique_tripid:
        print(f"Coletando trechos de {tripid}...")

        try:
            df_registros_tripid = df_registros_brt.filter(
                pc.equal(df_registros_brt["trip_id"], tripid)
            ).to_pandas()

            df_tempo_percursos = get_intervals_by_trip(df_registros_tripid, df_stops_brt)

            df_trechos = pd.concat([df_trechos, df_tempo_percursos], axis=0, ignore_index=True)
        except:
            print("Erro na coleta!")

    print("Finalizada a coleta dos intervalos por trips. Iniciando limpeza...")

    df_tempo_percursos_limpo = (
        df_trechos
        .groupby(["stop_id_origem", "stop_id_destino"])
        .apply(drop_outliers)
        .reset_index(drop=True)
    )

    df_tempo_percursos_limpo.to_parquet(
        os.path.join(current_dir, f"../../Dados/intervalo_trechos/intervalo_trechos.parquet"),
        engine='fastparquet'
    )
