"""Парсер цен с books.toscrape.com.
Собирает текущие цены и дописывает их в историю.
"""
import os
import time
from datetime import datetime
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
SITE_ROOT = "http://books.toscrape.com/"
DATA_DIR = "data"
PAGES = 3  # 20 книг на страницу → ~60 товаров


def parse_price(text: str) -> float:
    """'£51.77' -> 51.77"""
    return float(text.replace("£", "").strip())


def parse_rating(class_list: list) -> str:
    """'star-rating Three' -> 'Three'"""
    return class_list[1] if len(class_list) > 1 else "None"


def scrape_page(page_num: int) -> list:
    url = BASE_URL.format(page_num)
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"⚠️  Страница {page_num} недоступна: {e}")
        return []

    resp.encoding = "utf-8"

    soup = BeautifulSoup(resp.text, "html.parser")
    items = []
    for article in soup.select("article.product_pod"):
        title_el = article.select_one("h3 a")
        price_el = article.select_one("p.price_color")
        rating_el = article.select_one("p.star-rating")
        if not (title_el and price_el and rating_el):
            continue
        items.append({
            "title": title_el["title"],
            "price": parse_price(price_el.text),
            "rating": parse_rating(rating_el["class"]),
            "link": urljoin(SITE_ROOT, title_el["href"]),
        })
    return items


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")

    all_books = []
    for page in range(1, PAGES + 1):
        print(f"Парсинг страницы {page}...")
        all_books.extend(scrape_page(page))
        time.sleep(0.5)  # вежливая пауза

    df = pd.DataFrame(all_books)
    df["date"] = today
    print(f"✅ Собрано товаров: {len(df)}")

    current_path = os.path.join(DATA_DIR, "current_prices.csv")
    df[["title", "price", "rating", "link"]].to_csv(current_path, index=False)

    history_path = os.path.join(DATA_DIR, "price_history.csv")
    if os.path.exists(history_path):
        old = pd.read_csv(history_path)
        old = old[old["date"] != today]  # перезаписываем сегодняшний срез
        df = pd.concat([old, df], ignore_index=True)

    df.to_csv(history_path, index=False)
    print(f"💾 Сохранено: {current_path} и {history_path}")


if __name__ == "__main__":
    main()