from Preprocessamento.brt_stops_preprocessing import save_brt_stops
from Preprocessamento.brt_departures_preprocessing import save_frequencies_info
from Preprocessamento.brt_shapes_stops_preprocessing import save_shapes_stops
from Preprocessamento.brt_registros_preprocessing import save_registros_gps
from Preprocessamento.brt_intervals_preprocessing import save_intervals

from Predicao import modelo_media
from Predicao import modelo_mediana

if __name__ == "__main__":
    save_brt_stops()
    save_frequencies_info()
    save_shapes_stops()
    save_registros_gps()
    save_intervals()

    modelo_media.save_model()
    modelo_mediana.save_model()