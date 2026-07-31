# AI Service

Микросервис для обработки AI-задач через REST API.

## Запуск

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Docker:

```bash
docker build -t ai-service .
docker run -p 8000:8000 ai-service
```
