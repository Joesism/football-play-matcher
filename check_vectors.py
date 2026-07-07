import faiss
import json
import numpy as np

INDEX_PATH = "data/index/jugadas.index"
META_PATH = "data/index/jugadas_meta.json"

def verificar_vectores():
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, encoding="utf-8") as f:
        metadata = json.load(f)
        
    print(f"\n{'='*60}")
    print(f"DIAGNÓSTICO DE VECTORES")
    print(f"\n{'='*60}")
    
    sospechosos = []
    
    for i in range(index.ntotal):
        vector = index.reconstruct(i)
        meta = metadata[i]
        
        # Un vector aleatorio (generado por el fallback) tiene estas características:
        # - Valores distribuidos uniformemente (sin ceros)
        # - Muchos valores similares entre sí
        zeros = np.sum(vector == 0.0)
        std = np.std(vector)
        media = np.mean(vector)
        
        # Vectores reales tienen muchos ceros (jugadores no detectados)
        # Vectores aleatorios tienen std muy uniforme ~0.08-0.12
        
        es_sospechoso = zeros < 5 and 0.07 < std < 0.13
        
        if es_sospechoso:
            sospechosos.append((i, meta, zeros, std))
            
    if not sospechosos:
        print("Todos los vectores parecen válidos.")
    else:
        print(f"↓ {len(sospechosos)} vectores sospechosos (posiblemente generados sin detección real):\n")
        for i, meta, zeros, std in sospechosos:
            print(f" [{i:03d}] {meta['titulo'][:45]}")
            print(f"    Liga: {meta['liga']} | Gol: {'Si' if meta['gol'] else 'No' }")
            print(f"    Ceros: {zeros} | Std: {std:.4f}")
            print()
            
            print("Para eliminarlos")
            for i, meta, _, _ in sospechosos:
                print(f" python manage_index.py eliminar {i}")
if __name__ == "__main__":
    verificar_vectores()