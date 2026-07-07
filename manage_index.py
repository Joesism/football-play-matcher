import faiss
import json
import numpy as np

INDEX_PATH = "data/index/jugadas.index"
META_PATH  = "data/index/jugadas_meta.json"

def listar_jugadas():
    """Muestra todas las jugadas indexadas con su ID."""
    with open(META_PATH, encoding="utf-8") as f:
        metadata = json.load(f)

    print(f"\n{'='*60}")
    print(f"JUGADAS EN EL ÍNDICE ({len(metadata)} total)")
    print(f"{'='*60}")
    for i, m in enumerate(metadata):
        gol = "✓ GOL" if m["gol"] else "✗ NO GOL"
        print(f"[{i:03d}] {gol} | {m['liga']:<20} | {m['titulo'][:40]}")
    return metadata


def eliminar_jugada(idx):
    """
    Elimina una jugada por su índice.
    FAISS no soporta borrado directo — reconstruimos el índice sin esa jugada.
    """
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, encoding="utf-8") as f:
        metadata = json.load(f)

    if idx < 0 or idx >= len(metadata):
        print(f"Error: índice {idx} fuera de rango (0 a {len(metadata)-1})")
        return

    titulo = metadata[idx]["titulo"]

    # Reconstruir todos los vectores excepto el eliminado
    vectores = []
    for i in range(index.ntotal):
        if i != idx:
            vectores.append(index.reconstruct(i))

    # Reconstruir metadata sin el eliminado
    nueva_metadata = [m for i, m in enumerate(metadata) if i != idx]

    # Crear nuevo índice
    nuevo_index = faiss.IndexFlatIP(index.d)
    if vectores:
        matriz = np.stack(vectores).astype(np.float32)
        nuevo_index.add(matriz)

    # Guardar
    faiss.write_index(nuevo_index, INDEX_PATH)
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(nueva_metadata, f, ensure_ascii=False, indent=2)

    print(f"\nEliminado [{idx}]: {titulo}")
    print(f"Índice actualizado: {nuevo_index.ntotal} jugadas restantes.")


def eliminar_ultimas(n=1):
    """Elimina las últimas N jugadas agregadas — útil para deshacer."""
    with open(META_PATH, encoding="utf-8") as f:
        metadata = json.load(f)

    total = len(metadata)
    indices_a_eliminar = list(range(total - n, total))

    print(f"\nEliminando las últimas {n} jugadas:")
    for i in indices_a_eliminar:
        print(f"  [{i}] {metadata[i]['titulo']}")
        print(f"  [{i}] {metadata[i]['gol']}")

    confirm = input("\n¿Confirmar? (s/n): ")
    if confirm.lower() != "s":
        print("Cancelado.")
        return

    # Eliminar de atrás hacia adelante para no alterar índices
    for i in sorted(indices_a_eliminar, reverse=True):
        eliminar_jugada(i)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("\nUso:")
        print("  python manage_index.py listar")
        print("  python manage_index.py eliminar 5")
        print("  python manage_index.py deshacer")
        print("  python manage_index.py deshacer 3")
        sys.exit()

    comando = sys.argv[1]

    if comando == "listar":
        listar_jugadas()

    elif comando == "eliminar":
        if len(sys.argv) < 3:
            print("Indica el índice a eliminar: python manage_index.py eliminar 5")
        else:
            eliminar_jugada(int(sys.argv[2]))

    elif comando == "deshacer":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        eliminar_ultimas(n)