import os

current_dir = os.path.dirname(__file__)
real_time_predictions_folder = os.path.join(current_dir, '../../RealTimePredictions')

global_state = {
    'real_time_predictions_folder': real_time_predictions_folder
}