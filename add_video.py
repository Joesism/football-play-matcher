import yt_dlp
import faiss
import json
import numpy as np
import os
import sys
from pipeline.frame_extractor import extraer_frames
from pipeline.yolo_detector import detectar_jugadores
from pipeline.vectorizer import posiciones_a_vector
from pipeline.faiss_indexer import cargar_indice

INDEX_PATH = "data/index/jugadas.index"
META_PATH = "data/index/jugadas_meta.json"
VIDEOS_PATH = "data/raw_videos/"

def es_url(texto):
    return texto.startswith("http://") or texto.startswith("https://")

def copiar_video_local(ruta_origen, output_path):
    """Copia un video local a la carpeta de raw_videos."""
    import shutil
    nombre = os.path.basename(ruta_origen)
    # Quitar extensión para usar como video_id
    video_id = os.path.splitext(nombre)[0].replace(" ", "_")
    ruta_destino = os.path.join(output_path, nombre)
    shutil.copy2(ruta_origen, ruta_destino)
    titulo = video_id
    duracion = 0  # opcional: podrías calcularla con cv2
    return ruta_destino, video_id, titulo, duracion

def descargar_video(url, output_path):
    """Descarga el video de YouTube y retorna la ruta del archivo."""
    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": output_path + "%(id)s.%(ext)s",
        "quiet": True,
        "no_warnings": True,
        "cookiefile": "cookies.txt",
        "merge_output_format": "mp4",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info["id"]
        titulo = info.get("title", "Sin título")
        duracion = info.get("duration", 0)
        ruta = f"{output_path}{video_id}.mp4"
        return ruta, video_id, titulo, duracion


def procesar_video(ruta_video, segundo_inicio=0, segundo_fin=None):
    """Corre el pipeline completo y retorna el vector."""
    print("  Extrayendo frames...")
    frames = extraer_frames(ruta_video, fps=2,
                            segundo_inicio =segundo_inicio,
                            segundo_fin=segundo_fin)
    print(f"  {len(frames)} frames extraídos.")

    print("  Detectando jugadores con YOLOv8...")
    detecciones, contexto = detectar_jugadores(frames)

    #Verificar que haya detecciones reales
    frames_con_jugadores = [f for f in detecciones if len(f) > 0]
    print(f"len(detecciones) ={len(detecciones)}")
    print(f"len(frames_con_jugadores) ={len(frames_con_jugadores)}")
    porcentaje = len(frames_con_jugadores) / len(detecciones) * 100 if detecciones else 0
    
    print(f" Jugadores detectados en {porcentaje:.0f}% de los frames") 

    if porcentaje < 5:
        raise ValueError(
            f"Solo se detectaron jugadores {porcentaje:.0f}% de los frames."
            f"El fragmento probablemente no contiene una jugada válida. "
            f"Ajusta segundo_inicio y segundo_fin."
        )
    print("  Generando vector...")
    vector = posiciones_a_vector(detecciones)
    return vector, contexto



def agregar_al_indice(vector, meta):
    """Agrega un nuevo vector al índice FAISS existente."""
    # Cargar índice existente
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, encoding="utf-8") as f:
        metadata = json.load(f)

    # Agregar nuevo vector
    v = vector.reshape(1, -1).astype(np.float32)
    index.add(v)
    metadata.append(meta)

    # Guardar de vuelta
    faiss.write_index(index, INDEX_PATH)
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"  Índice actualizado: {index.ntotal} jugadas totales.")


def add_video(url, liga, gol, segundo_inicio=0, segundo_fin=None, plataforma="YouTube", link_youtube=None):
    """
    Función principal. Le das la URL y los metadatos
    y hace todo el proceso automáticamente.

    Parámetros:
    - url: URL del video de YouTube
    - liga: nombre de la liga (ej: "Champions League")
    - gol: True si la jugada terminó en gol, False si no
    - segundo_inicio: segundo donde empieza la jugada en el video
    - plataforma: "YouTube", "ESPN", etc.
    """
    
    print(f"\n{'='*50}")
    print(f"Procesando: {url}")
    print(f"{'='*50}")

    os.makedirs(VIDEOS_PATH, exist_ok=True)

    # 1. Descargar
    print("Paso 1/4 — Descargando video...")
    if es_url(url):
        ruta, video_id, titulo, duracion = descargar_video(url, VIDEOS_PATH)
        # Construir link con timestamp exacto
        link = f"https://youtube.com/watch?v={video_id}&t={segundo_inicio}s"
        print(f"  Descargado: {titulo}")  
    
    else:
    # Es una ruta local
        ruta, video_id, titulo, duracion = copiar_video_local(url, VIDEOS_PATH)
        link = f"archivo_local:{video_id}"
        
    if link_youtube:
        link = f"{link_youtube}&t={segundo_inicio}s"
    
    print(f"  Video listo: {titulo}")

    # 2. Procesar con pipeline
    print("Paso 2/4 — Analizando con YOLOv8...")
    vector, contexto = procesar_video(ruta, segundo_inicio, segundo_fin)

    # 3. Construir metadata
    print("Paso 3/4 — Guardando metadatos...")
    meta = {
        "titulo": titulo,
        "liga": liga,
        "link": link,
        "gol": gol,
        "plataforma": plataforma,
        "video_id": video_id,
        "segundo_inicio": segundo_inicio,
        "segundo_fin": segundo_fin,
        "duracion": duracion,
        "verificacion": contexto # Estado + detalle de la verficacion
    }

    # 4. Agregar al índice
    print("Paso 4/4 — Indexando en FAISS...")
    agregar_al_indice(vector, meta)

    print(f"\nListo. Estad: {contexto['estado']}Jugada añadida correctamente.")
    print(f"Link: {link}")
    return meta

def tiempo_a_segundos(t):
    """Convierte '8:32' o '1:23:45' a segundos."""
    partes = list(map(int, t.split(":")))
    if len(partes) == 2:
        return partes[0] * 60 + partes[1]
    elif len(partes) == 3:
        return partes[0] * 3600 + partes[1] * 60 + partes[2]
    return int(t)

def procesar_queue(ruta_json="videos_queue.json"):
    import json as _json
    with open(ruta_json, encoding="utf-8") as f:
        queue = _json.load(f)
        
    total_jugadas = sum(len(v["jugadas"]) for v in queue)
    procesadas = 0
    errores = []
    
    print(f"\nQueue cargada: {len(queue)} videos, {total_jugadas} jugadas en total.")
    print("="*50)
    
    for video in queue:
        url = video["url"]
        liga = video["liga"]
        plataforma = video.get("plataforma", "YouTube")
        link_youtube = video.get("link_youtube", None)
        
        for jugada in video["jugadas"]:
            inicio = tiempo_a_segundos(str(jugada["inicio"]))
            fin = tiempo_a_segundos(str(jugada["fin"]))
            gol = jugada["gol"]
            duracion_jugada = fin - inicio
            
            # Alerta si la jugada supera 45 segundos
            if duracion_jugada > 45:
                print(f"\n{'⚠️'*10}")
                print(f"ALERTA: La jugada {jugada['inicio']} → {jugada['fin']} dura {duracion_jugada} segundos.")
                print(f"Las jugadas largas pueden contener múltiples acciones o cambios de cámara.")
                print(f"\n{'⚠️'*10}")
                
                confirm = input("¿Confirmar indexación de todas formas? (s/n): ").strip().lower()
                if confirm != "s":
                    print(f"✗ Saltando jugada {jugada['inicio']} → {jugada['fin']}")
                    errores.append({
                        "url": url,
                        "inicio": jugada["inicio"],
                        "fin": jugada["fin"],
                        "error": "Descartada manualmente por duración excesiva"
                    })
                    continue
            
            
            try: 
                add_video(
                    url=url,
                    liga=liga,
                    gol=gol,
                    segundo_inicio=inicio,
                    segundo_fin=fin,
                    plataforma=plataforma
                )
                procesadas +=1
                print(f"✓ {procesadas}/{total_jugadas} — {inicio}s a {fin}s")
            except Exception as e:
                errores.append({
                    "url": url,
                    "inicio": jugada["inicio"],
                    "fin": jugada["fin"],
                    "error": str(e)
                })
                print(f"x Error en {jugada['inicio']} → {jugada['fin']}: {e}")
                
    print(f"\n{'='*50}")
    print(f"Completado: {procesadas}/{total_jugadas} jugadas indexadas.")
    if errores: 
        print(f"Errores: {len(errores)}")
        for e in errores:
            print(f" {e['url']} [{e['inicio']}→{e['fin']}]: {e['error']}")
        
if __name__ == "__main__":
    procesar_queue()
    # Ejemplo de uso — cambia estos valores por tus videos reales
    