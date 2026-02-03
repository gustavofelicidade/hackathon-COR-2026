import pandas as pd
import os

# from utils import get_points_from_coords


current_dir = os.path.dirname(__file__)


def get_shapes_and_stops(sel_df_shapes, df_stops_info):
    """ Para cada um dos shapes juntamos com as informações de stops e com informações sobre a rota """
    
    sel_df_shapes = sel_df_shapes.copy()
    shape_id = sel_df_shapes.iloc[0].shape_id
    
    sel_df_stops = df_stops_info[df_stops_info.trip_id == shape_id].rename(
        columns={
            "stop_lat": "latitude",
            "stop_lon": "longitude"
        }
    )
    
    df_shapes_stops = pd.concat([
        sel_df_stops[["trip_id", "stop_id", "stop_name", "latitude", "longitude", "shape_dist_traveled", "stop_sequence", "route_id", "route_short_name", "route_long_name"]],
        sel_df_shapes[["shape_id", "latitude", "longitude", "shape_dist_traveled"]].rename(columns={"shape_id": "trip_id"})
    ], axis=0).sort_values(["shape_dist_traveled", "stop_id"])
        
    df_shapes_stops[["previous_stop_id", "previous_stop_name"]] = df_shapes_stops[["stop_id", "stop_name"]].ffill()
    df_shapes_stops[["next_stop_id", "next_stop_name"]] = df_shapes_stops[["stop_id", "stop_name"]].bfill().shift(-1)
    df_shapes_stops = df_shapes_stops[~(df_shapes_stops["next_stop_id"].isna() & df_shapes_stops["stop_id"].isna())]        # remove os shapes nulos
    df_shapes_stops = df_shapes_stops[~(df_shapes_stops["previous_stop_id"].isna() & df_shapes_stops["stop_id"].isna())]    # remove os shapes nulos
        
    return df_shapes_stops


def save_shapes_stops():
    print("Iniciando Tratamento - Shapes Stops.")

    df_shapes = (
        pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/shapes.csv"))
        .rename(columns={"shape_pt_lat": "latitude", "shape_pt_lon": "longitude"})
    )
    df_brt_stops = pd.read_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/brt_stops.csv"))

    df_shapes_with_stops = (
        df_shapes
        .groupby("shape_id")
        .apply(get_shapes_and_stops, df_brt_stops)
        .reset_index(drop=True)
    )

    df_shapes_with_stops.to_csv(os.path.join(current_dir, "../../Dados/gtfs_brt_treated/shapes_with_stops.csv"), index=False)

    print("Tratamento Finalizado.")
