# Imagem do backend. A do frontend fica em frontend/Dockerfile.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app/backend

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .
COPY --chmod=755 docker-entrypoint.sh /docker-entrypoint.sh

# A chave vale só para este comando; a real é informada na execução
RUN SECRET_KEY=build python manage.py collectstatic --noinput \
    && useradd --create-home app
USER app

EXPOSE 8000

ENTRYPOINT ["/docker-entrypoint.sh"]
# Um processo com várias threads: os limites de tentativas ficam na memória do processo
CMD ["gunicorn", "gestao_risco.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "8", "--access-logfile", "-"]
