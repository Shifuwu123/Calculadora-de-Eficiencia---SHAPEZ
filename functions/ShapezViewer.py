import os
import csv
from datetime import datetime
from PIL import Image, ImageDraw

# --- CONFIGURACIÓN DE RUTAS Y LOGS ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS_DIR = os.path.join(BASE_DIR, "logs")

def inicializar_logs():
    os.makedirs(LOGS_DIR, exist_ok=True)
    files = ["execution_log.csv", "error_log.csv"]
    for f in files:
        path = os.path.join(LOGS_DIR, f)
        if not os.path.exists(path):
            with open(path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                # Agregamos columna "Datos" para las coordenadas
                writer.writerow(["Timestamp", "Origen", "Mensaje", "Datos Extra"])

def registrar_log(tipo, mensaje, datos_extra=""):
    inicializar_logs()
    filename = "execution_log.csv" if tipo == 'execution' else "error_log.csv"
    filepath = os.path.join(LOGS_DIR, filename)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(filepath, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([timestamp, "ShapezViewer", mensaje, datos_extra])
    except Exception:
        pass

# --- ESTÉTICA ---
COLOR_MAP = {
    "r": "#ff6666", "g": "#66ff66", "b": "#6666ff", 
    "y": "#ffff66", "p": "#dd66dd", "c": "#66ffff",
    "u": "#aaaaaa", "w": "#ffffff",
}
BORDER_COLOR = "#333333" 
BORDER_WIDTH = 10         
BACKGROUND_COLOR = "#f0f0f0" 

def parse_shape_code(code: str):
    layers_str = code.split(":")
    layers = []
    for layer_str in layers_str:
        quads = []
        i = 0
        while i < len(layer_str):
            chunk = layer_str[i:i+2]
            i += 2
            if chunk == "--":
                quads.append(None)
            else:
                shape = chunk[0]
                color = chunk[1]
                quads.append((shape, color))
        while len(quads) < 4: quads.append(None)
        layers.append(quads)
    return layers

def draw_quadrant(draw: ImageDraw.ImageDraw, quad_index, shape, color, layer_index, total_layers, size=512):
    if shape is None: return

    col = COLOR_MAP.get(color, "#555555")
    cx, cy = size // 2, size // 2
    
    # Escala
    base_radius = size * 0.45 
    scale_factor = 1.0 - (layer_index * 0.15)
    r = base_radius * scale_factor

    # Bounding Box Base
    bbox = [cx - r, cy - r, cx + r, cy + r]
    registrar_log("execution", f"Parámetros de ejecución: r: {r}, cx: {cx}, cy: {cy}, base_radius: {base_radius}, scale_factor: {scale_factor}")
    
    # Variable para guardar los datos del log
    log_coords = ""
    shape_desc = f"{shape}-{color} (Q{quad_index}/L{layer_index})"

    # --- LÓGICA DE FORMAS ---
    start, end = 0, 0  # Para círculos
    coords = []       # Para rectángulos y polígonos
    p = []            # Para polígonos
    
    if shape == "C": # Círculo
        if quad_index == 0:   start, end = 270, 360 
        elif quad_index == 1: start, end = 0, 90    
        elif quad_index == 2: start, end = 90, 180  
        elif quad_index == 3: start, end = 180, 270 
        
        draw.pieslice(bbox, start=start, end=end, fill=col, outline=BORDER_COLOR, width=BORDER_WIDTH)
        log_coords = f"BBox: {bbox} | Angles: {start}-{end}"

    elif shape == "R": # Rectángulo
        if quad_index == 0:   coords = [cx, cy - r, cx + r, cy]
        elif quad_index == 1: coords = [cx, cy, cx + r, cy + r]
        elif quad_index == 2: coords = [cx - r, cy, cx, cy + r]
        elif quad_index == 3: coords = [cx - r, cy - r, cx, cy]
        
        draw.rectangle(coords, fill=col, outline=BORDER_COLOR, width=BORDER_WIDTH)
        log_coords = f"Rect Coords: {coords}"

    elif shape == "S": # Estrella
        m = r * 0.6 
        if quad_index == 0:   p = [(cx, cy), (cx, cy - r), (cx + m, cy - m), (cx + r, cy)]
        elif quad_index == 1: p = [(cx, cy), (cx + r, cy), (cx + m, cy + m), (cx, cy + r)]
        elif quad_index == 2: p = [(cx, cy), (cx, cy + r), (cx - m, cy + m), (cx - r, cy)]
        elif quad_index == 3: p = [(cx, cy), (cx - r, cy), (cx - m, cy - m), (cx, cy - r)]
        
        draw.polygon(p, fill=col, outline=BORDER_COLOR) 
        draw.line(p + [p[0]], fill=BORDER_COLOR, width=BORDER_WIDTH)
        log_coords = f"Poly Points: {p}"

    elif shape == "W": # Windmill (Molinillo) - CORREGIDO
        if quad_index == 0:   # NE -> Pegado al borde DERECHO
            p = [(cx, cy), (cx, cy+(cy-r)), (cx + r, (cy - r)*2), (cx, cy - r)]
        elif quad_index == 1: # SE -> Pegado al borde INFERIOR
            p = [(cx, cy), (cx + r, cy + r), (cx, cy + r)]
        elif quad_index == 2: # SW -> Pegado al borde IZQUIERDO
            p = [(cx, cy), (cx - r, cy + r), (cx - r, cy)]
        elif quad_index == 3: # NW -> Pegado al borde SUPERIOR
            p = [(cx, cy), (cx - r, cy - r), (cx, cy - r)]

        draw.polygon(p, fill=col, outline=BORDER_COLOR)
        draw.line(p + [p[0]], fill=BORDER_COLOR, width=BORDER_WIDTH)
        log_coords = f"Poly Points: {p}"

    # --- GUARDAR LOG DEL DIBUJO ---
    # Registramos qué se dibujó y dónde
    registrar_log("execution", f"Dibujado {shape_desc}", log_coords)


def generar_imagen_shape(codigo: str, ruta_salida: str, size=512):
    try:
        image = Image.new("RGBA", (size, size), BACKGROUND_COLOR)
        draw = ImageDraw.Draw(image) # type: ignore

        layers = parse_shape_code(codigo)
        total_layers = len(layers)
        
        registrar_log('execution', f"--- INICIO GENERACIÓN: {codigo} ---")
        
        for layer_index, layer in enumerate(layers):
            for quad_index, quad in enumerate(layer):
                if quad:
                    draw_quadrant(draw, quad_index, quad[0], quad[1], layer_index, total_layers, size)
        
        image.save(ruta_salida, "PNG")
        registrar_log('execution', f"--- FIN GENERACIÓN: Archivo guardado en {ruta_salida} ---")
        return True

    except Exception as e:
        registrar_log('error', f"Fallo al generar imagen '{codigo}': {str(e)}")
        print(f"Error: {e}")
        return False