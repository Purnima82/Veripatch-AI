FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY veripatch ./veripatch
COPY examples ./examples
USER 1000
CMD ["sh", "-c", "uvicorn veripatch.api:app --host 0.0.0.0 --port ${PORT:-8000}"]