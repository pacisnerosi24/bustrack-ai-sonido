# Usamos una imagen oficial de Python ligera
FROM python:3.10-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# 1. Instalar dependencias del sistema operativo (CRÍTICO para librosa y soporte de .m4a)
RUN apt-get update && apt-get install -y libsndfile1 ffmpeg && rm -rf /var/lib/apt/lists/*

# 2. Copiar e instalar dependencias de Python
COPY requirements.txt .
RUN pip install -v --no-cache-dir -r requirements.txt

# 3. Copiar todo el código, incluyendo la carpeta vggish_modelo_local y audios_base
COPY . .

# 4. Exponer el puerto
EXPOSE 8000

# 5. Comando para encender el servidor
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]