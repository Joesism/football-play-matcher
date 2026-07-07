import faiss
import json
import numpy as np

INDEX_PATH = "data/index/jugadas.index"
META_PATH  = "data/index/jugadas_meta.json"

def inspeccionar():
    # Cargar índice y metadata
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, encoding="utf-8") as f:
        metadata = json.load(f)

    print("\n" + "="*60)
    print("ÍNDICE FAISS — RESUMEN")
    print("="*60)
    print(f"Total de jugadas indexadas : {index.ntotal}")
    print(f"Dimensiones del vector     : {index.d}")
    print(f"Tipo de índice             : {type(index).__name__}")

    print("\n" + "="*60)
    print("JUGADAS EN LA BASE DE DATOS")
    print("="*60)

    con_gol = [m for m in metadata if m["gol"]]
    sin_gol = [m for m in metadata if not m["gol"]]
    print(f"Con gol  : {len(con_gol)}")
    print(f"Sin gol  : {len(sin_gol)}")

    ligas = {}
    for m in metadata:
        ligas[m["liga"]] = ligas.get(m["liga"], 0) + 1
    print("\nPor liga:")
    for liga, count in sorted(ligas.items(), key=lambda x: -x[1]):
        print(f"  {liga:<30} {count} jugadas")

    print("\n" + "="*60)
    print("PRIMERAS 5 JUGADAS")
    print("="*60)
    for i, m in enumerate(metadata[:5]):
        print(f"\n[{i}] {m['titulo']}")
        print(f"     Liga     : {m['liga']}")
        print(f"     Gol      : {'Sí' if m['gol'] else 'No'}")
        print(f"     Link     : {m['link']}")

    print("\n" + "="*60)
    print("VECTORES — MUESTRA VISUAL (jugada #0)")
    print("="*60)
    # Reconstruir el vector de la primera jugada
    vector = index.reconstruct(0)
    print(f"Primeros 20 valores del vector:")
    print(np.round(vector[:20], 4))
    print(f"\nMagnitud del vector: {np.linalg.norm(vector):.6f} (debe ser ~1.0)")

    print("\n" + "="*60)
    print("PRUEBA DE BÚSQUEDA — jugada #0 vs todas las demás")
    print("="*60)
    query = vector.reshape(1, -1).astype(np.float32)
    distancias, indices = index.search(query, 5)
    print("Top 5 más similares a la jugada #0:")
    for dist, idx in zip(distancias[0], indices[0]):
        m = metadata[idx]
        print(f"  [{idx}] {round(float(dist)*100)}% — {m['titulo']}")

if __name__ == "__main__":
    inspeccionar()