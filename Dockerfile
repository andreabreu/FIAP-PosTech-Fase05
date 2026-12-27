FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home --uid 10001 copilot

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY models ./models
COPY data/manual ./data/manual

ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1

USER copilot
EXPOSE 8000

CMD ["uvicorn", "copilot.asgi:app", "--host", "0.0.0.0", "--port", "8000"]
