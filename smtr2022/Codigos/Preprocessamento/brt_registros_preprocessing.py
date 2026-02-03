from datetime import datetime, date, time, timedelta
import pandas as pd
import numpy as np
import json
import sys
import os

from google.oauth2 import service_account
from google.cloud import bigquery

from utils import query_gcp, transform_datetime_columns, get_points_from_coords, TRIP_ID_INDICE_SENTIDO, map_direction


current_dir = os.path.dirname(__file__)

credentials = service_account.Credentials.from_service_account_file(os.path.join(current_dir, "../../Segredos/gcp-key.json"))
client = bigquery.Client(credentials=credentials)


# - TRANSFORMAR EM VARIAVEIS DE AMBIENTE - #

data_inicial = date(2022,7,30)
data_final = date(2022,11,30)

# ---------------------------------------- #


def drop_undesired_gps(df):
    return df[df.sentido.str.startswith("ITI")]

def add_direction(df_gps):
    """ Derives direction from 'sentido' column """
    df_gps['direction'] = df_gps['sentido'].apply(map_direction)
    return df_gps

# def add_position(df_gps):
#     """ Adds wkt POINTS column """
#     df_gps["posicao"] = get_points_from_coords(df_gps, 'longitude', 'latitude')
#     return df_gps

def get_important_columns(df_gps):
    colunas_importantes = ["id_veiculo", "servico", "latitude", "longitude"]
    df_gps = df_gps.dropna(subset=colunas_importantes)
    return df_gps

def get_trip_map():
    """ Cria um df mapeador com colunas [linha, tripid, direction] """
    df_trips = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/trips.csv"))
    df = df_trips.loc[:, ["trip_short_name", "trip_id"]]
    df["direction"] = [trip_id[TRIP_ID_INDICE_SENTIDO-1] for trip_id in df_trips["trip_id"]]
    return df

def add_trip_id(df_gps, trip_mapper):
    """ Using the trip mapper, recovers the trip id by the line and direction """
    df_gps = df_gps.merge(trip_mapper, left_on=['servico', 'direction'], right_on=['trip_short_name', 'direction'], how='left')
    return df_gps

def get_registros_gps(linha_brt):
    """ Obter os registros historicos para uma linha do BRT """

    query_gps_brt = f"""
        SELECT *
        FROM `rj-smtr-dev.br_rj_riodejaneiro_brt_gps.registros_desaninhada`
        WHERE data >= "{data_inicial}" and data <= "{data_final}"
        AND servico = '{linha_brt}'
    """
    historical_gps_json = query_gcp(client, query_gps_brt)

    df_historical_gps = (
        pd.DataFrame(historical_gps_json)
        .pipe(transform_datetime_columns, ["timestamp_gps", 'timestamp_captura', 'data'])
        .sort_values("timestamp_gps")
    )

    return df_historical_gps


def save_registros_gps():
    
    # TODO: Aqui vamos trocar por uma lista fixa dos servicos!!!!!    
    query_servicos = f"""
        SELECT DISTINCT servico FROM `rj-smtr-dev.br_rj_riodejaneiro_brt_gps.registros_desaninhada`
        WHERE data >= "{data_inicial}" and data <= "{data_final}"
    """
    servicos = [resp['servico'] for resp in query_gcp(client, query_servicos)]

    trip_mapper = get_trip_map()

    print(f"Iniciando Tratamento dos Registros: {servicos}\n")

    for servico in servicos:
        print(f"Coletando dados do serviço {servico}...")

        df_gps = (
            get_registros_gps(servico)
            .pipe(drop_undesired_gps)
            .pipe(add_direction)
            # .pipe(add_position)
            .pipe(add_trip_id, trip_mapper)
            .pipe(get_important_columns)
        )

        df_gps.to_parquet(
            os.path.join(current_dir, f"../../Dados/registros_brt/{servico}.parquet"),
            engine='fastparquet'
        )
