import flet as ft
from datetime import datetime


def caja_view(page: ft.Page):
    """Vista de Caja - Versión función"""
    
    print("🔵 Iniciando caja_view...")
    
    # Limpiar la página
    page.clean()
    
    # Configurar la página
    page.title = "MiPOS - Caja"
    page.bgcolor = "#f3f4f6"
    page.padding = 0
    page.window.maximized = True
    
    # =========================
    # DATOS DE EJEMPLO
    # =========================
    ventas_hoy = 125000
    ingresos_hoy = 125000
    egresos_hoy = 15000
    total_hoy = 110000
    
    # =========================
    # SIDEBAR
    # =========================
    def menu_item(icono, texto, ruta, activo=False):
        def on_click(e):
            print(f"🔵 Navegando a: {ruta}")
            page.cambiar_vista(ruta)
        
        return ft.Container(
            bgcolor="#1e3a8a" if activo else "transparent",
            border_radius=8,
            padding=10,
            on_click=on_click,
            ink=True,
            content=ft.Row(
                spacing=10,
                controls=[
                    ft.Icon(icono, color="white", size=18),
                    ft.Text(texto, color="white", size=14),
                ]
            )
        )
    
    sidebar = ft.Container(
        width=220,
        bgcolor="#0f172a",
        padding=20,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text("MiPOS", size=28, weight=ft.FontWeight.BOLD, color="white"),
                ft.Divider(color="white24"),
                menu_item(ft.Icons.HOME, "Inicio", "/inicio"),
                menu_item(ft.Icons.POINT_OF_SALE, "Ventas", "/ventas"),
                menu_item(ft.Icons.INVENTORY_2, "Productos", "/productos"),
                menu_item(ft.Icons.PEOPLE, "Clientes", "/clientes"),
                menu_item(ft.Icons.WAREHOUSE, "Inventario", "/inventarios"),
                menu_item(ft.Icons.BAR_CHART, "Reportes", "/reportes"),
                menu_item(ft.Icons.PERSON, "Usuarios", "/usuarios"),
                menu_item(ft.Icons.POINT_OF_SALE, "Caja", "/caja", activo=True),
            ],
        ),
    )
    
    # =========================
    # TOPBAR
    # =========================
    nombre = "Admin"
    rol = "Administrador"
    
    if hasattr(page, "usuario_activo") and page.usuario_activo:
        nombre = page.usuario_activo.get("nombre", "Admin")
        rol = page.usuario_activo.get("rol", "Administrador")
    
    topbar = ft.Container(
        bgcolor="white",
        padding=15,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text("Gestión de Caja", size=18, weight=ft.FontWeight.BOLD, color="#1f2937"),
                ft.Row(controls=[
                    ft.Icon(ft.Icons.ACCOUNT_CIRCLE, color="gray"),
                    ft.Column(spacing=0, controls=[
                        ft.Text(nombre, size=12, weight=ft.FontWeight.BOLD),
                        ft.Text(f"({rol})", size=10, color="gray"),
                    ]),
                    ft.Icon(ft.Icons.SETTINGS, color="gray"),
                ])
            ]
        )
    )
    
    # =========================
    # TARJETA RESUMEN
    # =========================
    fecha_actual = datetime.now().strftime("%A, %d de %B de %Y")
    
    tarjeta_resumen = ft.Card(
        elevation=3,
        content=ft.Container(
            width=400,
            padding=20,
            content=ft.Column(
                controls=[
                    ft.Text(fecha_actual, size=14, color="gray"),
                    ft.Text("Resumen del día", size=18, weight=ft.FontWeight.BOLD, color="#1f2937"),
                    ft.Divider(),
                    ft.Row(
                        [ft.Text("Ventas del día:", size=14), 
                         ft.Text(f"${ventas_hoy:,.0f}", size=14, color="green", weight=ft.FontWeight.BOLD)],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Row(
                        [ft.Text("Ingresos:", size=14), 
                         ft.Text(f"${ingresos_hoy:,.0f}", size=14, color="green")],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Row(
                        [ft.Text("Egresos:", size=14), 
                         ft.Text(f"${egresos_hoy:,.0f}", size=14, color="red")],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Divider(),
                    ft.Row(
                        [ft.Text("Total:", size=16, weight=ft.FontWeight.BOLD), 
                         ft.Text(f"${total_hoy:,.0f}", size=18, color="#1e3a8a", weight=ft.FontWeight.BOLD)],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ]
            )
        )
    )
    
    # =========================
    # BOTONES DE ACCIÓN
    # =========================
    def mostrar_mensaje(e, tipo):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(f"Funcionalidad de {tipo} - En desarrollo"),
            bgcolor="#1e3a8a",
        )
        page.snack_bar.open = True
        page.update()
    
    botones_accion = ft.Row(
        spacing=20,
        controls=[
            ft.ElevatedButton(
                "💰 Ingreso",
                icon=ft.Icons.ARROW_UPWARD,
                bgcolor="green",
                color="white",
                on_click=lambda e: mostrar_mensaje(e, "Ingreso"),
            ),
            ft.ElevatedButton(
                "💸 Egreso",
                icon=ft.Icons.ARROW_DOWNWARD,
                bgcolor="red",
                color="white",
                on_click=lambda e: mostrar_mensaje(e, "Egreso"),
            ),
            ft.ElevatedButton(
                "📊 Reporte de Caja",
                icon=ft.Icons.BAR_CHART,
                bgcolor="#1e3a8a",
                color="white",
                on_click=lambda e: mostrar_mensaje(e, "Reporte"),
            ),
        ]
    )
    
    # =========================
    # TABLA DE MOVIMIENTOS
    # =========================
    movimientos_ejemplo = [
        {"fecha": "10/06/2024 10:30", "tipo": "Ingreso", "concepto": "Venta #001", "monto": 25000},
        {"fecha": "10/06/2024 11:15", "tipo": "Ingreso", "concepto": "Venta #002", "monto": 35000},
        {"fecha": "10/06/2024 12:00", "tipo": "Egreso", "concepto": "Compra proveedor", "monto": 15000},
        {"fecha": "10/06/2024 14:30", "tipo": "Ingreso", "concepto": "Venta #003", "monto": 65000},
    ]
    
    filas = []
    for m in movimientos_ejemplo:
        color_monto = "green" if m["tipo"] == "Ingreso" else "red"
        filas.append(
            ft.DataRow(cells=[
                ft.DataCell(ft.Text(m["fecha"], size=12)),
                ft.DataCell(ft.Text(m["tipo"], size=12)),
                ft.DataCell(ft.Text(m["concepto"], size=12)),
                ft.DataCell(ft.Text(f"${m['monto']:,.0f}", size=12, color=color_monto, weight=ft.FontWeight.BOLD)),
            ])
        )
    
    tabla_movimientos = ft.Container(
        bgcolor="white",
        border_radius=10,
        padding=10,
        content=ft.DataTable(
            heading_row_color="#1e3a8a",
            columns=[
                ft.DataColumn(ft.Text("Fecha", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Tipo", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Concepto", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Monto", color="white", weight=ft.FontWeight.BOLD, size=12)),
            ],
            rows=filas,
        )
    )
    
    # =========================
    # CONTENIDO PRINCIPAL
    # =========================
    contenido = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                topbar,
                ft.Container(height=20),
                ft.Text("Caja", size=24, weight=ft.FontWeight.BOLD, color="#1f2937"),
                ft.Text("Gestión de ingresos y egresos del día", size=13, color="gray"),
                ft.Container(height=20),
                ft.Row([tarjeta_resumen], alignment=ft.MainAxisAlignment.CENTER),
                ft.Container(height=20),
                botones_accion,
                ft.Container(height=20),
                ft.Text("Últimos movimientos", size=16, weight=ft.FontWeight.BOLD),
                ft.Container(height=10),
                tabla_movimientos,
            ]
        )
    )
    
    # =========================
    # LAYOUT FINAL
    # =========================
    page.add(ft.Row([sidebar, contenido], expand=True, spacing=0))
    page.update()
    print("🟢 caja_view cargada correctamente")