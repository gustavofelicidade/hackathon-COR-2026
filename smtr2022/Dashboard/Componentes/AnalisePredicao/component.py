import pandas as pd
import streamlit as st
import pyarrow.parquet as pq
import pyarrow.compute as pc
import os
import plotly.express as px
import pydeck as pdk
import time
from datetime import datetime, date

from Utils.shared_info import global_state


class AnalisePredicao:

    def coleta_dados(self):
        all_next_stops = pd.read_parquet(f"{global_state['real_time_predictions_folder']}/all_next_stops.parquet", engine='fastparquet')
        all_next_stops.bus_id = all_next_stops.bus_id.astype(str)

        most_recent_next_stops = all_next_stops.sort_values("prediction_time").groupby(["bus_id", "stop_id"]).last().reset_index()
        self.most_recent_next_stops = most_recent_next_stops

        real_time = pq.read_table(os.path.join(global_state['real_time_predictions_folder'], "real_time/"))
        self.real_time = real_time

    def get_bus_id_param(self):
        params = st.experimental_get_query_params()
        return params.get("bus_id")[0] if 'bus_id' in params.keys() else None

    
    def draw_map_predictions(self, df_real_time, df_most_recent_next_stops):
        df_real_time = df_real_time.copy()
        df_most_recent_next_stops = df_most_recent_next_stops.copy()

        chegadas_datetime = df_most_recent_next_stops.chegada

        df_real_time["comunicacao"] = df_real_time["comunicacao"].dt.strftime('%H:%M:%S')
        df_most_recent_next_stops["chegada"] = df_most_recent_next_stops["chegada"].dt.strftime('%H:%M:%S')
        
        st.pydeck_chart(
            pdk.Deck(
                map_style='light',
                map_provider='mapbox',
                initial_view_state=pdk.ViewState(
                    latitude=df_real_time.iloc[0].latitude,
                    longitude=df_real_time.iloc[0].longitude,
                    zoom=13,
                    # pitch=60,
                ),                
                layers=[
                    pdk.Layer(
                        'ScatterplotLayer',
                        data=df_most_recent_next_stops[chegadas_datetime >= datetime.now()].rename(columns={"chegada": "hora"}),
                        get_position='[longitude, latitude]',
                        get_radius=100,
                        get_fill_color=[255,10,10,150],
                        pickable=True
                    ),
                    pdk.Layer(
                        'ScatterplotLayer',
                        data=df_most_recent_next_stops[chegadas_datetime < datetime.now()].rename(columns={"chegada": "hora"}),
                        get_position='[longitude, latitude]',
                        get_radius=40,
                        get_fill_color=[150,10,10,150],
                        pickable=True
                    ),
                    pdk.Layer(
                        'ScatterplotLayer',
                        data=df_real_time.rename(columns={"comunicacao": "hora"}).assign(stop_name="[Real Time]"),
                        get_position='[longitude, latitude]',
                        get_radius=30,
                        get_fill_color=[10,10,200,150],
                        pickable=True
                    )
                ],
                tooltip={"text": "{hora} {stop_name}"}
            )
        )


    def draw(self):
        st.markdown("## Comparação de Predição")
        
        self.coleta_dados()

        if st.button("Recoletar Dados"):
            st.write("Dados Recoletados")
            self.coleta_dados()

        list_bus_id = self.most_recent_next_stops['bus_id'].unique().astype(str).tolist()
        url_bus_id = str(self.get_bus_id_param())
        st.write(f"Onibus {url_bus_id} selecionado pela URL. Está na lista? {url_bus_id in list_bus_id}")

        index_bus_id = list_bus_id.index(url_bus_id) if url_bus_id in list_bus_id else 0
        id_onibus = st.selectbox("ID Ônibus Escolhido", list_bus_id, index=index_bus_id)

        st.markdown("### Predições")
        df_most_recent_next_stops = self.most_recent_next_stops[self.most_recent_next_stops.bus_id == id_onibus].sort_values("chegada")
        st.dataframe(df_most_recent_next_stops)

        st.markdown("### Real Time")
        first_communication = df_most_recent_next_stops["first_communication"].iloc[0]
        df_real_time = self.real_time.filter(
            pc.and_(
                pc.greater_equal(self.real_time['inicio_viagem'], first_communication),
                pc.equal(self.real_time['vei_nro_gestor'], int(id_onibus))
            )
        ).to_pandas().sort_values("comunicacao", ascending=False)
        df_real_time = df_real_time[df_real_time["inicio_viagem"] == df_real_time["inicio_viagem"].max()] # remove corridas antigas
        st.dataframe(df_real_time)

        st.markdown("### Mapa Predições vs Real Time")
        self.draw_map_predictions(df_real_time, df_most_recent_next_stops)