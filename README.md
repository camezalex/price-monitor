# 📊 Мониторинг цен конкурентов (E-commerce)

Автоматический сбор цен с сайта
`books.toscrape.com` и визуализация динамики в Streamlit-дашборде.

## Что делает проект
- Парсит 60 товаров с пагинацией (`requests` + `BeautifulSoup`)
- Сохраняет текущие цены и историю в CSV
- Показывает дашборд: сводка, фильтры, таблица, график динамики, лидеры роста/падения

## Стек
Python · requests · BeautifulSoup4 · pandas · Streamlit

## Запуск

```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

pip install -r requirements.txt

python parser.py                  # собрать текущие цены
python generate_demo_history.py   # сгенерировать 7 дней истории (для демо)
streamlit run dashboard.py        # запустить дашборд