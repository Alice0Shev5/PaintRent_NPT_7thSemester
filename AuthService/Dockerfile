# Образ, от которого наследуем
FROM python:3.11-slim

# Рабочая директория внутри контейнера
WORKDIR /app

# Копируем собранный файл в контейнер
# Выполняем команду во время сборки
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Документируем порт приложения
EXPOSE 8000

# Команда запуска и аргументы по умолчанию
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]