from datetime import datetime, timedelta
import time
import os
import pandas as pd
import json

from Codigos.Predictor import Predictor

current_dir = os.path.dirname(__file__)
real_time_predictions_folder = os.path.join(current_dir, './RealTimePredictions')


predictor = Predictor()

all_next_stops = pd.DataFrame()
while True:
    selo_hora = datetime.now()

    predicoes = predictor.predict_all_arrivals()
    predicoes["prediction_time"] = selo_hora

    print(f"{len(predicoes)} novas Predicoes!")

    try:
        real_time = predictor.df_real_time

        all_next_stops = pd.concat([all_next_stops, predicoes.sort_values("chegada")], axis=0)
        all_next_stops = all_next_stops[all_next_stops.prediction_time >= (datetime.now() - timedelta(hours=2))]

        nearest_stops = predicoes.sort_values("chegada").groupby("stop_id").first()

        bus_states = pd.DataFrame.from_dict(predictor.bus_states, orient='index')

        selo_hora_str = selo_hora.strftime("%Y%m%d%H%M%S")
        real_time.to_parquet(f"{real_time_predictions_folder}/real_time/{selo_hora_str}.parquet", engine='fastparquet')
        all_next_stops.to_parquet(f"{real_time_predictions_folder}/all_next_stops.parquet", engine='fastparquet')
        nearest_stops.to_parquet(f"{real_time_predictions_folder}/nearest_stops.parquet", engine='fastparquet')

        bus_states.to_csv(f"{real_time_predictions_folder}/bus_states.csv")

    except Exception as e:
        print("Houve um erro durante o salvamento de dados!", e)

    time.sleep(30)

