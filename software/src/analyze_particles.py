"""
Анализ размеров гранул кофе по кадрам с микроскопа (методика ИИ/CV на Python).
- Калибровка масштаба: по сетке тетрадного листа 5x5 мм на калибровочном снимке MOVI0010.
- Плоскостная коррекция (flat-field) по сглаженному фону MOVI0010 для устранения виньетирования.
- Сегментация частиц по цветовому контрасту (коричневый кофе на светлом фоне).
- Расчёт площади A и эквивалентного диаметра d = 2 * sqrt(A / pi).
- Сохранение изображений с контурами, таблиц CSV и гистограммы распределения по долям частиц.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
from scipy import ndimage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(BASE_DIR, "frames")
CONTOURS_DIR = os.path.join(BASE_DIR, "contours")
os.makedirs(CONTOURS_DIR, exist_ok=True)

# Шаг крупной клетки миллиметровки (10.0 мм, 10 делений по 1 мм) измерен по MOVI0010:
# среднее по X (628, 626 px) и Y (623 px) = 625.67 px => 1 мм = 62.57 px
GRID_PX = 625.67
GRID_MM = 10.0
PX_PER_MM = GRID_PX / GRID_MM  # 62.567 px/mm

# Порог площади для отсечения мелкой бумажной пыли / шума (120 px ~ 0.031 мм^2, d >= 0.20 мм)
MIN_AREA_PX = 120

# 6 уникальных полей зрения (MOVI0012/13 дублируют MOVI0011, MOVI0017 дублирует MOVI0016)
UNIQUE_IMAGES = ["MOVI0009", "MOVI0011", "MOVI0014", "MOVI0015", "MOVI0016", "MOVI0021"]


def main():
    bg_path = os.path.join(FRAMES_DIR, "MOVI0010_best.jpg")
    bg_im = Image.open(bg_path).convert("RGB")
    bg_arr = np.asarray(bg_im, dtype=np.float32)
    bg_smooth = np.stack([ndimage.gaussian_filter(bg_arr[:, :, c], sigma=35) for c in range(3)], axis=2)

    rows = []
    summary = []

    for name in UNIQUE_IMAGES:
        img_path = os.path.join(FRAMES_DIR, f"{name}_best.jpg")
        im = Image.open(img_path).convert("RGB")
        arr = np.asarray(im, dtype=np.float32)

        # Flat-field нормализация
        norm = np.clip(arr / np.maximum(bg_smooth, 10.0) * 220.0, 0, 255)
        R, G, B = norm[:, :, 0], norm[:, :, 1], norm[:, :, 2]
        gray = 0.299 * R + 0.587 * G + 0.114 * B

        # Кофе имеет тёплый коричневый цвет (R > B) и заметно темнее бумаги
        mask = (((B < 145) & ((R - B) > 22)) | ((gray < 120) & ((R - B) > 12)))

        # Исключаем штамп даты/времени в левом нижнем углу и 5-px рамку
        mask[1015:, :340] = False
        mask[:5, :] = False
        mask[-5:, :] = False
        mask[:, :5] = False
        mask[:, -5:] = False

        mask = ndimage.binary_closing(mask, structure=np.ones((5, 5)))
        mask = ndimage.binary_fill_holes(mask)
        mask = ndimage.binary_opening(mask, structure=np.ones((5, 5)))

        labeled, n_obj = ndimage.label(mask)
        objs = ndimage.find_objects(labeled)

        valid_mask = np.zeros_like(mask)
        count_valid = 0
        diams_mm = []
        centers = []

        for idx in range(1, n_obj + 1):
            sl = objs[idx - 1]
            if sl is None:
                continue
            sub = labeled[sl] == idx
            area_px = int(sub.sum())
            if area_px < MIN_AREA_PX:
                continue
            valid_mask[sl] |= sub
            count_valid += 1
            area_mm2 = area_px / (PX_PER_MM ** 2)
            d_mm = 2.0 * np.sqrt(area_mm2 / np.pi)
            diams_mm.append(d_mm)
            cy = int(sl[0].start + (sl[0].stop - sl[0].start) / 2)
            cx = int(sl[1].start + (sl[1].stop - sl[1].start) / 2)
            centers.append((cx, cy, count_valid))
            rows.append({
                "image": name,
                "particle_id": count_valid,
                "area_px": area_px,
                "area_mm2": round(area_mm2, 5),
                "diameter_mm": round(d_mm, 4),
                "diameter_um": round(d_mm * 1000.0, 1),
            })

        eroded = ndimage.binary_erosion(valid_mask, structure=np.ones((5, 5)))
        border = valid_mask ^ eroded
        vis_arr = np.asarray(im).copy()
        vis_arr[border] = [0, 255, 0]
        vis = Image.fromarray(vis_arr)
        draw = ImageDraw.Draw(vis)
        for cx, cy, cid in centers:
            draw.text((cx - 8, cy - 6), str(cid), fill=(255, 255, 0))
        vis.save(os.path.join(CONTOURS_DIR, f"{name}_contours.jpg"), quality=92)

        d_arr = np.array(diams_mm)
        summary.append({
            "image": name,
            "N": count_valid,
            "d_min_mm": round(float(d_arr.min()), 3),
            "d_q25_mm": round(float(np.percentile(d_arr, 25)), 3),
            "d_median_mm": round(float(np.median(d_arr)), 3),
            "d_mean_mm": round(float(d_arr.mean()), 3),
            "d_q75_mm": round(float(np.percentile(d_arr, 75)), 3),
            "d_max_mm": round(float(d_arr.max()), 3),
        })

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(BASE_DIR, "particles_measurements.csv"), index=False)
    df_sum = pd.DataFrame(summary)
    df_sum.to_csv(os.path.join(BASE_DIR, "particles_summary.csv"), index=False)

    # Гистограмма распределения по долям частиц (%)
    d_all = df["diameter_mm"].values
    med = float(np.median(d_all))
    mean = float(np.mean(d_all))

    bins = np.arange(0.0, 6.0 + 0.5, 0.5)
    weights = np.ones_like(d_all) / len(d_all) * 100.0

    plt.figure(figsize=(8, 4.8), dpi=150)
    plt.hist(d_all, bins=bins, weights=weights, color="#6b4423", edgecolor="black", alpha=0.85)
    plt.axvline(med, color="red", linestyle="--", linewidth=2, label=f"Медиана = {med:.2f} мм")
    plt.axvline(mean, color="blue", linestyle=":", linewidth=2, label=f"Среднее = {mean:.2f} мм")
    plt.xlabel("Эквивалентный диаметр частиц d, мм")
    plt.ylabel("Доля частиц, %")
    plt.title(f"Распределение гранул кофе по размерам (N = {len(d_all)}, 6 снимков)")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_DIR, "particles_histogram.png"))
    plt.close()

    print(df_sum.to_string(index=False))
    print(f"\nИТОГО: N={len(df)}, медиана={med:.3f} мм, среднее={mean:.3f} мм, "
          f"min={d_all.min():.3f} мм, max={d_all.max():.3f} мм")


if __name__ == "__main__":
    main()
