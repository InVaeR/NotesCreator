"""Параметры «человечности» — все случайные отклонения от машинописного вида."""
from dataclasses import dataclass


@dataclass
class HumanConfig:
    # ----- символы -----
    jitter_pos_x:        float = 0.4    # было 1.5
    jitter_pos_y:        float = 0.6    # было 2.0
    jitter_rot:          float = 1.2    # было 2.5 (градусы)
    char_size_jitter:    float = 0.03   # было 0.08 (±доля от размера)
    char_baseline_drift: float = 0.4    # было 1.0 (px)

    # ----- слова -----
    word_rot_jitter:       float = 0.8  # было 1.5
    word_size_jitter:      float = 0.02 # было 0.04
    word_baseline_jitter:  float = 0.5  # было 1.2

    # ----- строки -----
    line_wave_amplitude:    float = 0.6 # было 1.5
    line_wave_frequency:    float = 0.008  # было 0.012
    space_width_jitter:     float = 0.10  # было 0.25  ← это главное! огромные пробелы из-за этого
    letter_spacing_jitter:  float = 0.15  # было 0.6   ← и это! разрывало буквы внутри слов

    # ----- начало строки -----
    line_start_jitter_mm: float = 0.8   # было 2.0
    line_start_drift_mm:  float = 0.3   # было 1.0