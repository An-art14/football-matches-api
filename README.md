Football Matches API

RESTful веб-сервис на базе фреймворка Flask и расширения Flask-RESTX с автоматической документацией Swagger UI и веб-интерфейсом (Blueprint) для хранения, сортировки и анализа статистики футбольных матчей.

Возможности сервиса

• CRUD-операции: получение списка матчей, поиск матча по ID, добавление новых записей, обновление и удаление существующих.
• Сортировка: фильтрация списка матчей по любому полю модели (id, home_team, away_team, tournament, home_goals, away_goals, attendance, ticket_price) по возрастанию (asc) и убыванию (desc).
• Аналитика (/matches/stats): автоматический расчёт минимального (min), максимального (max) и среднего (avg) значений по всем числовым показателям.
• Веб-интерфейс (/web/): отображение актуальной таблицы результатов на базе HTML/CSS и шаблонизатора Jinja2.

Структура проекта

Показать код
Скачать диаграмму в формате SVG

Локальный запуск

1. Клонируйте репозиторий и перейдите в директорию проекта:bash
git clone https://github.com/An-art14/football-matches-api.git
cd football-matches-api

2. Создайте и активируйте виртуальное окружение (macOS / Linux):bash
python3 -m venv venv
source venv/bin/activate

3. Установите зависимости:bash
pip install -r requirements.txt

4. Создайте файл .env в корне проекта:env
FLASK_APP=main.py
FLASK_ENV=development
PORT=5000

5. Запустите сервер разработки:bash
python main.py

	• Swagger UI (документация и тестирование API): http://127.0.0.1:5000/
	• Веб-интерфейс (таблица матчей): http://127.0.0.1:5000/web/

Деплой (PaaS)

Для запуска в продакшн-среде используется WSGI-сервер Gunicorn (прописан в Procfile):
bash
gunicorn -w 2 -b 0.0.0.0:5000 main:app