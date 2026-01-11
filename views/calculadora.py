import flet as ft
import time
import os

try:
    from functions.CalculatorLogic import calculator
    # Importamos el generador de imágenes y el mapa de colores
    from functions import ShapezViewer 
except ImportError:
    calculator = None
    ShapezViewer = None

# Ruta para guardar imágenes temporales
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
TEMP_DIR = os.path.join(PROJECT_ROOT, "temp")
os.makedirs(TEMP_DIR, exist_ok=True)

def vista_calculadora(page: ft.Page):
    # --- VARIABLES DE ESTADO ---
    ref_modo_input = ft.Ref[ft.Dropdown]()
    ref_input_dinamico = ft.Ref[ft.Control]()
    ref_cantidad = ft.Ref[ft.TextField]()
    ref_unidad = ft.Ref[ft.Dropdown]()
    ref_edificio = ft.Ref[ft.Dropdown]()
    ref_tabla_pasos = ft.Ref[ft.DataTable]()
    ref_container_input = ft.Ref[ft.Container]()

    # --- DATOS ---
    if calculator:
        lista_edificios = calculator.obtener_nombres_edificios()
        colores_primarios = calculator.obtener_colores_extraccion()
        colores_mezcla = calculator.obtener_colores_mezcla()
    else:
        lista_edificios, colores_primarios, colores_mezcla = [], [], []

    opciones_edificios = [ft.dropdown.Option(n) for n in lista_edificios]
    opciones_primarios = [ft.dropdown.Option(key=c, text=n) for c, n in colores_primarios]
    opciones_mezcla = [ft.dropdown.Option(key=c, text=n) for c, n in colores_mezcla]

    # --- LÓGICA VISUAL (HELPER) ---
    def obtener_widget_referencia(modo, valor):
        """Devuelve una Imagen (Shape) o un Container (Color)"""
        
        # CASO 1: Código de Forma (Imagen)
        if modo == "manual":
            # Nombre único para evitar caché o sobreescritura
            nombre_archivo = f"ref_{int(time.time()*1000)}.png"
            ruta_img = os.path.join(TEMP_DIR, nombre_archivo)
            
            # Generamos la imagen
            if ShapezViewer:
                ShapezViewer.generar_imagen_shape(valor, ruta_img, size=128)
                return ft.Container(
                    content=ft.Image(src=ruta_img, fit=ft.BoxFit.CONTAIN),
                    width=40, height=40,
                    bgcolor="#333333", border_radius=5
                )
            else:
                return ft.Icon(ft.Icons.BROKEN_IMAGE)

        # CASO 2: Color (Cuadrado Pintado)
        else: 
            # Buscamos el hexadecimal en el mapa de ShapezViewer
            # ShapezViewer.COLOR_MAP usa claves minúsculas 'r', 'g', etc.
            color_hex = ShapezViewer.COLOR_MAP.get(valor, "#888888") # Gris si no encuentra #type: ignore
            return ft.Container(
                width=30, height=30,
                bgcolor=color_hex,
                border=ft.border.all(2, "white"),
                border_radius=5,
                tooltip=f"Color: {valor}"
            )

    # --- LÓGICA EVENTOS ---
    def cambiar_modo_input(e):
        modo = ref_modo_input.current.value #type: ignore
        
        if modo == "manual":
            nuevo_input = ft.TextField(
                ref=ref_input_dinamico, #type: ignore
                label="Código de Forma",
                value="RpRpRpRp:CwCwCwCw",
                border_color="blue",
                prefix_icon=ft.Icons.SHAPE_LINE,
                expand=True
            )
        elif modo == "extraccion":
            nuevo_input = ft.Dropdown(
                ref=ref_input_dinamico, #type: ignore
                label="Recurso Primario",
                options=opciones_primarios,
                border_color="green",
                leading_icon=ft.Icons.GRASS,
                expand=True
            )
        else: 
            nuevo_input = ft.Dropdown(
                ref=ref_input_dinamico, #type: ignore
                label="Mezcla / Color",
                options=opciones_mezcla,
                border_color="purple",
                leading_icon=ft.Icons.WATER_DROP,
                expand=True
            )

        ref_container_input.current.content = nuevo_input #type: ignore
        ref_container_input.current.update() #type: ignore

    def btn_agregar_paso_click(e):
        modo = ref_modo_input.current.value #type: ignore
        control_input = ref_input_dinamico.current
        valor_item = control_input.value if control_input else "" #type: ignore
        valor_item = valor_item.strip() if valor_item else ""

        cantidad_txt = ref_cantidad.current.value.strip() #type: ignore
        unidad = ref_unidad.current.value #type: ignore
        edificio_selec = ref_edificio.current.value #type: ignore

        errores = []
        if not valor_item: errores.append("Falta especificar el Item.")
        if not cantidad_txt.isdigit(): errores.append("Cantidad inválida.")
        if not edificio_selec: errores.append("Selecciona un edificio.")
        if errores:
            mostrar_snack(page, "Error: " + ", ".join(errores), "red")
            return

        # Cálculos
        tasa_real = float(cantidad_txt)
        if unidad == "Cintas (12/s)": tasa_real *= 12
        
        if calculator:
            resultado = calculator.calcular_paso_manual(edificio_selec, tasa_real)
            nombre_item_bonito = calculator.traducir_codigo(valor_item)
        else: return

        # Generamos el widget visual (Imagen o Color)
        widget_ref = obtener_widget_referencia(modo, valor_item)

        # Fila de la Tabla
        nueva_fila = ft.DataRow(cells=[
            ft.DataCell(widget_ref), # <--- COLUMNA VISUAL (REF)
            ft.DataCell(ft.Text(nombre_item_bonito, weight=ft.FontWeight.BOLD)),
            ft.DataCell(ft.Text(f"{tasa_real}/s")),
            ft.DataCell(ft.Row([
                ft.Icon(ft.Icons.BUSINESS, size=15, color="cyan"),
                ft.Text(f" {edificio_selec}")
            ])),
            ft.DataCell(ft.Text(f"{resultado['cantidad_edificios']}", color="orange", weight=ft.FontWeight.BOLD)),
            ft.DataCell(ft.Text(f"{resultado['velocidad_base']}/s", italic=True, color="grey")),
            ft.DataCell(ft.Text(f"{resultado['tasa_inputs_total']}/s", weight=ft.FontWeight.BOLD))
        ])
        
        ref_tabla_pasos.current.rows.append(nueva_fila) #type: ignore
        ref_tabla_pasos.current.update() #type: ignore
        mostrar_snack(page, "Paso agregado", "green")

    def mostrar_snack(page, texto, color):
        page.snack_bar = ft.SnackBar(ft.Text(texto), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    def btn_limpiar_click(e):
        ref_tabla_pasos.current.rows.clear() #type: ignore
        ref_tabla_pasos.current.update() #type: ignore

    # --- COMPONENTES INICIALES ---
    input_inicial = ft.TextField(
        ref=ref_input_dinamico, #type: ignore
        label="Código de Forma",
        value="RpRpRpRp:CwCwCwCw",
        border_color="blue",
        prefix_icon=ft.Icons.SHAPE_LINE,
        expand=True
    )

    # --- LAYOUT ---
    return ft.Container(
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            auto_scroll=True,
            controls= [
                ft.Row([
                    ft.Icon(ft.Icons.PRECISION_MANUFACTURING, size=30, color="orange"),
                    ft.Text("Planificador de Fábrica", size=24, weight=ft.FontWeight.BOLD)
                ], alignment=ft.MainAxisAlignment.CENTER),
                
                ft.Divider(height=20, color="transparent"),

                # FORMULARIO
                ft.Container(
                    bgcolor="#2d2d2d", padding=20, border_radius=15,
                    content=ft.Column([ #type: ignore
                        ft.Row([ #type: ignore
                            ft.Dropdown(
                                ref=ref_modo_input, #type: ignore
                                label="Modo",
                                width=150,
                                value="manual",
                                options=[
                                    ft.dropdown.Option("manual", "Código"),
                                    ft.dropdown.Option("extraccion", "Extract"),
                                    ft.dropdown.Option("mezcla", "Mezcla"),
                                ],
                                on_select=cambiar_modo_input,
                                leading_icon=ft.Icons.SETTINGS_INPUT_COMPONENT
                            ),
                            ft.Container(ref=ref_container_input, content=input_inicial, expand=True), #type: ignore
                            ft.VerticalDivider(width=10),
                            ft.TextField(ref=ref_cantidad, label="Tasa", value="1", width=80, keyboard_type=ft.KeyboardType.NUMBER), #type: ignore
                            ft.Dropdown(
                                ref=ref_unidad, label="Unidad", width=120, value="Items/s", #type: ignore
                                options=[ft.dropdown.Option("Items/s"), ft.dropdown.Option("Cintas (12/s)")]
                            )
                        ]),
                        ft.Divider(height=10, color="transparent"),
                        ft.Row([ #type: ignore
                            ft.Dropdown(
                                ref=ref_edificio, label="Edificio", options=opciones_edificios, expand=True, leading_icon=ft.Icons.DOMAIN #type: ignore
                            ),
                            ft.ElevatedButton(
                                "Agregar", icon=ft.Icons.ADD_TASK,
                                style=ft.ButtonStyle(bgcolor={"": ft.Colors.GREEN_700}, color={"": "white"}, padding=20), #type: ignore
                                on_click=btn_agregar_paso_click
                            )
                        ])
                    ])
                ),

                ft.Divider(height=30),

                # TABLA
                ft.Row([
                    ft.Text("Plan de Producción:", size=18, weight=ft.FontWeight.BOLD),
                    ft.IconButton(ft.Icons.DELETE_SWEEP, tooltip="Limpiar", on_click=btn_limpiar_click)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                
                ft.Container(
                    bgcolor="#1f1f1f", border_radius=10, padding=10,
                    content=ft.Column([ #type: ignore
                        ft.DataTable(
                            ref=ref_tabla_pasos, #type: ignore
                            data_row_min_height=50, # Altura mínima para que quepa la imagen
                            columns=[
                                ft.DataColumn(label=ft.Text("Ref")), # <--- COLUMNA NUEVA
                                ft.DataColumn(label=ft.Text("Item")),
                                ft.DataColumn(label=ft.Text("Meta")),
                                ft.DataColumn(label=ft.Text("Edificio")),
                                ft.DataColumn(label=ft.Text("Máq", color="orange")),
                                ft.DataColumn(label=ft.Text("Inp/Mq")),
                                ft.DataColumn(label=ft.Text("Inp Total")),
                            ],
                            rows=[], 
                            border=ft.Border.all(1, "grey"),
                            vertical_lines=ft.border.BorderSide(1, "grey"),
                            horizontal_lines=ft.border.BorderSide(1, "grey"),
                            column_spacing=15
                        )
                    ], scroll=ft.ScrollMode.AUTO)
                )
            ], 
            horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )