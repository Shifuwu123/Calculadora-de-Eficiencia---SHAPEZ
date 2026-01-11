import flet as ft
import os
import sys

# Asegurar rutas
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

# Importamos solo lo necesario
from views import calculadora, configuracion

def main(page: ft.Page):
    page.title = "Shapez Tools"
    page.bgcolor = "#222222"
    page.padding = 0 
    
    # Contenedor dinámico
    contenedor_principal = ft.Container(
        content=calculadora.vista_calculadora(page),
        expand=True, 
        padding=20,
        bgcolor="#222222"
    )

    def cambiar_tab(e):
        idx = e.control.selected_index
        # Reajustamos índices: 0 -> Calculadora, 1 -> Configuración
        if idx == 0:
            contenedor_principal.content = calculadora.vista_calculadora(page)
        elif idx == 1:
            contenedor_principal.content = configuracion.vista_configuracion(page)
        page.update()

    # Barra Lateral Simplificada
    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=100,
        min_extended_width=200,
        bgcolor="#111111",
        destinations=[
            # Eliminado el visualizador independiente
            ft.NavigationRailDestination(
                icon=ft.Icons.CALCULATE_OUTLINED, 
                selected_icon=ft.Icons.CALCULATE, 
                label="Planificador"
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.SETTINGS_OUTLINED, 
                selected_icon=ft.Icons.SETTINGS, 
                label="Configuración"
            ),
        ],
        on_change=cambiar_tab,
    )

    page.add(
        ft.Row(
            [
                rail,
                ft.VerticalDivider(width=1, color="grey"),
                contenedor_principal,
            ],
            expand=True,
        )
    )

if __name__ == "__main__":
    try:
        ft.app(target=main)
    except Exception as e:
        print(f"Error lanzando app: {e}")