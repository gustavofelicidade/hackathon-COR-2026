import pandas as pd
import numpy as np
import os

from utils import map_direction_inverse

current_dir = os.path.dirname(__file__)


def get_initial_brt_stops():
    df_stops_brt = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/brt_stops.csv"))
    df_stops_brt = df_stops_brt.loc[:, ['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'shape_dist_traveled', 'stop_sequence', 'stop_name', 'stop_lat', 'stop_lon', 'route_id', 'route_short_name', 'route_long_name']]
    return df_stops_brt[df_stops_brt.stop_sequence == 1]


def get_frequencies():
    df_frequencies = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/frequencies.csv"))
    return df_frequencies.loc[:, ["trip_id", "start_time"]]


def save_frequencies_info():
    print("Iniciando Tratamento - Frequencies Info.")

    df_initial_brt_stops = get_initial_brt_stops()
    df_frequencies = get_frequencies()

    df_frequencies_info = df_frequencies.merge(df_initial_brt_stops, on="trip_id")

    nomes_itinerario = df_frequencies_info.apply(
        lambda row: map_direction_inverse(row['trip_id']) + " - " + row['route_short_name'] + " " + row["stop_name"].upper(), 
        axis=1
    )

    df_oficial_frequencies = pd.DataFrame({
        'longitude': df_frequencies_info['stop_lon'],
        'latitude': df_frequencies_info['stop_lat'],
        'vei_nro_gestor': np.nan,
        'direcao': np.nan,
        'velocidade': np.nan,
        'inicio_viagem': df_frequencies_info["start_time"],
        'linha': df_frequencies_info["route_short_name"],
        'nomeLinha': df_frequencies_info["route_long_name"],
        'nomeItinerario': nomes_itinerario,
        'comunicacao': df_frequencies_info["start_time"]
    })

    df_oficial_frequencies.to_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/departure_times.csv"), index=False)

    print("Tratamento Finalizado.")
