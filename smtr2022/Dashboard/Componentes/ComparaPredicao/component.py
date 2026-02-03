import pandas as pd
import streamlit as st

from Utils.shared_info import global_state


class ComparaPredicao:

    def coleta_dados(self):
        self.all_next_stops = pd.read_parquet(f"{global_state['real_time_predictions_folder']}/all_next_stops.parquet", engine='fastparquet')

    def draw(self):
        st.markdown("## Comparação de Predição")

        self.coleta_dados()

        ids_onibus = st.multiselect("ID Ônibus Escolhido", self.all_next_stops['bus_id'].unique())
        hora_min = st.time_input("Horario Minimo", self.all_next_stops['prediction_time'].min())

        df_filtered = self.all_next_stops[self.all_next_stops.bus_id.isin(ids_onibus)]

        st.dataframe(df_filtered)