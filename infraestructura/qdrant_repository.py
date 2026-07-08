import os
import glob
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from config import Config
from dominio.vggish_engine import extraer_huella


class QdrantRepository:
    def __init__(self):
        self.coleccion = "sonidos_seguridad"
        self.cliente = QdrantClient(
            url=Config.QDRANT_URL,
            api_key=Config.QDRANT_API_KEY if Config.QDRANT_API_KEY else None
        )
        self._inicializar_coleccion()

    def _inicializar_coleccion(self):
        if not self.cliente.collection_exists(collection_name=self.coleccion):
            self.cliente.create_collection(
                collection_name=self.coleccion,
                vectors_config=VectorParams(size=128, distance=Distance.COSINE)
            )

    def buscar_similitud(self, vector_capturado: list) -> dict:
        # Usamos query_points en lugar del obsoleto search
        respuesta = self.cliente.query_points(
            collection_name=self.coleccion,
            query=vector_capturado,
            limit=1
        )

        # Extraemos los resultados del nuevo formato de respuesta de Qdrant
        resultados = respuesta.points if hasattr(respuesta, 'points') else respuesta

        if not resultados:
            return {"es_emergencia": False, "similitud": 0, "etiqueta": "Desconocido"}

        mejor_match = resultados[0]
        similitud = mejor_match.score * 100

        # Regla de negocio inyectada desde las variables de entorno
        if similitud > Config.UMBRAL_CONFIANZA and mejor_match.payload.get('emergencia'):
            return {
                "es_emergencia": True,
                "similitud": similitud,
                "etiqueta": mejor_match.payload.get('etiqueta')
            }

        return {
            "es_emergencia": False,
            "similitud": similitud,
            "etiqueta": "Normal / Falsa Alarma"
        }

    def sincronizar_conocimiento_local(self) -> dict:
        """Lee las carpetas locales y actualiza la base de datos de Qdrant"""
        puntos = []
        id_contador = 1

        # Diccionario para el reporte (KISS)
        reporte = {
            "emergencias": [],
            "normales": []
        }

        # Mapeamos las carpetas físicas a la lógica de negocio
        rutas = [
            ('./audios_base/emergencias/*.wav', "Peligro", True, "emergencias"),
            ('./audios_base/normales/*.wav', "Normal", False, "normales")
        ]

        for ruta_glob, etiqueta, es_emergencia, categoria in rutas:
            for archivo in glob.glob(ruta_glob):
                nombre_archivo = os.path.basename(archivo)
                vector = extraer_huella(archivo)

                puntos.append(PointStruct(
                    id=id_contador,
                    vector=vector,
                    payload={"etiqueta": etiqueta, "emergencia": es_emergencia, "archivo": nombre_archivo}
                ))

                # Registramos el archivo en nuestro reporte
                reporte[categoria].append(nombre_archivo)
                id_contador += 1

        if puntos:
            self.cliente.upsert(collection_name=self.coleccion, points=puntos)

        # Devolvemos un objeto estructurado con el total y los detalles
        return {
            "total": len(puntos),
            "detalles": reporte
        }