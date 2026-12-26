import os
import hashlib
import re
from flask import Flask, request
from flask_restx import Api
from dotenv import load_dotenv

# Импортируем пространство имен REST API и Blueprint визуальной части
from matches.api import api as matches_ns
from matches.web import web_bp

# Загружаем переменные окружения из файла .env
load_dotenv()

# Персональный токен верификации лабораторной работы
VERIFY_TOKEN = 'TUSUR-ARTYUHOVA-20261225-7A25CFA9'

# Создаем основной экземпляр приложения Flask
app = Flask(__name__)


def normalize_text(text: str) -> str:
    """Нормализация текстового тела ответа перед вычислением SHA-256"""
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    lines = [re.sub(r'\s+', ' ', line) for line in lines]
    return chr(10).join(lines)


@app.after_request
def add_verify_hash(response):
    """Добавление заголовка X-Verify-Hash для GET-запросов, содержащих токен верификации"""
    if (request.method == 'GET'
            and request.path.startswith('/matches')
            and response.status_code == 200
            and VERIFY_TOKEN in response.get_data(as_text=True)):
        body = response.get_data(as_text=True)
        normalized = normalize_text(body)
        response.headers['X-Verify-Hash'] = hashlib.sha256(
            normalized.encode('utf-8')
        ).hexdigest()
    return response


# Инициализируем API с автоматической документацией Swagger UI
api = Api(
    app=app,
    version='1.0',
    title='Football Matches API',
    description='RESTful web service for storing, sorting, and analyzing football match data'
)

# Подключаем пространство имен API по URL-префиксу /matches
api.add_namespace(matches_ns, path='/matches')

# Регистрируем Blueprint с HTML-интерфейсом по URL-префиксу /web
app.register_blueprint(web_bp, url_prefix='/web')

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('FLASK_ENV') == 'development'
    app.run(debug=debug_mode, port=port)
