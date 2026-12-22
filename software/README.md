# Программное обеспечение (`software/`)

## Компоненты
- `software/src/analyze_particles.py` — калибровка масштаба по миллиметровке, flat-field коррекция, сегментация частиц кофе, расчёт эквивалентных диаметров и построение гистограмм фракций.
- `software/src/analyze_experiments.py` — обработка сырой таблицы `data/raw/runs.csv`, расчёт $\eta_{\text{сб}}$, случайных, приборных и полных погрешностей и построение графика `efficiency_comparison.png`.

## Среда и запуск
- Язык: Python 3.14 (поддерживается Python 3.10+).
- Зависимости: перечислены в корневом `requirements.txt` (`numpy`, `pandas`, `matplotlib`, `pillow`, `scipy`).
- Запуск обработки экспериментов:
  ```bash
  python software/src/analyze_experiments.py
  ```
- Запуск анализа частиц:
  ```bash
  python software/src/analyze_particles.py
  ```
