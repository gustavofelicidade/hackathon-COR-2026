import pandas as pd
import os

# from utils import get_points_from_coords


current_dir = os.path.dirname(__file__)


def get_stop_times():
    """ Recupera dados da sequencia de stops para cada tripid """

    return pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/stop_times.csv"))

def add_stops_info(df_stops_brt):
    """ Recupera dados relacionados a cada uma das stops, como lat long.
        E adiciona aos dados de sequencia de stops do brt essas infos. """

    df_stops_info = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/stops.csv"))

    df_stops_brt_info = (
        df_stops_brt.merge(df_stops_info, on="stop_id", how="left")
        .drop(["timepoint", "stop_headsign", "location_type", "parent_station", "platform_code"], axis=1)
    )

    return df_stops_brt_info


def add_routes_info(df_stops_brt):
    """ Recupera dados relacionados a cada uma das rotas.
        E adiciona aos dados de sequencia de stops do brt essas infos. """

    df_routes = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/routes.csv"))

    df_stops_brt["route_id"] = df_stops_brt.trip_id.str[:10]
    df_stops_brt = df_stops_brt.merge(df_routes[['route_short_name', 'route_id', 'route_long_name']], on="route_id", how="left")

    return df_stops_brt

# def add_position(df_gps):
#     """ Adds wkt POINTS column """
#     df_gps["posicao"] = get_points_from_coords(df_gps, 'stop_lon', 'stop_lat')
#     return df_gps


def save_brt_stops():
    print("Iniciando Tratamento - BRT Stops.")

    df_stops_brt_info = (
        get_stop_times()
        .pipe(add_stops_info)
        .pipe(add_routes_info)
        # .pipe(add_position)
    )

    df_stops_brt_info.to_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/brt_stops.csv"), index=False)

    print("Tratamento Finalizado.")
