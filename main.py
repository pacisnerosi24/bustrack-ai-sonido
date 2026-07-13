import tempfile
import os
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from infraestructura.qdrant_repository import QdrantRepository
from dominio.vggish_engine import extraer_huella
from config import Config

app = FastAPI(title="Microservicio de IA - Análisis Acústico")
repo = QdrantRepository()


@app.post("/api/v1/analizar")
async def analizar_audio(file: UploadFile = File(...)):
    """Recibe un archivo de audio del backend de NestJS y lo analiza"""
    extensiones_validas = ('.wav', '.m4a')

    # Validamos que termine en alguna de las extensiones permitidas
    if not file.filename.lower().endswith(extensiones_validas):
        raise HTTPException(status_code=400, detail="El archivo debe ser .wav o .m4a")

    # Extraemos la extensión real del archivo subido (.wav o .m4a)
    ext = os.path.splitext(file.filename)[1].lower()

    try:
        # Usamos la extensión dinámica en el sufijo del temporal
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            contenido = await file.read()
            tmp.write(contenido)
            ruta_temporal = tmp.name

        # 1. El Dominio extrae la huella matemática
        vector = extraer_huella(ruta_temporal)

        # 2. La Infraestructura compara en la base de datos
        resultado = repo.buscar_similitud(vector)

        # Limpieza del archivo temporal
        os.remove(ruta_temporal)

        return resultado

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/aprender")
async def sincronizar_base_datos():
    """Lee la carpeta 'audios_base/' y entrena al sistema con los nuevos audios agregados"""
    try:
        resultado = repo.sincronizar_conocimiento_local()
        detalles = resultado["detalles"]

        # 1. ESTO VA SOLO A LA CONSOLA DEL SERVIDOR
        print("\n" + "=" * 50)
        print("🧠 INICIANDO APRENDIZAJE ACÚSTICO DE VGGISH")
        print("=" * 50)

        print(f"\n🚨 Audios de Emergencia procesados ({len(detalles['emergencias'])}):")
        for audio in detalles['emergencias']:
            print(f"  -> {audio}")

        print(f"\n✅ Audios Normales procesados ({len(detalles['normales'])}):")
        for audio in detalles['normales']:
            print(f"  -> {audio}")

        print("\n" + "=" * 50)
        print(f"🚀 TOTAL SUBIDO A QDRANT: {resultado['total']} huellas vectoriales")
        print("=" * 50 + "\n")

        # 2. ESTO ES LO ÚNICO QUE VERÁ POSTMAN / NESTJS (JSON Limpio - KISS)
        return {
            "mensaje": f"Sincronización exitosa. {resultado['total']} huellas actualizadas en Qdrant."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=Config.PUERTO_API, reload=True)