# Usamos una imagen oficial de Python ligera basada en Debian/Ubuntu
FROM python:3.10-slim

# Instalar el cliente de Docker CLI dentro de nuestro contenedor
# Esto es necesario para que la librería 'docker' de Python pueda interactuar con el motor de Docker
RUN apt-get update && apt-get install -y \
    curl \
    && curl -fsSL https://get.docker.com | sh \
    && rm -rf /var/lib/apt/lists/*

# Establecer el directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiar el archivo de requerimientos e instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código del evaluador
COPY judge.py .

# Comando por defecto para arrancar el worker
CMD ["python", "judge.py"]