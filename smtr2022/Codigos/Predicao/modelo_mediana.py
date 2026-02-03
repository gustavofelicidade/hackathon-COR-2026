import pandas as pd
import os


current_dir = os.path.dirname(__file__)


def get_intervalos():
    """ Obtem os dados de intervalo de tempo para cada trecho historico percorrido """

    path = os.path.join(current_dir, "../../Dados/intervalo_trechos/intervalo_trechos.parquet")
    df_intervalos = pd.read_parquet(path, engine='fastparquet')
    
    df_intervalos["tempo_saida"] = pd.to_datetime(df_intervalos["tempo_saida"])
    df_intervalos["tempo_chegada"] = pd.to_datetime(df_intervalos["tempo_chegada"])
    df_intervalos["delta_tempo"] = pd.to_timedelta(df_intervalos["delta_tempo"])

    df_intervalos["hora"] = df_intervalos["tempo_saida"].dt.hour
    df_intervalos["dia_da_semana"] = df_intervalos.tempo_saida.dt.dayofweek
    df_intervalos["data"] = df_intervalos.tempo_saida.dt.date
    df_intervalos["horario"] = df_intervalos.tempo_saida.dt.time

    return df_intervalos


def get_day_hour_index():
    """ Retorna um multindex com cada dia da semana e hora possivel, para realizar reindex e preenchimento """

    return pd.MultiIndex.from_product([range(0,7), range(0,24)], names=["dia_da_semana", "hora"])


def fill_hours(df, cols, day_hour_index):
    """ Preenche os dia-horas inexistentes no dataframe com o valor médio """

    fill_value = df["delta_tempo"].mean()
    return df.set_index(cols).reindex(day_hour_index)[["delta_tempo"]].fillna(fill_value).reset_index()


def save_model():
    print("Iniciando o processamento do modelo...")
    df_intervalos = get_intervalos()

    modelo = (
        df_intervalos
        .groupby(['stop_id_origem', 'stop_id_destino', 'dia_da_semana', 'hora'])["delta_tempo"]
        .median()
        .sort_index()
    )

    day_hour_index = get_day_hour_index()
    modelo_filled = (
        modelo.reset_index()
        .groupby(['stop_id_origem', 'stop_id_destino'])
        .apply(fill_hours, ['dia_da_semana', 'hora'], day_hour_index)
        .reset_index(['stop_id_origem', 'stop_id_destino'])
    )

    modelo_filled["delta_tempo_minuto"] = modelo_filled.delta_tempo.dt.seconds.div(60.0)

    path = os.path.join(current_dir, "../../Modelos/Mediana/geral.parquet")
    modelo_filled.to_parquet(path, engine='fastparquet')

    print("Modelo de Mediana salvo.")