FROM python:3.11-slim
WORKDIR /app
COPY requirements /tmp/requirements
RUN pip install --no-cache-dir -r /tmp/requirements/prod.txt
COPY src /app/src
ENV PYTHONPATH=/app/src
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "udatracker.api.app:app", "-b", "0.0.0.0:8000"]
