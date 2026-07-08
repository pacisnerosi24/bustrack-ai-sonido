# MANUAL: MICROSERVICIO DE IA PARA DETECCIÓN ACÚSTICA (EDGE/CLOUD)

## OBJETIVO

Implementar un microservicio automatizado y centralizado en Python capaz de recibir fragmentos de audio, extraer huellas dactilares acústicas (embeddings) 
utilizando el modelo VGGish de Google, y consultar una base de datos vectorial (Qdrant) para clasificar amenazas de seguridad en tiempo real.

## REQUISITOS

1. Python instalado en el equipo (versión recomendada 3.10+).
2. Motor de base de datos vectorial Qdrant activo (se recomienda despliegue vía Docker).
3. Docker y Docker Compose instalados para el orquestado de contenedores (Opcional, pero recomendado para producción).
4. El modelo pre-entrenado VGGish (TensorFlow 2) descargado localmente en el directorio del proyecto.

## ESTRUCTURA DEL PROYECTO

```bash
servicio-ai-deteccion-sonidos/
        ├── audios_base/                # Directorio de alimentación de conocimiento (Bind Mount)
        │   ├── emergencias/            # Archivos .wav catalogados como amenazas (Peligro)
        │   └── normales/               # Archivos .wav catalogados como ruido de fondo
        ├── dominio/                    # Lógica de negocio core (Matemáticas y sonido)
        │   └── vggish_engine.py        # Extracción de huellas vectoriales de 128 dimensiones
        ├── infraestructura/            # Persistencia y comunicación externa
        │   └── qdrant_repository.py    # Conexión gRPC/HTTP a Qdrant y lógica de similitud (Coseno)
        ├── vggish_modelo_local/        # Archivos binarios (.pb) y variables del modelo VGGish
        ├── .env                        # Credenciales de Qdrant, puertos y umbrales de decisión
        ├── .dockerignore               # Escudo de exclusión para optimización de builds (excluye .venv y audios)
        ├── config.py                   # Gestor unificado de variables de entorno (Singleton)
        ├── Dockerfile                  # Receta de empaquetado optimizada con dependencias de sistema (libsndfile)
        ├── main.py                     # Punto de entrada (API REST asíncrona FastAPI)
        ├── requirements.txt            # Manifiesto de dependencias de Python (tensorflow-cpu, librosa, etc.)
        └── README.md                   # Documentación técnica del proyecto
```

## HERRAMIENTAS Y TECNOLOGÍAS

- **Python (FastAPI):** Framework web asíncrono y de alto rendimiento encargado de levantar la API REST, gestionar la carga de archivos multipartes y auto-generar la documentación Swagger.
- **TensorFlow (VGGish):** Motor de inteligencia artificial desarrollado por Google. Utilizado para procesar audio crudo y transformarlo en embeddings (vectores matemáticos de alta dimensionalidad) sin requerir cálculos manuales de espectrogramas.
- **Qdrant:** Base de datos vectorial de alto rendimiento escrita en Rust. Encargada de almacenar los embeddings generados y realizar búsquedas de similitud (Nearest Neighbor Search) utilizando la Distancia Coseno.
- **Librosa:** Librería de análisis de audio utilizada para estandarizar la frecuencia de muestreo (Sample Rate a 32000 Hz) y los canales (Mono) antes de la inferencia del modelo.
- **Docker Compose:** Herramienta de orquestación utilizada para unificar el ecosistema (FastAPI + Qdrant + NestJS) en una red privada aislada, permitiendo actualizaciones de conocimiento en caliente mediante Bind Mounts.

## FLUJO DE TRABAJO Y DECISIÓN

Asegurarse de que las variables de entorno .env contengan el parámetro `UMBRAL_CONFIANZA` correctamente configurado (Recomendado: 75.0) ya que por el volumen de sonidos e información recolectada aun no es tan preciso. 
El analizador actualmente procesa el siguiente flujo:

1. **Recepción:** Acepta archivos de audio `.wav` enviados de forma segura a través del orquestador principal (NestJS).
2. **Extracción:** Transforma el audio acústico en una matriz flotante y genera el vector de características de 128 dimensiones.
3. **Consulta Vectorial:** Envía el vector a Qdrant y recupera el payload asociado al punto más cercano en el espacio matemático.
4. **Respuesta Bivalente:** Retorna un esquema JSON indicando si el sonido superó el umbral dinámico de similitud y si está catalogado o no como emergencia crítica (ej. Gritos, Rotura de cristales).