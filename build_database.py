import numpy as np
from statsbombpy import sb
from pipeline.faiss_indexer import construir_indice
# uvicorn api.main:app --reload

def evento_a_vector(frames_simulados):
    """
    Convierte eventos de StatsBomb en un vector de 120 dimensiones.
    StatsBomb da posiciones reales de jugadores en coordenadas (x: 0-120, y: 0-80)
    las normalizamos a 0-1.
    """
    features = []

    for frame in frames_simulados[:10]:
        ordenados = sorted(frame, key=lambda j: j["x"])
        for j in ordenados[:6]:
            features += [j["x"] / 120.0, j["y"] / 80.0]  # normalizar
        if len(ordenados) < 6:
            features += [0.0, 0.0] * (6 - len(ordenados))

    features += [0.0] * (120 - len(features))
    vector = np.array(features[:120], dtype=np.float32)
    norma = np.linalg.norm(vector)
    return vector / norma if norma > 0 else vector


def extraer_frames_de_evento(evento, freeze_frame):
    """
    Convierte un freeze frame de StatsBomb en nuestra estructura de frames.
    Un freeze frame es una foto instantánea de dónde están todos los jugadores.
    """
    jugadores = []
    for jugador in freeze_frame:
        loc = jugador.get("location", [0, 0])
        jugadores.append({
            "x": float(loc[0]),
            "y": float(loc[1])
        })
    # Simulamos 10 frames con el mismo freeze frame (es una foto fija)
    return [jugadores] * 10


def construir_base_de_datos():
    print("Cargando partidos de StatsBomb...")

    # Cargamos competiciones gratuitas
    competiciones = sb.competitions()
    print(f"Competiciones disponibles: {len(competiciones)}")

    vectores = []
    metadata = []

    # Usamos la Champions League 2015/16 (gratis en StatsBomb)
    partidos = sb.matches(competition_id=16, season_id=4)
    print(f"Partidos encontrados: {len(partidos)}")

    for _, partido in partidos.iterrows():
        match_id = partido["match_id"]
        home = partido["home_team"]
        away = partido["away_team"]
        print(f"Procesando: {home} vs {away}...")

        try:
            eventos = sb.events(match_id=match_id)

            # Filtrar solo tiros y pases clave que tienen freeze frames
            eventos_clave = eventos[
                eventos["type"].isin(["Shot", "Pass"]) &
                eventos["freeze_frame"].notna()
            ] if "freeze_frame" in eventos.columns else eventos[
                eventos["type"].isin(["Shot", "Pass"])
            ]

            for _, evento in eventos_clave.iterrows():
                freeze = evento.get("freeze_frame", [])
                if not isinstance(freeze, list) or len(freeze) < 3:
                    continue

                frames_simulados = extraer_frames_de_evento(evento, freeze)
                vector = evento_a_vector(frames_simulados)

                es_gol = (
                    evento.get("type") == "Shot" and
                    evento.get("shot_outcome") == "Goal"
                )

                meta = {
                    "titulo": f"{evento.get('player', 'Jugador')} - {evento.get('type', '')}",
                    "liga": "UEFA Champions League",
                    "link": f"https://youtube.com/results?search_query={home}+vs+{away}+goal",
                    "gol": bool(es_gol),
                    "plataforma": "YouTube"
                }

                vectores.append(vector)
                metadata.append(meta)

        except Exception as e:
            print(f"Error en partido {match_id}: {e}")
            continue

    if len(vectores) == 0:
        print("No se encontraron jugadas con freeze frames. Generando datos de prueba...")
        vectores, metadata = generar_datos_prueba()
    else:
        print(f"\n{len(vectores)} jugadas procesadas.")

    construir_indice(vectores, metadata)
    print("Base de datos construida exitosamente.")


def generar_datos_prueba():
    """
    Genera 100 jugadas ficticias para probar el sistema
    mientras conseguimos datos reales.
    """
    print("Generando 100 jugadas de prueba...")
    jugadas = [
        ("Mbappé - contraataque 3v2", "Champions League", "https://youtube.com", True),
        ("Salah - banda derecha veloz", "Premier League", "https://youtube.com", True),
        ("Vinicius - transición rápida", "La Liga", "https://youtube.com", False),
        ("Leao - desborde en banda", "Serie A", "https://youtube.com", True),
        ("Pedri - pase filtrado", "La Liga", "https://youtube.com", False),
    ]

    vectores = []
    metadata = []

    for i in range(100):
        vector = np.random.rand(120).astype(np.float32)
        vector = vector / np.linalg.norm(vector)
        jugada = jugadas[i % len(jugadas)]
        vectores.append(vector)
        metadata.append({
            "titulo": f"{jugada[0]} #{i+1}",
            "liga": jugada[1],
            "link": jugada[2],
            "gol": jugada[3],
            "plataforma": "YouTube"
        })

    return vectores, metadata


if __name__ == "__main__":
    construir_base_de_datos()