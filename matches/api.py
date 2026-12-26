from flask_restx import Namespace, Resource, fields, reqparse

# Создаем пространство имен (Namespace) для группировки эндпоинтов футбольных матчей
api = Namespace('matches', description='Football matches management, sorting, and statistics')

# Основная модель данных футбольного матча (8 полей: 3 строковых и 5 числовых)
match_model = api.model('FootballMatch', {
    'id': fields.Integer(readonly=True, description='Уникальный идентификатор матча'),
    'home_team': fields.String(required=True, description='Команда хозяев', example='Спартак'),
    'away_team': fields.String(required=True, description='Команда гостей', example='Зенит'),
    'tournament': fields.String(required=True, description='Название турнира / лиги', example='РПЛ'),
    'home_goals': fields.Integer(required=True, description='Голы хозяев', example=2),
    'away_goals': fields.Integer(required=True, description='Голы гостей', example=1),
    'attendance': fields.Integer(required=True, description='Количество зрителей на стадионе', example=35000),
    'ticket_price': fields.Float(required=True, description='Средняя цена билета (руб.)', example=1500.0)
})

# Модель для частичного обновления (PATCH) — все поля опциональны
match_patch_model = api.model('FootballMatchPatch', {
    'home_team': fields.String(required=False, description='Команда хозяев', example='Спартак'),
    'away_team': fields.String(required=False, description='Команда гостей', example='Зенит'),
    'tournament': fields.String(required=False, description='Название турнира / лиги', example='РПЛ'),
    'home_goals': fields.Integer(required=False, description='Голы хозяев', example=3),
    'away_goals': fields.Integer(required=False, description='Голы гостей', example=1),
    'attendance': fields.Integer(required=False, description='Количество зрителей на стадионе', example=40000),
    'ticket_price': fields.Float(required=False, description='Средняя цена билета (руб.)', example=1800.0)
})

# Модель для отображения статистики по одному числовому полю (минимум, максимум, среднее)
field_stat_model = api.model('FieldStat', {
    'min': fields.Float(description='Минимальное значение'),
    'max': fields.Float(description='Максимальное значение'),
    'avg': fields.Float(description='Среднее арифметическое значение')
})

# Общая модель ответа для эндпоинта статистики
stats_response_model = api.model('StatsResponse', {
    'total_matches': fields.Integer(description='Общее количество матчей в базе'),
    'home_goals': fields.Nested(field_stat_model, description='Статистика голов хозяев'),
    'away_goals': fields.Nested(field_stat_model, description='Статистика голов гостей'),
    'attendance': fields.Nested(field_stat_model, description='Статистика посещаемости'),
    'ticket_price': fields.Nested(field_stat_model, description='Статистика стоимости билетов')
})

# Хранилище данных в оперативной памяти (предустановленный список матчей)
MATCHES = [
    {
        'id': 1,
        'home_team': 'Спартак',
        'away_team': 'ЦСКА',
        'tournament': 'РПЛ',
        'home_goals': 2,
        'away_goals': 2,
        'attendance': 38500,
        'ticket_price': 1800.0
    },
    {
        'id': 2,
        'home_team': 'Зенит',
        'away_team': 'Краснодар',
        'tournament': 'РПЛ',
        'home_goals': 3,
        'away_goals': 1,
        'attendance': 45200,
        'ticket_price': 2100.0
    },
    {
        'id': 3,
        'home_team': 'Локомотив',
        'away_team': 'Динамо',
        'tournament': 'Кубок России',
        'home_goals': 1,
        'away_goals': 0,
        'attendance': 19400,
        'ticket_price': 1200.0
    },
    {
        'id': 4,
        'home_team': 'Реал Мадрид',
        'away_team': 'Барселона',
        'tournament': 'Ла Лига',
        'home_goals': 3,
        'away_goals': 2,
        'attendance': 78000,
        'ticket_price': 8500.0
    }
]

# Автоматически получаем список всех полей из модели match_model для сортировки
ALLOWED_SORT_FIELDS = list(match_model.keys())

# Настраиваем парсер GET-параметров для реализации сортировки
sort_parser = reqparse.RequestParser()
sort_parser.add_argument(
    'sort_by',
    type=str,
    choices=ALLOWED_SORT_FIELDS,
    default='id',
    help='Имя поля для сортировки записей'
)
sort_parser.add_argument(
    'order',
    type=str,
    choices=['asc', 'desc'],
    default='asc',
    help='Направление сортировки: asc (по возрастанию) или desc (по убыванию)'
)


@api.route('/')
class MatchList(Resource):
    @api.doc('list_matches')
    @api.expect(sort_parser)
    @api.marshal_list_with(match_model)
    def get(self):
        """Получить список всех матчей с поддержкой сортировки по любому полю"""
        args = sort_parser.parse_args()
        sort_field = args['sort_by']
        reverse_order = (args['order'] == 'desc')

        # Регистронезависимая сортировка для строковых полей и прямая для числовых
        sorted_matches = sorted(
            MATCHES,
            key=lambda item: item[sort_field].lower() if isinstance(item[sort_field], str) else item[sort_field],
            reverse=reverse_order
        )
        return sorted_matches

    @api.doc('create_match')
    @api.expect(match_model, validate=True)
    @api.marshal_with(match_model, code=201)
    def post(self):
        """Добавить новую запись о футбольном матче"""
        data = api.payload
        new_id = max([m['id'] for m in MATCHES], default=0) + 1
        new_match = {
            'id': new_id,
            'home_team': data['home_team'],
            'away_team': data['away_team'],
            'tournament': data['tournament'],
            'home_goals': data['home_goals'],
            'away_goals': data['away_goals'],
            'attendance': data['attendance'],
            'ticket_price': data['ticket_price']
        }
        MATCHES.append(new_match)
        return new_match, 201


@api.route('/<int:id>')
@api.param('id', 'Уникальный идентификатор матча')
@api.response(404, 'Матч с указанным ID не найден')
class MatchItem(Resource):
    @api.doc('get_match')
    @api.marshal_with(match_model)
    def get(self, id):
        """Получить данные конкретного матча по его ID"""
        for match in MATCHES:
            if match['id'] == id:
                return match
        api.abort(404, f'Матч с ID {id} не найден')

    @api.doc('update_match')
    @api.expect(match_model, validate=True)
    @api.marshal_with(match_model)
    def put(self, id):
        """Полностью обновить все поля существующей записи о матче по ID"""
        for match in MATCHES:
            if match['id'] == id:
                data = api.payload
                match['home_team'] = data['home_team']
                match['away_team'] = data['away_team']
                match['tournament'] = data['tournament']
                match['home_goals'] = data['home_goals']
                match['away_goals'] = data['away_goals']
                match['attendance'] = data['attendance']
                match['ticket_price'] = data['ticket_price']
                return match
        api.abort(404, f'Матч с ID {id} не найден')

    @api.doc('patch_match')
    @api.expect(match_patch_model, validate=True)
    @api.marshal_with(match_model)
    def patch(self, id):
        """Частично обновить переданные поля существующей записи о матче по ID"""
        for match in MATCHES:
            if match['id'] == id:
                data = api.payload or {}
                for field_name in match_patch_model.keys():
                    if field_name in data and data[field_name] is not None:
                        match[field_name] = data[field_name]
                return match
        api.abort(404, f'Матч с ID {id} не найден')

    @api.doc('delete_match')
    @api.response(200, 'Запись успешно удалена')
    def delete(self, id):
        """Удалить запись о матче по ID"""
        for index, match in enumerate(MATCHES):
            if match['id'] == id:
                deleted = MATCHES.pop(index)
                return {
                    'message': f"Матч ID {id} ({deleted['home_team']} — {deleted['away_team']}) успешно удален"
                }
        api.abort(404, f'Матч с ID {id} не найден')


@api.route('/stats')
class MatchStats(Resource):
    @api.doc('get_matches_stats')
    @api.marshal_with(stats_response_model)
    def get(self):
        """Рассчитать минимум, максимум и среднее значение по всем числовым полям (исключая id)"""
        if not MATCHES:
            api.abort(404, 'Список матчей пуст, расчет статистики невозможен')

        # Динамически определяем числовые поля из схемы модели match_model, исключая идентификатор id
        numeric_fields = [
            name for name, field_obj in match_model.items()
            if isinstance(field_obj, (fields.Integer, fields.Float)) and name != 'id'
        ]
        stats = {'total_matches': len(MATCHES)}

        for field in numeric_fields:
            values = [m[field] for m in MATCHES]
            stats[field] = {
                'min': min(values),
                'max': max(values),
                'avg': round(sum(values) / len(values), 2)
            }
        return stats
