FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY app.py .

EXPOSE 8001
CMD ["python", "app.py"]
