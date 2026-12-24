import os
from flask import Flask
from flask_restx import Api
from dotenv import load_dotenv

# Импортируем пространство имен REST API и Blueprint визуальной части
from matches.api import api as matches_ns
from matches.web import web_bp

# Загружаем переменные окружения из файла .env
load_dotenv()

# Создаем основной экземпляр приложения Flask
app = Flask(__name__)

# Инициализируем API с автоматической документацией Swagger UI
# По умолчанию документация будет доступна по адресу http://127.0.0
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
    # Читаем порт и режим отладки из переменных окружения (.env)
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('FLASK_ENV') == 'development'
    app.run(debug=debug_mode, port=port)
