import os
from datetime import datetime

# Dimensiones del mapa en consola
ANCHO = 60
ALTO  = 20

def posicion_a_coordenadas(x, y, ancho=ANCHO, alto=ALTO):
    """
    Convierte posición normalizada (0-1) a coordenadas del mapa ASCII.
    x=0 es banda izquierda, x=1 es banda derecha.
    y=0 es arriba, y=1 es abajo.
    """
    col = int(x * (ancho - 2))
    fila = int(y * (alto - 2))
    return max(0, min(col, ancho - 3)), max(0, min(fila, alto - 3))


def construir_mapa(jugadores):
    """
    Recibe lista de jugadores con x, y, id.
    Retorna el mapa ASCII como string.
    """
    # Crear grid vacío
    grid = [[" " for _ in range(ANCHO)] for _ in range(ALTO)]

    # Bordes
    for col in range(ANCHO):
        grid[0][col] = "─"
        grid[ALTO - 1][col] = "─"
    for fila in range(ALTO):
        grid[fila][0] = "│"
        grid[fila][ANCHO - 1] = "│"
    grid[0][0] = "┌"
    grid[0][ANCHO - 1] = "┐"
    grid[ALTO - 1][0] = "└"
    grid[ALTO - 1][ANCHO - 1] = "┘"

    # Línea del centro (mitad del campo)
    centro = ANCHO // 2
    for fila in range(1, ALTO - 1):
        grid[fila][centro] = "·"

    # Colocar jugadores
    ids_colocados = []
    for j in jugadores:
        col, fila = posicion_a_coordenadas(j["x"], j["y"])
        fila_real = fila + 1
        col_real = col + 1

        # Etiqueta corta del ID (últimos 3 dígitos)
        etiqueta = str(j["id"])[-3:]

        # Colocar etiqueta si hay espacio
        if col_real + len(etiqueta) < ANCHO - 1:
            for k, char in enumerate(etiqueta):
                if grid[fila_real][col_real + k] == " ":
                    grid[fila_real][col_real + k] = char
            ids_colocados.append(j["id"])

    lineas = ["".join(fila) for fila in grid]
    return "\n".join(lineas)


class FieldMapper:
    """
    Gestiona el mapa de jugadores — imprime en consola y guarda en log.
    """

    def __init__(self, titulo="jugada"):
        self.ids_vistos = set()
        self.titulo = titulo
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.ruta_log = f"data/logs/{titulo}_{self.timestamp}.log"
        os.makedirs("data/logs", exist_ok=True)

        # Abrir archivo de log
        self.log = open(self.ruta_log, "w", encoding="utf-8")
        encabezado = f"=== JUGADA: {titulo} | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n"
        self.log.write(encabezado)
        print(encabezado.strip())

    def procesar_frame(self, frame_idx, jugadores):
        """
        Llama esto en cada frame. Solo dibuja el mapa si hay IDs nuevos.
        """
        ids_frame = {j["id"] for j in jugadores}
        ids_nuevos = ids_frame - self.ids_vistos

        if not ids_nuevos:
            return  # Sin IDs nuevos, no hace nada

        self.ids_vistos.update(ids_nuevos)

        # Construir encabezado
        nuevos_str = ", ".join(str(i) for i in sorted(ids_nuevos))
        linea = f"\nFrame {frame_idx:03d} — IDs nuevos detectados: {nuevos_str}"
        linea += f"\nTotal en campo: {len(jugadores)} jugadores | Acumulados: {len(self.ids_vistos)}"

        # Construir mapa
        mapa = construir_mapa(jugadores)

        output = linea + "\n" + mapa + "\n"

        # Imprimir en consola
        print(output)

        # Guardar en log
        self.log.write(output)
        self.log.flush()  # Forzar escritura inmediata al disco

    def cerrar(self):
        """Cierra el archivo de log correctamente."""
        resumen = f"\n=== FIN | {len(self.ids_vistos)} IDs únicos detectados ===\n"
        print(resumen)
        self.log.write(resumen)
        self.log.close()
        print(f"Log guardado en: {self.ruta_log}")