import flet as ft
from database.init_db import inicializar_db
from views.login import login_view


def main(page: ft.Page):

    # =========================
    # INICIALIZAR BASE DE DATOS
    # =========================
    inicializar_db()

    # =========================
    # CONFIGURACIÓN
    # =========================
    page.title = "MiPOS"
    page.window.width = 500
    page.window.height = 340
    page.padding = 0
    page.bgcolor = "#f5f5f5"

    # =========================
    # CAMBIAR VISTA
    # =========================
    def cambiar_vista(ruta):
        print(f"🔄 Cambiando a ruta: {ruta}")
        page.clean()

        if ruta == "/":
            from views.login import login_view
            login_view(page)

        elif ruta == "/inicio":
            from views.inicio import inicio_view
            inicio_view(page)

        elif ruta == "/productos":
            from views.productos import ProductosView
            page.add(ProductosView(page))

        elif ruta == "/ventas":
            from views.ventas import ventas_view
            ventas_view(page)
        
        elif ruta == "/clientes":
            from views.clientes import ClientesView
            page.add(ClientesView(page))
        
        elif ruta == "/inventarios":
            from views.inventarios import InventarioView
            page.add(InventarioView(page))
        
        elif ruta == "/reportes":  
            from views.reportes import ReportesView
            page.add(ReportesView(page))
        
        elif ruta == "/usuarios":
            from views.usuarios import usuarios_view
            usuarios_view(page)
        
        elif ruta == "/caja":
            print("🔵 Intentando importar caja_view...")
            from views.caja import caja_view
            print("🔵 caja_view importada, ejecutando...")
            caja_view(page)
            print("🔵 caja_view ejecutada")

        page.update()

    page.cambiar_vista = cambiar_vista

    # =========================
    # INICIAR EN LOGIN
    # =========================
    login_view(page)


ft.app(target=main)