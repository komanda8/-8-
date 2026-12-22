"""
Обработка результатов 6 экспериментов по улавливанию крупной и мелкой фракций кофе.
Расчёт доли собранной массы eta_cb = m_cb / m_pod, разброса, приборной и полной погрешностей,
а также построение итогового графика сравнения фракций.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_PATH = os.path.join(ROOT_DIR, "data", "raw", "runs.csv")
PROC_DIR = os.path.join(ROOT_DIR, "data", "processed")
FIG_ANALYSIS = os.path.join(ROOT_DIR, "analysis", "figures", "efficiency_comparison.png")
FIG_REPORT = os.path.join(ROOT_DIR, "report", "figures", "efficiency_comparison.png")

# Предполагаемая приборная погрешность весов по дискретности записи (0.1 г)
DELTA_M_G = 0.1


def main():
    df = pd.read_csv(RAW_PATH)
    df["m_loss_g"] = (df["m_fed_g"] - df["m_collected_g"]).round(2)
    df["eta"] = df["m_collected_g"] / df["m_fed_g"]
    df["eta_pct"] = (df["eta"] * 100.0).round(2)

    # Приборная погрешность одного прогона (метод переноса погрешностей)
    df["delta_eta_inst"] = df["eta"] * np.sqrt(
        (DELTA_M_G / df["m_collected_g"]) ** 2 + (DELTA_M_G / df["m_fed_g"]) ** 2
    )
    df["delta_eta_inst_pct"] = (df["delta_eta_inst"] * 100.0).round(2)

    df.to_csv(os.path.join(PROC_DIR, "runs_processed.csv"), index=False)

    summary_rows = []
    for series_id, grp in df.groupby("series_id", sort=True):
        eta_vals = grp["eta"].values
        n = len(eta_vals)
        mean_eta = float(np.mean(eta_vals))
        sd_eta = float(np.std(eta_vals, ddof=1))
        se_eta = sd_eta / np.sqrt(n)
        # Полуразмах
        half_range = float((eta_vals.max() - eta_vals.min()) / 2.0)
        # Приборная погрешность среднего (среднеквадратичная по n прогонам: sqrt(sum d_i^2)/n)
        inst_mean = float(np.sqrt(np.sum(grp["delta_eta_inst"].values ** 2)) / n)
        # Полная погрешность (через стандартную ошибку среднего + приборная)
        total_se = float(np.sqrt(se_eta ** 2 + inst_mean ** 2))
        # Полная погрешность с использованием выборочного СКО
        total_sd = float(np.sqrt(sd_eta ** 2 + inst_mean ** 2))

        summary_rows.append({
            "series_id": series_id,
            "fraction": grp["fraction"].iloc[0],
            "n_runs": n,
            "eta_mean_pct": round(mean_eta * 100, 2),
            "eta_sd_pct": round(sd_eta * 100, 2),
            "eta_se_pct": round(se_eta * 100, 2),
            "eta_half_range_pct": round(half_range * 100, 2),
            "delta_inst_pct": round(inst_mean * 100, 2),
            "delta_total_se_pct": round(total_se * 100, 2),
            "delta_total_sd_pct": round(total_sd * 100, 2),
            "eta_min_pct": round(float(eta_vals.min() * 100), 2),
            "eta_max_pct": round(float(eta_vals.max() * 100), 2),
        })

    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(os.path.join(PROC_DIR, "fractions_experiment_summary.csv"), index=False)

    print("=== ПРОГОНЫ ===")
    print(df[["run_id", "fraction", "m_fed_g", "m_collected_g", "m_loss_g", "eta_pct", "delta_eta_inst_pct"]].to_string(index=False))
    print("\n=== СВОДКА ПО ФРАКЦИЯМ ===")
    print(df_sum.to_string(index=False))

    # График сравнения долей собранной массы
    fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=150)

    # Порядок: сначала мелкая (d=0.84 мм), потом крупная (d=2.44 мм)
    order = ["EXP-02", "EXP-01"]
    labels = ["Мелкая фракция\n(d_med = 0.84 мм)", "Крупная фракция\n(d_med = 2.44 мм)"]
    colors = ["#d97706", "#5c3a21"]
    x_pos = np.array([0, 1])

    means = []
    errs = []
    for i, sid in enumerate(order):
        row = df_sum[df_sum["series_id"] == sid].iloc[0]
        means.append(row["eta_mean_pct"])
        errs.append(row["delta_total_sd_pct"])

    bars = ax.bar(x_pos, means, yerr=errs, capsize=7, width=0.48, color=colors,
                  alpha=0.82, edgecolor="black", error_kw={"elinewidth": 1.8, "ecolor": "black"})

    # Наносим точки отдельных прогонов
    rng = np.random.default_rng(42)
    for i, sid in enumerate(order):
        pts = df[df["series_id"] == sid]["eta_pct"].values
        jitter = rng.uniform(-0.07, 0.07, size=len(pts))
        ax.scatter(np.full_like(pts, x_pos[i], dtype=float) + jitter, pts,
                   color="white", edgecolor="black", s=55, zorder=5,
                   label="Отдельные прогоны" if i == 0 else None)

    for i, (m, e) in enumerate(zip(means, errs)):
        ax.text(x_pos[i], m + e + 2.5, f"{m:.1f} ± {e:.1f} %", ha="center", va="bottom", fontweight="bold")

    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Доля собранной массы η_сб, %")
    ax.set_ylim(0, 108)
    ax.set_title("Влияние размерной фракции частиц на эффективность сбора (n = 3)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(FIG_ANALYSIS)
    plt.savefig(FIG_REPORT)
    plt.close()


if __name__ == "__main__":
    main()
