# Анализ и обработка данных (`analysis/`)

1. [План эксперимента (до основной серии)](experiment_plan.md)
2. Анализ частиц выполнен скриптом `software/src/analyze_particles.py`:
   - Калибровка: по сетке миллиметровки на `data/raw/microscope_frames/MOVI0010_best.jpg` ($625{,}67\text{ px} = 10{,}0\text{ мм}$, масштаб $62{,}57\text{ px/мм}$, контрольный кадр — `analysis/figures/MOVI0010_calibration.jpg`).
   - Визуальная проверка контуров: `analysis/figures/MOVI*_contours.jpg`.
   - Итоговые гистограммы: `analysis/figures/fractions_comparison_histogram.png` и `analysis/figures/particles_histogram.png`.
