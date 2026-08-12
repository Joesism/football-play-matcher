import cv2

def extraer_frames(ruta_video, fps=15, segundo_inicio=0, segundo_fin=None):
    """
    Extrae fotogramas de un video a una tasa de 'fps' frames por segundo,
    toma como referencia el punto de inicio y fin con segundo_inicio y segundo_fin.
    Retorna una lista de imágenes en formato numpy array.
    """
    cap = cv2.VideoCapture(ruta_video)
    
    if not cap.isOpened():
        raise ValueError(f"No se pudo abrir el video: {ruta_video}")
    
    video_fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames= int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duracion = total_frames / video_fps
    
    # Calcular frames de inicio y fin
    frame_inicio = int(segundo_inicio * video_fps)
    frame_fin = int(segundo_fin * video_fps) if segundo_fin else total_frames
    
    #Validar que no se pase del video
    frame_fin = min(frame_fin, total_frames)
    
    print(f" {duracion:1f}s total - analizando {segundo_inicio}s a {segundo_fin or duracion:.1f}s")
    
    # Saltar al frame de inicio
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_inicio)
    
    intervalo = max(1, int(video_fps / fps))
    frames = []
    i = frame_inicio

    while cap.isOpened() and i < frame_fin:
        ret, frame = cap.read()
        if not ret:
            break
        if (i - frame_inicio) % intervalo == 0:
            frames.append(frame)
        i += 1

    cap.release()
    print(f"Extraídos {len(frames)} frames del video.")
    return frames