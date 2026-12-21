"""Генерирует 7 дней истории цен, чтобы дашборд сразу показывал график.
Запускать ОДИН раз после parser.py. Реальные данные потом можно 
добавлять повторным запуском parser.py — история будет дописываться.
"""
import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

DATA_DIR = "data"
CURRENT = os.path.join(DATA_DIR, "current_prices.csv")
HISTORY = os.path.join(DATA_DIR, "price_history.csv")
DAYS = 7


def main():
    if not os.path.exists(CURRENT):
        print(f"❌ Не найден {CURRENT}. Сначала запустите: python parser.py")
        return

    np.random.seed(42)
    df = pd.read_csv(CURRENT)
    n = len(df)

    # У каждого товара — свой тренд: от -8% до +8%
    trends = np.random.uniform(-0.08, 0.08, size=n)

    today = datetime.now()
    frames = []

    for days_ago in range(DAYS, -1, -1):
        date = (today - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        day_df = df.copy()

        if days_ago > 0:
            progress = days_ago / DAYS  # 0 = сегодня, 1 = WEEK назад
            noise = np.random.uniform(-0.02, 0.02, size=n)
            factors = 1 + trends * progress + noise
            day_df["price"] = (day_df["price"] * factors).round(2)

        day_df["date"] = date
        frames.append(day_df)

    history = pd.concat(frames, ignore_index=True)
    history.to_csv(HISTORY, index=False)
    print(f"✅ История за {DAYS} дней: {len(history)} записей → {HISTORY}")


if __name__ == "__main__":
    main()