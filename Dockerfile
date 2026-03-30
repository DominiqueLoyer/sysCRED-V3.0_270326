# SysCRED Docker Configuration for RENDER (512MB RAM Limit)
FROM python:3.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
# DESACTIVER LES MODELES LOURDS POUR SAUVER LA RAM
ENV SYSCRED_LOAD_ML_MODELS=false
ENV SYSCRED_ENV=production

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# UTILISER LE FICHIER LIGHT
COPY requirements-light.txt /app/requirements-light.txt
RUN pip install --no-cache-dir -r requirements-light.txt

# Copy application code
COPY syscred/ /app/syscred/
COPY ontology/ /app/ontology/

# Make ontology directory writable
RUN chmod -R 777 /app/ontology

# Create user
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user
ENV PATH=/home/user/.local/bin:$PATH

WORKDIR /app

# Render utilise la variable d'environnement PORT (par defaut 10000)
# Un seul worker (--workers 1) et des threads (--threads 2) pour economiser la RAM
CMD gunicorn --bind 0.0.0.0:${PORT:-10000} --workers 1 --threads 2 --timeout 300 syscred.backend_app:app
