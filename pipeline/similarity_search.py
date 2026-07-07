import faiss
import json
import numpy as np
from pipeline.faiss_indexer import cargar_indice

index = None
metadata = None

def cargar_si_no_existe():
    global index, metadata
    if index is None:
        try:
            index, metadata = cargar_indice()
        except Exception:
            raise RuntimeError(
                "Índice FAISS no encontrado. "
                "Primero construye la base de datos con faiss_indexer.py"
            )

def buscar_jugadas_similares(vector, tolerancia=0.75, top_k=20):
    if vector is None:
        raise ValueError("El vector de la jugada no puede ser None")
    cargar_si_no_existe()

    query = vector.reshape(1, -1).astype(np.float32)
    distancias, indices = index.search(query, top_k)

    resultados = []
    for dist, idx in zip(distancias[0], indices[0]):
        if idx == -1:
            continue
        similitud = float(dist)
        if similitud >= tolerancia:
            meta = metadata[idx]
            
            #Solo mostrar jugadas verificadas
            verificacion = meta.get("verificacion", {})
            estado = verificacion.get("estado", "sin_verificar")
            if estado not in ["verificado_auto", "verificado_humano"]:
                continue
            
            resultados.append({
                "similitud": round(similitud * 100),
                "titulo": meta["titulo"],
                "liga": meta["liga"],
                "link": meta["link"],
                "gol": meta["gol"],
                "plataforma": meta["plataforma"],
                "estado": estado
            })

    resultados_ordenados = sorted(resultados, key=lambda r: -r["similitud"])
    con_gol = [r for r in resultados_ordenados if r["gol"]]
    sin_gol = [r for r in resultados_ordenados if not r["gol"]]

    return {
        "total": len(resultados_ordenados),
        "con_gol": con_gol,
        "sin_gol": sin_gol
    }