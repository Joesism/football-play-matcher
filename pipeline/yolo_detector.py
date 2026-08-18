import cv2
import numpy as np
import random
from ultralytics import YOLO
from pipeline.field_mapper import FieldMapper

model = YOLO("yolov8n.pt")

# Clases COCO relevantes para fútbol
PERSONA = 0
BALON   = 32

def detectar_campo(frame):
    """Retorna el % de píxeles verdes del campo en el frame."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    verde_bajo = np.array([35, 40, 40])
    verde_alto = np.array([85, 255, 255])
    mascara = cv2.inRange(hsv, verde_bajo, verde_alto)
    return (np.sum(mascara > 0) / mascara.size) *100

def es_video_futbol(frames, min_verde=40.0):
    """
    Muestrea 3 frames (inicio, mitad, fin) y verifica si hay campo.
    si menos de 2 de 3 pasan, toma 5 frames aleatorias y verifica.
    Retorna True si es fútbol, False si no.
    """
    total = len(frames)
    if total == 0:
        return False
    
    # Ronda 1 - inicio, mitad, fin. No tomamos justo el primer frame para evitar posbiles frames negros de algunos videos.
    muestra_1 =[
        frames[1],
        frames[total//2],
        frames[-2]
    ]
    
    aprobados_1 = sum(1 for f in muestra_1 if detectar_campo(f) >= min_verde)
    print(f" ------------------------------------")
    print(f"Iniciando proceso de verificación")
    print(f"------------------------------------")
    print(f" Ronda 1 (inicio/mitad/fin): {aprobados_1}/3 frames con campo")
    
    if aprobados_1 >=2:
        return True
    
    # Ronda 2 - 5 frames aleatorios
    indices = random.sample(range(total), min(5, total))
    muestra_2 = [frames[i] for i in indices]
    aprobados_2 = sum(1 for f in muestra_2 if detectar_campo(f) >= min_verde)
    print(f" Ronda 2 (aleatorios): {aprobados_2}/5 frames con campo.")
    
    return aprobados_2 >= 3

def verificar_contexto_futbol(frames):
    """
    Muestrea 5 frames y verifica si YOLO detecta:
    -Al menos 2 personas (jugadores)
    -Al menos 1 balón (idealmente)
    
    Retorna un dict con el resultado y detalles
    """
    total = len(frames)
    indices = random.sample(range(total), min(5, total))
    muestra = [frames[i] for i in indices]
    
    personas_detectadas = 0
    balones_detectados = 0
    max_personas_frame = 0
    
    for frame in muestra:
        r = model(frame, verbose=False, conf=0.20)
        clases = r[0].boxes.cls.tolist() if r[0].boxes.cls is not None else []

        personas_frame = clases.count(PERSONA)
        balones_frame  = clases.count(float(BALON))
        
        personas_detectadas += personas_frame
        balones_detectados  += balones_frame
        max_personas_frame   = max(max_personas_frame, personas_frame)
    
    promedio_personas = personas_detectadas / len(muestra)

    print(f"  Contexto YOLO:")
    print(f"    Promedio personas/frame : {promedio_personas:.1f}")
    print(f"    Máx personas en 1 frame : {max_personas_frame}")
    print(f"    Balones detectados      : {balones_detectados}")

    # Criterios de aprobación
    hay_jugadores = max_personas_frame >= 2
    hay_balon     = balones_detectados >= 1

    if hay_jugadores and hay_balon:
        estado = "verificado_auto"
        motivo = "Jugadores y balón detectados"
    elif hay_jugadores:
        estado = "verificado_auto"
        motivo = "Jugadores detectados (balón no visible — puede estar fuera de cámara)"
    else:
        estado = "rechazado_auto"
        motivo = f"Insuficientes jugadores detectados (máx {max_personas_frame} en un frame)"

    print(f"  Resultado: {estado} — {motivo}")

    return {
        "estado": estado,
        "motivo": motivo,
        "promedio_personas": round(promedio_personas, 1),
        "max_personas_frame": max_personas_frame,
        "balones_detectados": balones_detectados
    }

    


def detectar_jugadores(frames):
    """
    Recibe una lista de frames y retorna las posiciones 
    de cada jugador detectado con su ID de tracking.
    Update: Ahora verifica el campo de futbol y contexto
    """
    
    if not es_video_futbol(frames):
        raise ValueError(
            "El video no parece contener un capo de futbol. "
            "Verifica el fragmento seleccionado o intenta nuevamente"
        )
        
    # Iniciar el mapper, lo que permite que podemos hacer el mapa cada vez que detecte un nuevo ID
    mapper = FieldMapper(titulo="Sintitulo")
        
    # Filtro 2 — contexto YOLO
    contexto = verificar_contexto_futbol(frames)
    if contexto["estado"] == "rechazado_auto":
        raise ValueError(
            f"Verificación automática fallida: {contexto['motivo']}"
        )
    resultados = []
    
    for i, frame in enumerate(frames):
        r = model.track(frame, persist=True, verbose=False, classes=[PERSONA], imgsz=1280,conf=0.15)
        jugadores = []
        
        if r[0].boxes.id is not None:
            for box, tid in zip(r[0].boxes.xywhn, r[0].boxes.id):
                jugadores.append({
                    "id": int(tid),
                    "x": float(box[0]),
                    "y": float(box[1])
                })
        
        # Actualizar mapa solo si hay IDs nuevos
        mapper.procesar_frame(i, jugadores)
        
        # Script para verificar si los ids se repiten    
        ids = [j["id"] for j in jugadores]
        print(f"Frame {len(resultados):02d}: {len(jugadores)} jugadores, IDs: {ids}")
             
        resultados.append(jugadores)
    
    mapper.cerrar()
    print(f"Detección completa: {len(resultados)} frame procesados.")
    return resultados, contexto