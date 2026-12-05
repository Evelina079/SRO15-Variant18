FROM python:3.14-slim-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py backup.py ./
COPY templates/ templates/

RUN mkdir /data && chown 10001:10001 /data

USER 10001:10001

CMD ["python", "app.py"]