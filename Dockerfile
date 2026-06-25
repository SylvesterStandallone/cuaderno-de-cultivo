# ── Imagen base ────────────────────────────────────────────────────────────────
FROM python:3.11-slim

# Variables de entorno para Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# ── Dependencias ───────────────────────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# ── Código fuente ──────────────────────────────────────────────────────────────
COPY . .

# Crear el directorio de base de datos con permisos correctos
RUN mkdir -p db/backups && chmod -R 755 db/

# Puerto expuesto
EXPOSE 8000

# ── Entrypoint ─────────────────────────────────────────────────────────────────
# Aplica migraciones y luego levanta el servidor de producción
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py runprod"]
