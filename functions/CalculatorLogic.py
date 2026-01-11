import yaml
import os

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(os.path.dirname(CURRENT_DIR), "config", "building_config.yaml")
SHAPES_CONFIG_PATH = os.path.join(os.path.dirname(CURRENT_DIR), "config", "shapes_config.yaml")

class FactoryCalculator:
    def __init__(self):
        self.config = self._load_yaml(CONFIG_PATH)
        self.shapes_config = self._load_yaml(SHAPES_CONFIG_PATH)
        self.colores_map = self.shapes_config.get('codigos_colores', {})

    def _load_yaml(self, path):
        try:
            if not os.path.exists(path): return {}
            with open(path, 'r', encoding='utf-8') as f: return yaml.safe_load(f)
        except Exception as e:
            print(f"Error cargando {path}: {e}")
            return {}

    # --- NUEVO MÉTODO PARA GUARDAR ---
    def guardar_configuracion(self, nueva_config):
        """Sobrescribe el archivo YAML con los nuevos datos."""
        try:
            with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
                yaml.dump(nueva_config, f, default_flow_style=False, allow_unicode=True)
            # Recargamos la config en memoria
            self.config = nueva_config
            return True, "Configuración guardada correctamente."
        except Exception as e:
            return False, f"Error al guardar: {str(e)}"

    def obtener_nombres_edificios(self):
        if not self.config: return []
        return sorted(list(self.config.keys()))

    def obtener_colores_extraccion(self):
        primarios = ['r', 'g', 'b', 'u'] 
        return [(k, v) for k, v in self.colores_map.items() if k in primarios]

    def obtener_colores_mezcla(self):
        primarios = ['r', 'g', 'b', 'u']
        return [(k, v) for k, v in self.colores_map.items() if k not in primarios]

    def traducir_codigo(self, codigo):
        if codigo in self.colores_map: return self.colores_map[codigo]
        if ":" in codigo or len(codigo) > 1: return f"Shape ({codigo})"
        return codigo

    def calcular_paso_manual(self, edificio_nombre, tasa_objetivo):
        datos_edificio = self.config.get(edificio_nombre, {})
        velocidad_base = datos_edificio.get('elementosPorSegundo', 1)
        return {
            "edificio": edificio_nombre,
            "velocidad_base": velocidad_base,
            "cantidad_edificios": round(tasa_objetivo / velocidad_base, 2),
            "tasa_inputs_total": round(tasa_objetivo, 2)
        }

calculator = FactoryCalculator()