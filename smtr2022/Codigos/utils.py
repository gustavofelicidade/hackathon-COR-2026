import pandas as pd
from shapely import wkt
import geopandas as gpd
from haversine import haversine


TRIP_ID_INDICE_SENTIDO = 11         # indexado em 1


def query_gcp(client, query_str):
    query_job = client.query(query_str)

    response = []
    for row in query_job:
        response.append(dict(row))

    return response


def transform_datetime_columns(df, columns):
    for col in columns:
        df[col] = pd.to_datetime(df[col])
    return df


def get_points_from_coords(df, col_longitude, col_latitude):
    """ A partir de um df com colunas de lat e long, criar uma série de POINTS """

    points_series = df.apply(lambda row: f"POINT({row[col_longitude]} {row[col_latitude]})", axis=1)
    return points_series


def transform_geopandas_df(df, points_columns, crs='epsg:31983'):
    """ Transforma um pandas df em um geopandas df, aplicando wkt nas colunas e o mapeamento crs especificado """

    for col in points_columns:
        df[col] = df[col].apply(wkt.loads)

    gpd.GeoDataFrame(df, crs=crs)
    return df


def map_direction(itinerary_name):
    """ Given an itinerary name, return if 'IDA' or 'VOLTA' """

    if itinerary_name.startswith("ITI IDA"):
        return 'I'
    elif itinerary_name.startswith("ITI VOLTA"):
        return 'V'
    else:
        return None


def map_direction_inverse(trip_id):
    """ Given an trip_id, return the respectictive preffix """

    trip_id_char = str(trip_id)[TRIP_ID_INDICE_SENTIDO-1]
    if trip_id_char == 'I':
        return 'ITI IDA'
    elif trip_id_char == 'V':
        return 'ITI VOLTA'
    else:
        return None


def distancias_ate_ponto(lista_coords, ponto_coord):
    """ Calcula a distancia por haversine de uma lista de coordenadas (em tuplas) e um ponto """
    return pd.Series([haversine(coord, ponto_coord, unit='m') for coord in lista_coords])