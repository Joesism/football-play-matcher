import shutil
import tempfile
from fastapi import APIRouter, UploadFile, File, HTTPException
from pipeline.frame_extractor import extraer_frames
from pipeline.yolo_detector import detectar_jugadores
from pipeline.vectorizer import posiciones_a_vector
from pipeline.similarity_search import buscar_jugadas_similares

router = APIRouter()

@router.post("/buscar")
async def buscar_jugada(
    video: UploadFile = File(...),
    tolerancia: float = 0.75
):
    """
    Recibe un video, lo analiza con YOLOv8 y retorna
    las jugadas profesionales más similares
    """
    # Validar que sea un archivo de video
    if not video.content_type.startswith("video/"):
        raise HTTPException(
            status_code=400,
            detail="El archivo debe ser un video (MP4, MOV, AVI)"
        )
    
    #Guardar el video en un archivo temporal
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        shutil.copyfileobj(video.file, tmp)
        ruta_tmp = tmp.name
        
    # Pipeline completo
    frames = extraer_frames(ruta_tmp)
    detecciones, contexto = detectar_jugadores(frames)
    vector = posiciones_a_vector(detecciones)
    resultados = buscar_jugadas_similares(vector, tolerancia)
    
    return {
        "frames_analizados": len(frames),
        "resultados": resultados
    }
    
@router.get("/salud")
def salud():
    return {"estado": "ok"}
    