FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
ENV PYTHONPATH=/app
ENV PROTOCOOL_STORAGE_DIR=/data/storage

RUN mkdir -p /data/storage/originals /data/storage/markdown /data/storage/outputs /data/storage/chroma_db

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
