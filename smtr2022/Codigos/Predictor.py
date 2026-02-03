import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import plotly.express as px
from haversine import haversine
from numpy import linalg
import pyarrow.parquet as pq
import sys
import os
import json

from Codigos.utils import map_direction, TRIP_ID_INDICE_SENTIDO


current_dir = os.path.dirname(__file__)

# TODO: Transformar em env vars
evn_var_path = os.path.join(current_dir, '../Segredos/env-vars.json')
with open(evn_var_path) as f:
    env_vars = json.load(f)


RADIUS_IN_STOP = 100
RADIUS_NEAR_STOP = 400

FIRST_ACCEPTED_STOP = 3     # Starts Prediction from this point forward


def _auxiliar_trip_id_map(trip_ids):
    """ From the trip_id list, generate a cross merge mapping """
    df_trips = pd.DataFrame(trip_ids)
    df_map = df_trips.merge(df_trips, how="cross").drop_duplicates()
    df_map = df_map[df_map["trip_id_x"] != df_map["trip_id_y"]]
    return df_map



class Predictor:

    """
    
    self.df_real_time : pd.DataFrame com dados real time do gtfs
    self.trip_shapes_stops : pd.DataFrame com todas as paradas de todas as linhas
    self.trip_ids : pd.DataFrame com a relação das linhas e suas trip_ids
    self.bus_states : dict para guardar informacoes dos onibus, como seu tripid real

    """


    def __init__(self):
        self.bus_states = {}
        self.capture_trip_stops()
        self.get_trip_correction_mapping()
        self.get_model()
        

    def _capture_saved_real_time_data(self, max_results=-1):
        """ Utilizada apenas para uso local, com dados pré-salvos """

        real_time_path = os.path.join(current_dir, '../Dados/real_time_data.csv')
        real_time = pd.read_csv(real_time_path)

        real_time["comunicacao"] = pd.to_datetime(real_time["comunicacao"])
        real_time["inicio_viagem"] = pd.to_datetime(real_time["inicio_viagem"])

        self.df_real_time = real_time.iloc[:max_results]


    def capture_real_time_data(self):
        """ Captura os dados em tempo real da API do GTFS """

        real_time = pd.read_json(env_vars.get("gtfs-api"))
        real_time["comunicacao"] = real_time["comunicacao"].apply(datetime.fromtimestamp)
        real_time["inicio_viagem"] = real_time["inicio_viagem"].apply(datetime.fromtimestamp) 

        self.df_real_time = real_time

    
    def capture_oficial_depature_times(self):
        """ Captura as partidas oficiais em formato GTFS """

        departure_path = os.path.join(current_dir, '../Dados/gtfs_brt_treated/departure_times.csv')
        departure_times = pd.read_csv(departure_path)

        departure_times["comunicacao"] = pd.to_datetime(departure_times["comunicacao"])
        departure_times["inicio_viagem"] = pd.to_datetime(departure_times["inicio_viagem"])

        self.df_departure_times = departure_times


    def capture_trip_stops(self):
        """ Recovers preprocessed data with 'shape' and 'stops' info joined """

        shapes_stops_path = os.path.join(current_dir, '../Dados/gtfs_brt_treated/shapes_with_stops.csv')
        self.trip_shapes_stops = pd.read_csv(shapes_stops_path)
        self.trip_stops = self.trip_shapes_stops.dropna(subset=["stop_id"])
        self.trip_ids = self.trip_shapes_stops[["trip_id", "route_short_name"]].dropna().drop_duplicates()
        self.trip_ids["direction"] = [trip_id[TRIP_ID_INDICE_SENTIDO-1] for trip_id in self.trip_ids["trip_id"]]


    def get_trip_correction_mapping(self):
        """ Generates mapping to correct trip_id, by building a dict for each trip_id to have 
            its sibling trip_id of the same route. In this case, the opposite trip_id.

            Creates 'self.trip_id_correction_mapping': dict
        """

        df_trip_id_mapping = (
            self.trip_stops[["trip_id", "route_id"]]
            .drop_duplicates()
            .groupby("route_id", as_index=False)
            .apply(_auxiliar_trip_id_map)
            .reset_index(drop=True)
        )
        self.trip_id_correction_mapping = df_trip_id_mapping.set_index("trip_id_x")["trip_id_y"].to_dict()
        

    def get_true_tripid(self, bus_id, service_line, communication, trip_start, cur_latitude, cur_longitude):
        """ Returns true tripid by actual bus starting location communication.

            Output: tripid if we have information about the begining of trip.
                    None if we dont have information saved.
        """

        diferenca_tempo = (communication - trip_start).total_seconds()
        tripid = None

        # Temos um start location definido no cache
        if bus_id in self.bus_states and "trip_start" in self.bus_states[bus_id] and self.bus_states[bus_id]["trip_start"] == trip_start:
            tripid = self.bus_states[bus_id]["tripid"]
            print(f"Using saved trip_id {tripid} for {bus_id}")

        # Estamos no inicio de uma corrida
        # elif diferenca_tempo <= 30:
        #     coords_real_time = (cur_latitude, cur_longitude)

        #     # Obtem a stop inicial para cada uma das trips relacionadas a essa rota
        #     starts_trips = self.trip_shapes_stops[
        #         (self.trip_shapes_stops.route_short_name == service_line) & 
        #         (self.trip_shapes_stops.stop_sequence == 1)
        #     ]

        #     if len(starts_trips) == 0:
        #         return tripid

        #     # Descobre qual inicio de trip esta mais perto do ponto atual real time
        #     distances = starts_trips.apply(lambda row: haversine(coords_real_time, (row["latitude"], row["longitude"])), axis=1)
        #     min_distance_idx = distances.idxmin()
        #     tripid = starts_trips.loc[min_distance_idx]["trip_id"]
            
        #     # Cacheia a informacao de trip
        #     if bus_id not in self.bus_states:
        #         self.bus_states[bus_id] = {}
        #     self.bus_states[bus_id]["tripid"] = tripid
        #     self.bus_states[bus_id]["trip_start"] = trip_start

        #     print(f"Set {bus_id} to {tripid}")
            
        return tripid


    def get_trip_id(self, bus_id, service_line, communication, trip_start, cur_latitude, cur_longitude, declared_direction, use_cache):
        """ Given information about current bus, return the true trip_id or the declared one.
            
            Output: Current TripId - can be from the gtfs data itself or from the processed start location of trip.
        """
        
        true_tripid = None
        if use_cache:
            true_tripid = self.get_true_tripid(bus_id, service_line, communication, trip_start, cur_latitude, cur_longitude)

        if true_tripid is not None:
            return true_tripid
        else:
            line_trip_ids = self.trip_ids[
                (self.trip_ids["route_short_name"] == service_line) &
                (self.trip_ids["direction"] == declared_direction)
            ]["trip_id"]

            if len(line_trip_ids) == 0:
                return None

            return line_trip_ids.iloc[0]
    

    def get_passing_stop(self, latitude_atual, longitude_atual, trip_stops):
        """ Returns the index for the nearest stop in 'stops_trip' to current coordinate """

        coord_atual = (latitude_atual, longitude_atual)
        distancias_stops = trip_stops.apply(
            lambda row: haversine((row.latitude, row.longitude), coord_atual, unit='m'), axis=1
        )
        idxmin = distancias_stops.idxmin()
        valmin = distancias_stops.min()
        
        if valmin < RADIUS_IN_STOP:
            return trip_stops.loc[idxmin]
        else:
            return None
    

    def register_current_stop(self, bus_id, latitude_atual, longitude_atual, trip_id, inicio_viagem, comunicacao, shapes_stops_trip, stops_trip):
        """ Given current position, checks if is a stop location and registers it to 'bus_state'. """

        # Verifica se esta passando em algum ponto
        passing_stop = self.get_passing_stop(latitude_atual, longitude_atual, stops_trip)

        if passing_stop is not None:
            df_new_stop = pd.DataFrame([{
                "bus_id": bus_id,
                "bus_latitude": latitude_atual,
                "bus_longitude": longitude_atual,
                "comunicacao": comunicacao,
                "inicio_viagem": inicio_viagem,
                "trip_id": trip_id,
                "stop_id": passing_stop.stop_id,
                "stop_sequence": passing_stop.stop_sequence
            }])

            # Cacheia a informacao da stop atual e remove corridas passadas
            # Mantem apenas as relativas da atual corrida e apenas as ultimas em cada stop sequence
            if bus_id not in self.bus_states:
                self.bus_states[bus_id] = {}

            if "historical_stops" not in self.bus_states[bus_id]:
                self.bus_states[bus_id]["historical_stops"] = pd.DataFrame()

            new_df = pd.concat([self.bus_states[bus_id]["historical_stops"], df_new_stop], axis=0, ignore_index=True)
            new_df_filtered = new_df[
                    (new_df['bus_id'] == bus_id) 
                    & (new_df['inicio_viagem'] == inicio_viagem) 
                    & (new_df['trip_id'] == trip_id)
                ].groupby('stop_id').last().reset_index().sort_values("comunicacao")

            self.bus_states[bus_id]["historical_stops"] = new_df_filtered


    def fix_current_trip_id(self, bus_id, trip_id, inicio_viagem):
        """ Given a bus id and its current trip_id, check if needs to be fixed. 
            For this, its used the historical stops saved in bus states, 
            to check if stop sequence is increasing.
        """

        if (bus_id not in self.bus_states or
                "historical_stops" not in self.bus_states[bus_id] or 
                len(self.bus_states[bus_id]["historical_stops"]) <= 1):
            return

        historical_stop_sequence = self.bus_states[bus_id]["historical_stops"].sort_values("comunicacao")["stop_sequence"]
        if historical_stop_sequence.iloc[0] > historical_stop_sequence.iloc[-1]:
            new_trip_id = self.trip_id_correction_mapping[trip_id]

            # Cacheia a informacao de trip
            if bus_id not in self.bus_states:
                self.bus_states[bus_id] = {}
            self.bus_states[bus_id]["tripid"] = new_trip_id
            self.bus_states[bus_id]["trip_start"] = inicio_viagem
            self.bus_states[bus_id]["historical_stops"] = pd.DataFrame() # reset historical stops

            print(f"Set {bus_id} from {trip_id} to {new_trip_id} - wrong stop sequence")


    def get_residual_distance(self, df, current_index, proj_entre_shapes):
        """ Returns the proportion of distance between current location and next stop.

            Represented by the ===>: 
                [STOP1] ----> X -----[BUS]=====> X ======> X ======> [STOP2]

            The Xs represent shapes marks (not real stops)
        """

        # 1. calculamos a distancia da posicao atual ate o proximo shape
        # Apenas a parte: [BUS]=====> X
        shape_anterior = df.loc[current_index]
        shape_posterior = df.loc[current_index+1]
        residuo_prox_shape = (shape_posterior.shape_dist_traveled - shape_anterior.shape_dist_traveled) * (1-proj_entre_shapes)

        # 2. calculamos a distancia do proximo shape para o proximo stop
        # Apenas a parte: X ======> X ======> [STOP2]
        stop_id_posterior = shape_anterior.next_stop_id
        shape_dist_stop_id_posterior = df[df.stop_id == stop_id_posterior].iloc[0].shape_dist_traveled
        shape_dist_shape_posterior = shape_posterior.shape_dist_traveled
        residuo_ate_stop_posterior = shape_dist_stop_id_posterior - shape_dist_shape_posterior

        # 3. calculamos a total no intervalo entre stops
        # Tudo: [STOP1] ---> [STOP2]
        stop_id_anterior = shape_anterior.previous_stop_id
        shape_dist_stop_id_anterior = df[df.stop_id == stop_id_anterior].iloc[0].shape_dist_traveled
        distancia_total_trecho = shape_dist_stop_id_posterior - shape_dist_stop_id_anterior

        return (residuo_prox_shape + residuo_ate_stop_posterior) / distancia_total_trecho


    def get_next_stops(self, latitude_atual, longitude_atual, shapes_stops_trip, stops_trip, first_accepted_stop):
        """ Given the current latitude and longitude, and the stops for the trip, returns the next stops. 
            'first_accepted_stop': Returns next stops only if current stop_sequence is higher or equal to this
        """
        
        shapes_stops_trip = shapes_stops_trip.sort_values("shape_dist_traveled")
        stops_trip = stops_trip.sort_values("shape_dist_traveled")
        
        ponto_atual = [latitude_atual, longitude_atual]

        current_stop = self.get_passing_stop(latitude_atual, longitude_atual, stops_trip)
        # print(current_stop.stop_sequence)

        # Verifica se esta antes do stop inicial permitido - retorna vazio
        if current_stop is not None and current_stop.stop_sequence < first_accepted_stop:
            return pd.DataFrame(columns=shapes_stops_trip.columns), 0, None

        # Verifica se esta no raio do terminal de origem
        if current_stop is not None and current_stop.stop_sequence == 0:
            return stops_trip.dropna(subset=["stop_id"]), 0, stops_trip.iloc[0].previous_stop_id
        
        # Verifica se esta no raio do terminal de destino
        if current_stop is not None and current_stop.stop_sequence == len(stops_trip):
            # return stops_trip.dropna(subset=["stop_id"]).iloc[-1:]
            return pd.DataFrame(columns=stops_trip.columns), 0, stops_trip.iloc[-1].previous_stop_id

        # Calcula nos casos em que o onibus esta em transito nos demais pontos
        df = shapes_stops_trip
        pontos_antes = df[["latitude", "longitude"]].iloc[:-1].values
        pontos_depois = df[["latitude", "longitude"]].iloc[1:].values

        v1 = pontos_depois - pontos_antes
        v2 = ponto_atual - pontos_antes
        v1_norm = linalg.norm(v1, axis=1) 

        # Atraves da projecao do ponto atual em cada um dos segmentos de trecho
        # checo se o ponto atual esta projetado neste segmento.
        proj = np.sum(v1 * v2, axis=1)/(v1_norm**2)
        filtro_proj = (0 <= proj) & (proj <= 1)
        if not filtro_proj.any():
            return pd.DataFrame(columns=shapes_stops_trip.columns), 0, None

        # Obtenho pra cada trecho que passou na projecao, a distancia do ponto atual
        # ate o segmento de reta. Caso mais de um segmento tenha a projecao do ponto
        # obtemos o de menor distancia.
        vproj = v1 * proj.reshape([-1,1])
        distancia_reta = linalg.norm(v2-vproj, axis=1)
        if len(distancia_reta[filtro_proj]) == 0:
            print(distancia_reta, filtro_proj)
        best_idx_in_filter = distancia_reta[filtro_proj].argmin()
        best_idx = df.iloc[:-1][filtro_proj].index[best_idx_in_filter]

        # Obtencao da distancia residual do ponto atual ate a proxima stop
        proj_entre_shapes = proj[filtro_proj][best_idx_in_filter]
        residual_distance = self.get_residual_distance(df, best_idx, proj_entre_shapes)

        # Retorna todos os stop_ids a partir do trecho em que foi identificado o atual
        next_stops = df.loc[best_idx:].iloc[1:].dropna(subset=["stop_id"])
        return next_stops, residual_distance, df.loc[best_idx].previous_stop_id
    

    def get_prediction(self, origem, destino, dia_da_semana, hora_atual):
        """ Returns prediction of current section using the model """

        try:
            prediction = self.model[ 
                    (self.model.stop_id_origem == origem) & 
                    (self.model.stop_id_destino == destino) &
                    (self.model.dia_da_semana == dia_da_semana) & 
                    (self.model.hora == hora_atual) 
                ]["delta_tempo_minuto"].iloc[0]
        except:
            print(f"ERRO! Não foi possivel encontrar modelo para {origem} -> {destino}!")
            prediction = 0
        
        return timedelta(minutes=prediction)


    def predict_individual_arrivals(self, real_time_row, first_accepted_stop=1, use_cache=True):
        """ Given a row of df_real_time table, predict arrivals for each stop in sequence.
        
            Composed by the predictions between next stops and the residual prediction from
            curent location to the first next stop.
        """

        bus_id = real_time_row["vei_nro_gestor"]
        latitude = real_time_row["latitude"]
        longitude = real_time_row["longitude"]
        linha = real_time_row["linha"]
        nome_itinerario = real_time_row["nomeItinerario"]
        inicio_viagem = real_time_row["inicio_viagem"]
        comunicacao = real_time_row["comunicacao"]
        dia_da_semana = comunicacao.weekday()
        hora_atual = comunicacao.hour
        sentido_declarado = map_direction(nome_itinerario)

        trip_id = self.get_trip_id(bus_id, linha, comunicacao, inicio_viagem, latitude, longitude, sentido_declarado, use_cache)
        if trip_id is None: 
            print(f"Null tripid returned for {linha}.")
            return None

        trip_shapes_stops = self.trip_shapes_stops[self.trip_shapes_stops.trip_id == trip_id]
        trip_stops = self.trip_stops[self.trip_stops.trip_id == trip_id]

        self.register_current_stop(bus_id, latitude, longitude, trip_id, inicio_viagem, comunicacao, trip_shapes_stops, trip_stops)
        self.fix_current_trip_id(bus_id, trip_id, inicio_viagem)

        try:
            next_stops, residual_distance, previous_stop_id = self.get_next_stops(latitude, longitude, trip_shapes_stops, trip_stops, first_accepted_stop)
        except:
            print(f"Não foi possível encontrar stops para {trip_id}")
            return pd.DataFrame()
        
        if len(next_stops) == 0:
            return pd.DataFrame()

        # Tempo Residual no Trecho Atual
        if residual_distance > 0:
            stop_anterior = previous_stop_id
            stop_posterior = next_stops.iloc[0].stop_id

            pred = self.get_prediction(stop_anterior, stop_posterior, dia_da_semana, hora_atual)
            tempo_residual = pred*residual_distance
        else:
            tempo_residual = timedelta(minutes=0)

        # Predicoes de cada trecho
        if len(next_stops) > 1:
            predicoes = next_stops.iloc[:-1].apply(
                lambda row: self.get_prediction(row.stop_id, row.next_stop_id, dia_da_semana, hora_atual),
                axis=1
            ).tolist()
            predicoes.insert(0,0)
        else:
            predicoes = [0]

        # Predicao final para cada stop seguinte
        predicoes_horario = pd.to_timedelta(pd.Series(predicoes)).cumsum() + comunicacao + tempo_residual
        
        predicao_final = pd.DataFrame({
            'trip_id': trip_id,
            'linha': linha,
            'chegada': predicoes_horario.values,
            'stop_name': next_stops.stop_name.values,
            'stop_id': next_stops.stop_id.values,
            'latitude': next_stops.latitude.values,
            'longitude': next_stops.longitude.values,
            'bus_id': bus_id,
            'communication': comunicacao,
            'first_communication': inicio_viagem
        })

        return predicao_final
    

    def get_model(self):
        # TODO: uso apenas momentaneo, vai ser uma api separada
        stops_path = os.path.join(current_dir, f'../Modelos/Mediana/geral.parquet')
        modelo = pd.read_parquet(stops_path, engine='fastparquet')
        self.model = modelo


    def predict_all_arrivals(self):
        self.capture_real_time_data()
        self.capture_oficial_depature_times()
        
        # Predicoes para os pontos iniciais a partir dos dados oficiais de departure
        lista_predicoes = self.df_departure_times.apply(
            lambda row: self.predict_individual_arrivals(row, 1, use_cache=False).iloc[:FIRST_ACCEPTED_STOP], 
            axis=1
        ).values
        predicoes_departures = pd.concat(lista_predicoes, ignore_index=True)

        # Predicoes dos dados em tempo real para os stops que estejam em uma sequencia maior ou igual ao FIRST_ACCEPTED_STOP 
        lista_predicoes = self.df_real_time.apply(
            lambda row: self.predict_individual_arrivals(row, FIRST_ACCEPTED_STOP), 
            axis=1
        ).values
        predicoes_real_time = pd.concat(lista_predicoes, ignore_index=True)

        return pd.concat([predicoes_departures, predicoes_real_time], axis=0, ignore_index=True).sort_values("chegada")
