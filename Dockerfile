FROM python:3.11-slim

WORKDIR /app

# Копируем и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект
COPY . .

# Команда для запуска (ВНИМАНИЕ: замените shop на имя вашего проекта!)
RUN find . -name "wsgi.py" -type f | head -1 | xargs dirname | xargs -I {} echo "from {}.wsgi import application" > /tmp/wsgi_path.py
CMD ["sh", "-c", "gunicorn $(find . -name 'wsgi.py' | head -1 | sed 's|/wsgi.py||g' | sed 's|^./||' | tr '/' '.').wsgi:application --bind 0.0.0.0:8000"]