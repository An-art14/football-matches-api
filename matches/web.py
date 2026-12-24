from flask import Blueprint, render_template
from matches.api import MATCHES

# Создаем Blueprint для визуальной (HTML) части веб-сервиса
# Указываем локальные папки templates и static внутри пакета matches
web_bp = Blueprint(
    'web',
    __name__,
    template_folder='templates',
    static_folder='static'
)


@web_bp.route('/')
def index():
    """Отображение HTML-страницы со сводной таблицей футбольных матчей"""
    return render_template('index.html', matches=MATCHES)
