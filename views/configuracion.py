import flet as ft
try:
    from functions.CalculatorLogic import calculator
except ImportError:
    calculator = None

def vista_configuracion(page: ft.Page):
    # Diccionario para guardar las referencias a los inputs de texto
    # Clave: nombre_edificio, Valor: Ref[TextField]
    inputs_referencias = {}

    def guardar_cambios(e):
        if not calculator: return
        
        nueva_config = calculator.config.copy()
        errores = []

        # Recorremos los inputs y actualizamos el diccionario
        for edificio, ref in inputs_referencias.items():
            valor_txt = ref.current.value.strip()
            try:
                valor_float = float(valor_txt)
                if valor_float < 0: raise ValueError
                
                # Actualizamos la estructura de datos
                if edificio in nueva_config:
                    nueva_config[edificio]['elementosPorSegundo'] = valor_float
            except ValueError:
                errores.append(f"Valor inválido para {edificio}")
        
        if errores:
            mostrar_snack(page, "Error: " + ", ".join(errores), "red")
            return

        # Guardamos en disco
        exito, msg = calculator.guardar_configuracion(nueva_config)
        color = "green" if exito else "red"
        mostrar_snack(page, msg, color)

    def mostrar_snack(page, texto, color):
        page.snack_bar = ft.SnackBar(ft.Text(texto), bgcolor=color)
        page.snack_bar.open = True
        page.update()

    # --- GENERACIÓN DINÁMICA DE CONTROLES ---
    controles_edificios = []
    
    if calculator and calculator.config:
        for nombre_edificio, datos in calculator.config.items():
            # Creamos una referencia para este input específico
            ref_input = ft.Ref[ft.TextField]()
            inputs_referencias[nombre_edificio] = ref_input
            
            val_actual = datos.get('elementosPorSegundo', 0)

            # Tarjeta para cada edificio
            card = ft.Container(
                bgcolor="#2d2d2d",
                padding=15,
                border_radius=10,
                content=ft.Row([ # type: ignore
                    ft.Icon(ft.Icons.SETTINGS_INPUT_COMPONENT, color="cyan"),
                    ft.Text(nombre_edificio.capitalize(), size=16, weight=ft.FontWeight.BOLD, expand=True),
                    ft.TextField(
                        ref=ref_input, # type: ignore
                        value=str(val_actual),
                        label="Items/s",
                        width=100,
                        keyboard_type=ft.KeyboardType.NUMBER,
                        border_color="grey",
                        dense=True # Más compacto
                    )
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            )
            controles_edificios.append(card)
    else:
        controles_edificios.append(ft.Text("No se pudo cargar la configuración."))

    # --- LAYOUT PRINCIPAL ---
    return ft.Container(
        padding=20,
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.TUNE, size=30, color="orange"),
                ft.Text("Configuración de Tasas", size=24, weight=ft.FontWeight.BOLD)
            ], alignment=ft.MainAxisAlignment.CENTER),
            
            ft.Text("Modifica la velocidad base de cada edificio. Los cambios se guardan en building_config.yaml", 
                   color="grey", size=12, text_align=ft.TextAlign.CENTER),

            ft.Divider(height=20, color="transparent"),

            # Lista scrolleable de edificios
            ft.Container(
                expand=True, # Ocupa el espacio disponible
                content=ft.ListView(
                    controls=controles_edificios,
                    spacing=10,
                    padding=10
                )
            ),

            ft.Divider(),

            # Botón Guardar
            ft.ElevatedButton(
                "Guardar Cambios en YAML",
                icon=ft.Icons.SAVE,
                style=ft.ButtonStyle(bgcolor={"": ft.Colors.GREEN_700}, color={"": "white"}, padding=20), # type: ignore
                width=400,
                on_click=guardar_cambios
            )
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )