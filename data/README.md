# Описание данных (`data/`)

Пути в реестре `data/experiments.csv` отсчитываются от корня репозитория.

## Структура каталога
- `data/raw/microscope_frames/` — исходные резкие кадры (1920×1080, JPEG), извлечённые из видеозаписей цифрового микроскопа `MOVI0009.avi`–`MOVI0021.avi`:
  - `MOVI0010_best.jpg` — пустая миллиметровка (1 клетка = $10{,}0\text{ мм}$, 10 делений по $1{,}0\text{ мм}$) для калибровки и flat-field коррекции.
  - `MOVI0014_best.jpg` — мелкая фракция кофе.
  - `MOVI0009_best.jpg`, `MOVI0011_best.jpg`, `MOVI0015_best.jpg`, `MOVI0016_best.jpg`, `MOVI0021_best.jpg` — крупная фракция кофе.
  - `MOVI0012_best.jpg`, `MOVI0013_best.jpg` (дубли поля зрения `MOVI0011`) и `MOVI0017_best.jpg` (дубль `MOVI0016`) в расчёт не включались.
- `data/processed/particles_measurements.csv` — измерения 278 частиц:
  - `image` — имя файла снимка;
  - `particle_id` — порядковый номер частицы на снимке;
  - `area_px` — площадь проекции в пикселях;
  - `area_mm2` — площадь проекции в $\text{мм}^2$;
  - `diameter_mm` — эквивалентный диаметр $d = 2\sqrt{A/\pi}$ в мм;
  - `diameter_um` — эквивалентный диаметр в мкм.
- `data/processed/particles_summary.csv` — сводная статистика по каждому снимку.
- `data/processed/fractions_summary.csv` — сравнение мелкой и крупной фракций.

Десятичный разделитель в CSV — точка (`.`). Пропуски отсутствуют.
