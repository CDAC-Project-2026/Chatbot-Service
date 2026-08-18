FROM python:3.10-slim

WORKDIR /app

# Same layer-caching trick as the backend — copy requirements first,
# so dependencies only reinstall when requirements.txt actually changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]