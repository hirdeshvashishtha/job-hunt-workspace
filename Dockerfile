FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY jobhunt ./jobhunt
COPY entrypoint.py ./
RUN pip install --no-cache-dir . && useradd --create-home app && mkdir /data && chown app /data
ENV JOBHUNT_DB=/data/jobhunt.sqlite3
EXPOSE 8000
ENTRYPOINT ["python", "/app/entrypoint.py"]
CMD ["sh", "-c", "uvicorn jobhunt.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
