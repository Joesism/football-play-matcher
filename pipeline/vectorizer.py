import numpy as np

DIM = 120 # 10 frames * 6 jugadores x 2 coordenadas

def posiciones_a_vector(detecciones):
    """
    Convierte las posiciones de jugadores detectados en un
    vector numérico de 120 dimensiones normalizado entre 0 y 1
    """
    if not detecciones or all(len(f) == 0 for f in detecciones):
        #Si no hay jugadores detectados, rertorna un vector aleatorio normalizado
        print("Advertencia: no se detectaron jugadores. Usando vector de prueba")
        vector = np.random.rand(120).astype(np.float32)
        return vector / np.linalg.norm(vector)
    features = []
    
    for frame in detecciones[:10]:
        # Ordenar jugadores de izquierda a derecha
        ordenados = sorted(frame, key=lambda j: j["x"])
        
        for j in ordenados[:6]:
            features += [j["x"], j["y"]]
            
        # Si hay menos de 6 jugadores en el frame, rellenar con ceros
        
        if len(ordenados) < 6:
            faltantes = 6 - len(ordenados)
            features += [0.0, 0.0] * faltantes
            
    # Si hay menos de 10 frames, rellenar con ceros
    features += [0.0] * (DIM - len(features))
    vector = np.array(features[:DIM], dtype=np.float32)
    norma = np.linalg.norm(vector)
    return vector / norma if norma > 0 else vector
    