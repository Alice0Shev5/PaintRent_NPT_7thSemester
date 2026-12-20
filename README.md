# PaintRent — Сервис аренды картин

Микросервисное бэкенд-приложение для платформы аренды картин.

## Архитектура и сервисы
* **GatewayService** — API-шлюз, маршрутизация запросов, работа с проекциями пользователей и миграциями БД (Alembic).
* **AuthService** — сервис аутентификации и авторизации пользователей.
* **RecommendationService** — сервис рекомендаций картин (взаимодействие по gRPC).
* **NotificationService** — сервис уведомлений.

## Стек технологий
* **Язык:** Python
* **Межсервисное взаимодействие:** gRPC, REST API
* **База данных и миграции:** PostgreSQL, SQLAlchemy, Alembic
* **Контейнеризация:** Docker, Docker Compose
* **Тестирование API:** Postman (`Тесты_json/PaintRent API.postman_collection.json`)

## Запуск проекта

1. Клонируйте репозиторий:
   ```bash
   git clone <ссылка-на-репозиторий>
   cd PaintRent_NPT_7thSemester
2. Настройте переменные окружения (создайте .env файлы для сервисов при необходимости).
3. Запустите сервисы через Docker:bash
docker-compose up --build -d
Используйте код с осторожностью.
4. Для проверки эндпоинтов импортируйте коллекцию Тесты_json/PaintRent API.postman_collection.json в Postman.

После создания `README.md` добавьте его в `main`:
```powershell
git add README.md
git commit -m "Add README.md"
git push
