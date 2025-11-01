# Organizations API

REST API приложение для справочника Организаций, Зданий и Деятельности.

## Стек технологий

- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- PostgreSQL
- Docker

## Запуск проекта

### Запуск через Docker Compose

```bash
docker-compose up --build
```

API будет доступен по адресу: `http://localhost:8000`

Swagger UI документация: `http://localhost:8000/docs`


### API Key

Для доступа к API используйте заголовок:
```
X-API-Key: test_api_key_12345
```

## API Endpoints

#### 1. Получить организации по зданию
```http
GET /api/v1/organizations/by-building/{building_id}
```

**Пример:**
```bash
curl -H "X-API-Key: test_api_key_12345" \
  http://localhost:8000/api/v1/organizations/by-building/1
```

#### 2. Получить организации по виду деятельности
```http
GET /api/v1/organizations/by-activity/{activity_id}
```

Возвращает все организации с указанным видом деятельности и всеми вложенными подкатегориями.

**Пример:**
```bash
curl -H "X-API-Key: test_api_key_12345" \
  http://localhost:8000/api/v1/organizations/by-activity/1
```

#### 3. Получить организации по местоположению
```http
GET /api/v1/organizations/by-location?latitude={lat}&longitude={lon}&radius={km}
```

Поддерживает два режима:
- **По радиусу:** `?latitude=55.7558&longitude=37.6173&radius=10`
- **По прямоугольнику:** `?latitude=55.7558&longitude=37.6173&min_lat=55.5&max_lat=55.9&min_lon=37.0&max_lon=38.0`

**Пример:**
```bash
curl -H "X-API-Key: test_api_key_12345" \
  "http://localhost:8000/api/v1/organizations/by-location?latitude=55.7558&longitude=37.6173&radius=100"
```

#### 4. Получить информацию об организации
```http
GET /api/v1/organizations/{organization_id}
```

Возвращает полную информацию включая телефоны.

**Пример:**
```bash
curl -H "X-API-Key: test_api_key_12345" \
  http://localhost:8000/api/v1/organizations/1
```

#### 5. Поиск организаций по названию
```http
GET /api/v1/organizations/search/by-name?name={query}
```

**Пример:**
```bash
curl -H "X-API-Key: test_api_key_12345" \
  "http://localhost:8000/api/v1/organizations/search/by-name?name=Рога"
```

### Здания

#### 6. Получить список всех зданий
```http
GET /api/v1/buildings
```

**Пример:**
```bash
curl -H "X-API-Key: test_api_key_12345" \
  http://localhost:8000/api/v1/buildings
```

## Структура базы данных

- **Organizations** - организации с названием, зданием и видами деятельности
- **Buildings** - здания с адресом и координатами
- **Activities** - древовидная структура деятельностей (макс. 3 уровня)
- **organization_phone** - таблица для множественных телефонов
- **organization_activity** - many-to-many связь организаций и деятельностей

## Тестовые данные

После запуска БД автоматически заполняется тестовыми данными:
- 3 здания в разных городах
- Дерево деятельностей (Еда, Автомобили и их подкатегории)
- 3 организации с разными видами деятельности

## Автор
+ [Александр Непочатых](https://github.com/nepa27) - Backend Developer