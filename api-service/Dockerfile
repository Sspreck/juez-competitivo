FROM python:3.10-slim

WORKDIR /app

# Instalar dependencias primero para aprovechar la caché de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el script principal
COPY main.py .

# COPIAR LAS CARPETAS DE FORMA EXPLÍCITA AL CONTENEDOR
COPY templates/ ./templates/
COPY problems/ ./problems/

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]