"""Streamlit-дашборд для мониторинга цен."""
import os

import pandas as pd
import streamlit as st

DATA_DIR = "data"
CURRENT = os.path.join(DATA_DIR, "current_prices.csv")
HISTORY = os.path.join(DATA_DIR, "price_history.csv")

st.set_page_config(page_title="Мониторинг цен", page_icon="📊", layout="wide")


@st.cache_data
def load_data():
    current = pd.read_csv(CURRENT)
    history = pd.read_csv(HISTORY) if os.path.exists(HISTORY) else None
    return current, history


if not os.path.exists(CURRENT):
    st.error("Нет данных. Запустите `python parser.py` в терминале.")
    st.stop()

current, history = load_data()

st.title("📊 Мониторинг цен на книги")
st.caption("Демо-проект: парсинг books.toscrape.com + визуализация динамики")

# ---------- Сводка ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Товаров в базе", len(current))
c2.metric("Средняя цена", f"£{current['price'].mean():.2f}")
c3.metric("Мин. цена", f"£{current['price'].min():.2f}")
c4.metric("Макс. цена", f"£{current['price'].max():.2f}")

st.divider()

# ---------- Фильтры ----------
st.subheader("🔍 Фильтры")
f1, f2 = st.columns(2)
with f1:
    ratings = ["One", "Two", "Three", "Four", "Five"]
    rating_filter = st.multiselect("Рейтинг", ratings, default=ratings)
with f2:
    search = st.text_input("Поиск по названию", "")

filtered = current[current["rating"].isin(rating_filter)]
if search:
    filtered = filtered[filtered["title"].str.contains(search, case=False, na=False)]

st.write(f"Показано товаров: **{len(filtered)}**")

# ---------- Таблица ----------
st.subheader("📋 Текущие цены")
table = filtered[["title", "price", "rating"]].copy()
table.columns = ["Название", "Цена (£)", "Рейтинг"]
table = table.sort_values("Цена (£)", ascending=False)
st.dataframe(table, use_container_width=True, hide_index=True)

# ---------- Динамика ----------
if history is not None and len(filtered) > 0:
    st.subheader("📈 Динамика цены")
    selected = st.selectbox("Выберите товар", filtered["title"].tolist())

    chart = (
        history[history["title"] == selected]
        .sort_values("date")
        .set_index("date")[["price"]]
    )
    chart.columns = ["Цена (£)"]

    st.line_chart(chart)

    first, last = chart["Цена (£)"].iloc[0], chart["Цена (£)"].iloc[-1]
    change = last - first
    pct = (change / first * 100) if first else 0

    m1, m2, m3 = st.columns(3)
    m1.metric("Цена в начале периода", f"£{first:.2f}")
    m2.metric("Цена сейчас", f"£{last:.2f}")
    m3.metric("Изменение", f"£{change:+.2f}", delta=f"{pct:+.1f}%",
              delta_color="inverse")

    # ---------- Лидеры ----------
    st.subheader("🏆 Лидеры изменения цен")
    st.caption("За весь период наблюдения")

    pivot = history.pivot_table(index="title", columns="date", values="price")
    if pivot.shape[1] >= 2:
        changes = (pivot[pivot.columns[-1]] / pivot[pivot.columns[0]] - 1) * 100
        changes = changes.dropna().sort_values()

        l1, l2 = st.columns(2)
        with l1:
            st.write("**📉 Сильнее всего подешевели**")
            for title, pct in changes.head(5).items():
                st.write(f"• {title[:50]} — **{pct:+.1f}%**")
        with l2:
            st.write("**📈 Сильнее всего подорожали**")
            for title, pct in changes.tail(5).iloc[::-1].items():
                st.write(f"• {title[:50]} — **{pct:+.1f}%**")
else:
    st.info("История недоступна. Запустите `python generate_demo_history.py`.")

st.divider()
st.caption("Данные: books.toscrape.com (тренировочный сайт). Проект для портфолио.")