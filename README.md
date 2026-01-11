# Calculadora de Eficiencia - SHAPEZ

Una herramienta desarrollada en Python con Flet para ayudar a los jugadores de **Shapez** a calcular la eficiencia de sus fábricas y planificar su producción.

## Características

- **Planificador de Producción**: Calcula tasas de producción y eficiencia de tus diseños.
- **Interfaz Moderna**: Construida con Flet para una experiencia de usuario fluida y reactiva (estilo oscuro).
- **Configuración**: Ajusta parámetros para adaptar la calculadora a tus necesidades.

## Funcionamiento y UI

La aplicación cuenta con una interfaz intuitiva dividida en dos secciones principales, accesible desde la barra de navegación lateral:

### 1. Planificador (Calculator)
Es la pantalla principal donde realizas los cálculos de producción.
- **Modo de Entrada**: Permite seleccionar entre ingresar un código de forma manual (`RpRpRpRp...`), seleccionar un recurso extractable o una mezcla de colores.
- **Parámetros**:
    - **Tasa**: La cantidad de items por segundo que deseas producir.
    - **Unidad**: Puedes elegir entre "Items/s" o "Cintas completas" (basado en cintas de 12 items/s).
    - **Edificio**: Selecciona la máquina que procesará el recurso (ej. Cortador, Apilador, Mezcladora).
- **Tabla de Resultados**: Al pulsar "Agregar", se genera una fila en la tabla mostrando:
    - Referencia visual (Imagen generada o color).
    - Cantidad de edificios necesarios.
    - Tasa de inputs requerida por máquina y total.

### 2. Configuración
Permite afinar la lógica de cálculo.
- **Velocidades Base**: Modifica la velocidad de procesamiento (items/s) para cada tipo de edificio.
- **Persistencia**: Los cambios se guardan en un archivo `building_config.yaml` para que se mantengan entre sesiones.

### Detalle Técnico (Flet)
La interfaz utiliza **Flet** para renderizar componentes nativos de manera reactiva:
- **Navegación**: Implementada con `ft.NavigationRail` para un cambio de pestañas fluido sin recargar la página.
- **Componentes**: Uso extensivo de `ft.Container` para el diseño y `ft.DataTable` para mostrar los resultados de manera estructurada.


## Estructura del Proyecto

El proyecto está organizado en módulos para facilitar su mantenimiento:

- `main.py`: Punto de entrada de la aplicación. Configura la ventana principal y la navegación.
- `views/`: Contiene las vistas de la interfaz de usuario.
    - `calculadora.py`: Lógica y UI de la calculadora principal.
    - `configuracion.py`: UI para las opciones de configuración.
- `functions/`: Lógica de negocio y cálculos.
    - `CalculatorLogic.py`: Algoritmos para el cálculo de eficiencia.
    - `ShapezViewer.py`: Visualizador de formas (si aplica).

## Requisitos

- Python 3.x
- Flet

## Instalación y Uso

1.  **Clonar el repositorio** (si aplica) o descargar el código.

2.  **Instalar dependencias**:
    Asegúrate de tener instalado Flet. Puedes instalar las dependencias necesarias usando el archivo en `config`:
    ```bash
    pip install -r config/requirements.txt
    ```

3.  **Ejecutar la aplicación**:
    Navega al directorio del proyecto y ejecuta:
    ```bash
    python main.py
    ```

## Tecnologías

- [Python](https://www.python.org/)
- [Flet](https://flet.dev/)

---
Desarrollado para la comunidad de Shapez.
