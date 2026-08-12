# ⚽ Football Play Matcher

> **Encuentra jugadas profesionales similares a la tuya** — sube un fragmento de video y la IA analiza las posiciones de los jugadores para encontrar jugadas parecidas en ligas profesionales, organizadas por similitud y resultado (gol / no gol).

---

## ¿Qué hace esto?

Imagina que grabaste una jugada con tus amigos o en tu club. La subes a esta app y en segundos ves: *"esta jugada tuya se parece en un 82% a un contraataque de Mbappé en Champions League — y así es como terminó"*.

El sistema analiza el **patrón de movimiento de los jugadores**, no el video en sí. Eso significa que funciona igual con un video de alta calidad de la Premier League que con uno grabado con el celular en una cancha de barrio.

---

## Cómo funciona por dentro

```
Tu video
   ↓
Extracción de fotogramas (OpenCV)
   ↓
Detección de jugadores (YOLOv8)
   ↓
Vector de 120 dimensiones (posiciones normalizadas)
   ↓
Búsqueda de similitud (FAISS — producto interno)
   ↓
Resultados ordenados por % de parecido + gol/no gol
```

---

## Stack tecnológico

| Capa | Tecnología |
|---|---|
| Detección de jugadores | YOLOv8 (Ultralytics) |
| Búsqueda vectorial | FAISS (Facebook AI) |
| Backend API | FastAPI + Uvicorn |
| Frontend | React + Vite |
| Descarga de videos | yt-dlp |
| Procesamiento de video | OpenCV |
| Lenguaje principal | Python 3.12 |

---

## Instalación local

### Requisitos
- Python 3.10 o superior
- Node.js 18 o superior
- Git

### Backend

```bash
git clone https://github.com/Joesism/football-play-matcher.git
cd football-play-matcher

python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Base de datos inicial

```bash
python build_database.py
```

Esto genera un índice FAISS con jugadas de prueba para que puedas probar el sistema de inmediato.

### Levantar el servidor

```bash
uvicorn api.main:app --reload
```

API disponible en `http://localhost:8000` — documentación automática en `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend disponible en `http://localhost:5173`.

---

## Agregar jugadas reales a la base de datos

Edita y sube framgentos de videos con `videos_queue.json` con URLs de YouTube y rangos de tiempo:

```json
[
  {
    "url": "https://www.youtube.com/watch?v=VIDEO_ID",
    "liga": "Champions League",
    "plataforma": "YouTube",
    "jugadas": [
      { "inicio": "1:23", "fin": "1:38", "gol": true },
      { "inicio": "4:05", "fin": "4:20", "gol": false }
    ]
  }
]
```

Luego:

```bash
python add_video.py
```

El sistema descarga el video, lo analiza con YOLOv8, verifica que sea fútbol real y lo indexa automáticamente.

---

## Estructura del proyecto

```
football-play-matcher/
├── api/                    # Backend FastAPI
│   ├── main.py             # Servidor principal
│   └── routes.py           # Endpoints /buscar y /salud
├── pipeline/               # Lógica de procesamiento
│   ├── frame_extractor.py  # Extrae fotogramas del video
│   ├── yolo_detector.py    # Detecta jugadores + verifica campo
│   ├── vectorizer.py       # Convierte posiciones en vector
│   ├── faiss_indexer.py    # Construye y carga el índice FAISS
│   └── similarity_search.py # Motor de búsqueda por similitud
├── frontend/               # React + Vite
│   └── src/App.tsx         # App completa en un archivo
├── add_video.py            # Agregar jugadas a la base de datos
├── build_database.py       # Construir índice desde cero
├── manage_index.py         # Listar, eliminar y deshacer jugadas
├── check_vectors.py        # Diagnosticar calidad de vectores
├── inspect_index.py        # Inspeccionar el índice FAISS
├── videos_queue.json       # Cola de videos a procesar
└── requirements.txt        # Dependencias Python
```

---

## Sistema de verificación automática

Cada video pasa por dos filtros antes de indexarse:

1. **Filtro de campo** — detecta verde del campo en 3 frames (inicio, mitad, fin). Si menos de 2 de 3 superan el 40% de verde, intenta con 5 frames aleatorios.
2. **Contexto YOLO** — verifica que haya al menos 2 jugadores y preferiblemente un balón visible.

Solo los videos que pasan ambos filtros quedan en estado `verificado_auto` y son visibles para los usuarios.

---

## Cómo contribuir

Este proyecto está en fase activa de desarrollo. Hay muchas áreas donde puedes aportar:

### Prioridad alta
- [ ] **Interpolación entre cortes de cámara** — cuando hay un cambio de plano durante la jugada, los vectores se rompen. La solución es interpolar posiciones entre el último frame antes del corte y el primero después, emparejando jugadores por proximidad.
- [ ] **Base de datos real** — actualmente hay ~40 jugadas verificadas. Necesitamos llegar a 1000+ para que el motor de similitud sea realmente útil. Si quieres contribuir jugadas de ligas específicas, abre un issue.
- [ ] **Mejora del vectorizador** — el vector actual solo captura posición X,Y. Agregar velocidad y ángulo de movimiento mejoraría mucho la precisión.

### Prioridad media
- [ ] **Verificación humana** — interfaz para revisar jugadas en estado `pendiente` antes de mostrarlas a usuarios.
- [ ] **Modelo YOLOv8 especializado en fútbol** — el modelo base detecta personas en general. Un modelo entrenado específicamente en fútbol mejoraría la detección en tomas aéreas.
- [ ] **Soporte para más plataformas** — ESPN, DAZN, Vimeo.

### Prioridad baja
- [ ] **App móvil** — para subir videos directamente desde el celular.
- [ ] **Clasificación automática de tipo de jugada** — contraataque, tiro libre, corner, etc.
- [ ] **Comparación de múltiples jugadas** — analizar patrones a lo largo de un partido completo.

---

## API Reference

### `POST /buscar`
Recibe un video y retorna jugadas similares.

**Parámetros:**
- `video` (form-data) — archivo de video MP4/MOV/AVI
- `tolerancia` (query, default: 0.75) — similitud mínima entre 0 y 1

**Respuesta:**
```json
{
  "frames_analizados": 35,
  "resultados": {
    "total": 8,
    "con_gol": [
      {
        "similitud": 82,
        "titulo": "Mbappé — contraataque 3v2",
        "liga": "Champions League",
        "link": "https://youtube.com/watch?v=...&t=45s",
        "gol": true,
        "plataforma": "YouTube"
      }
    ],
    "sin_gol": []
  }
}
```

### `GET /salud`
Verifica que el servidor esté corriendo.

---

## Licencia

MIT — libre para usar, modificar y distribuir.

---

*Construido con curiosidad en Colombia 🇨🇴 — si tienes ideas, abre un issue o escríbeme directamente.*
