FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY jobhunt ./jobhunt
RUN pip install --no-cache-dir . && useradd --create-home app && mkdir /data && chown app /data
ENV JOBHUNT_DB=/data/jobhunt.sqlite3
USER app
EXPOSE 8000
CMD ["uvicorn", "jobhunt.main:app", "--host", "0.0.0.0", "--port", "8000"]
