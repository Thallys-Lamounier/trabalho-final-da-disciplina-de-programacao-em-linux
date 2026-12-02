# Imagem oficial fixada pelo digest do índice multi-arquitetura.
FROM python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3

# Evita arquivos .pyc e envia logs diretamente para stdout/stderr.
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Copiar primeiro as dependências permite reutilizar o cache de instalação.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --uid 10001 --no-create-home appuser

COPY --chown=appuser:appuser api/ ./
# A aplicação não precisa executar como root.
USER appuser
EXPOSE 8000
# Gunicorn recebe HTTP e entrega as requisições à aplicação Flask.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
