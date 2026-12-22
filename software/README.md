# Программное обеспечение (`software/`)

## Компоненты
- `software/src/analyze_particles.py` — скрипт для калибровки масштаба по миллиметровке, flat-field коррекции, сегментации частиц кофе, расчёта эквивалентных диаметров и построения гистограмм.

## Среда и запуск
- Язык: Python 3.14 (поддерживается Python 3.10+).
- Зависимости: перечислены в корневом `requirements.txt` (`numpy`, `pandas`, `matplotlib`, `pillow`, `scipy`).
- При запуске из `software/src/` скрипт ожидает кадры `MOVI*_best.jpg` в папке `frames/` рядом со скриптом (или путь можно адаптировать под `data/raw/microscope_frames/`).
- Команда запуска:
  ```bash
  python software/src/analyze_particles.py
  ```
