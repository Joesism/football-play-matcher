import faiss
import json
import numpy as np
import os

DIM = 120

def construir_indice(vectores, metadata, ruta="data/index/"):
    """
    Recibe una lista de vectores y su metadata (liga, link, gol)
    y construye el índice FAISS guardándolo en disco
    """
    
    os.makedirs(ruta, exist_ok=True)
    
    index = faiss.IndexFlatIP(DIM) # IP = Inner Product (similitud coseno)
    
    matriz = np.stack(vectores).astype(np.float32)
    index.add(matriz)
    
    faiss.write_index(index, ruta + "jugadas.index")
    
    with open(ruta + "jugadas_meta.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
        
    print(f"{len(vectores)} jugadas indexadas correctamente.")
    
def cargar_indice(ruta="data/index/"):
    """
    Carga el índice FAISS y la metadata desde disco.
    """
    index = faiss.read_index(ruta + "jugadas.index")
    
    with open(ruta + "jugadas_meta.json", encoding="utf-8") as f:
        metadata = json.load(f)
        
    print(f"Índice cargado: {index.ntotal} jugadas disponibles.")
    return index, metadata
    
    