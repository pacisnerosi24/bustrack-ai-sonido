import tensorflow_hub as hub
import librosa
import numpy as np

print("Cargando modelo VGGish en memoria...")
# Cargamos el modelo globalmente para que no se recargue en cada petición web
modelo_vggish = hub.load('./vggish_modelo_local')


def extraer_huella(ruta_audio: str) -> list:
    """Convierte un archivo de audio (.wav o .m4a) físico en un vector de 128 dimensiones."""
    audio_data, _ = librosa.load(ruta_audio, sr=32000, mono=True)
    embeddings = modelo_vggish(audio_data.astype(np.float32))

    vector_promedio = np.mean(embeddings.numpy(), axis=0)
    return vector_promedio.tolist()