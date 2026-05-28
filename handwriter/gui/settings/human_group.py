"""Группа: «человечность» — все случайные джиттеры рукописи."""
from .widgets import Group, make_float, make_int, make_check


def build_human_group(cfg, on_change) -> Group:
    g = Group(
        "✍ Эффекты рукописи",
        "Случайные отклонения, делающие текст похожим на живой почерк. "
        "Все значения — амплитуды (max отклонение в обе стороны)."
    )
    H = cfg.human

    g.add_subtitle("Отдельные буквы")
    g.add(make_float("Сдвиг по X",         H.jitter_pos_x,
                     lambda v: setattr(H, "jitter_pos_x", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Сдвиг по Y",         H.jitter_pos_y,
                     lambda v: setattr(H, "jitter_pos_y", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Поворот буквы",      H.jitter_rot,
                     lambda v: setattr(H, "jitter_rot", v), on_change,
                     minimum=0, maximum=15, suffix="°", step=0.1, decimals=2))
    g.add(make_float("Колебание размера",  H.char_size_jitter,
                     lambda v: setattr(H, "char_size_jitter", v), on_change,
                     minimum=0, maximum=0.5, step=0.01, decimals=3))
    g.add(make_float("Дрейф базовой линии", H.char_baseline_drift,
                     lambda v: setattr(H, "char_baseline_drift", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Разрядка между буквами", H.letter_spacing_jitter,
                     lambda v: setattr(H, "letter_spacing_jitter", v), on_change,
                     minimum=0, maximum=5, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Разброс ширины пробела", H.space_width_jitter,
                     lambda v: setattr(H, "space_width_jitter", v), on_change,
                     minimum=0, maximum=1, step=0.01, decimals=3))

    g.add_separator()
    g.add_subtitle("Слова")
    g.add(make_float("Поворот слова",       H.word_rot_jitter,
                     lambda v: setattr(H, "word_rot_jitter", v), on_change,
                     minimum=0, maximum=10, suffix="°", step=0.1, decimals=2))
    g.add(make_float("Сдвиг слова по Y",    H.word_baseline_jitter,
                     lambda v: setattr(H, "word_baseline_jitter", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))

    g.add_separator()
    g.add_subtitle("Строки")
    g.add(make_float("Случайный старт строки", H.line_start_jitter_mm,
                     lambda v: setattr(H, "line_start_jitter_mm", v), on_change,
                     minimum=0, maximum=5, suffix="мм", step=0.1, decimals=2))
    g.add(make_float("Систем. уклон к низу",   H.line_start_drift_mm,
                     lambda v: setattr(H, "line_start_drift_mm", v), on_change,
                     minimum=-5, maximum=5, suffix="мм", step=0.1, decimals=2))
    g.add(make_float("Амплитуда волны",        H.line_wave_amplitude,
                     lambda v: setattr(H, "line_wave_amplitude", v), on_change,
                     minimum=0, maximum=10, suffix="px", step=0.1, decimals=2))
    g.add(make_float("Частота волны",          H.line_wave_frequency,
                     lambda v: setattr(H, "line_wave_frequency", v), on_change,
                     minimum=0, maximum=0.1, step=0.001, decimals=4))
    g.add_separator()
    g.add_subtitle("Переносы слов")

    
    HY = cfg.hyphen
    g.add(make_check("Включить переносы",        HY.enabled,
                     lambda v: setattr(HY, "enabled", v), on_change))
    g.add(make_float("Шанс переноса",            HY.hyphen_chance,
                     lambda v: setattr(HY, "hyphen_chance", v), on_change,
                     minimum=0, maximum=1, step=0.05, decimals=2))
    g.add(make_int(  "Мин. длина слова",         HY.min_word_length,
                     lambda v: setattr(HY, "min_word_length", v), on_change,
                     minimum=3, maximum=20))
    g.add(make_int(  "Мин. букв слева от дефиса", HY.min_left,
                     lambda v: setattr(HY, "min_left", v), on_change,
                     minimum=1, maximum=10))
    g.add(make_int(  "Мин. букв справа от дефиса", HY.min_right,
                     lambda v: setattr(HY, "min_right", v), on_change,
                     minimum=1, maximum=10))
    return g