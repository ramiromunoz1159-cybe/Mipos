import flet as ft


# =========================
# COLORES
# =========================
SIDEBAR_BG = "#1E1E2E"
CONTENT_BG = "#F4F6FA"
ACCENT_BLUE = "#4A90D9"
TEXT_WHITE = "#FFFFFF"
TEXT_DARK = "#2D2D2D"
MENU_ACTIVE = "#3A3A55"


# =========================
# SIDEBAR (MEJORADA SOLO EN DISEÑO)
# =========================
def crear_sidebar(page, ruta_actual="/inicio"):

    menu_items = [
        (ft.Icons.HOME,          "Inicio",     "/inicio"),
        (ft.Icons.SHOPPING_CART, "Ventas",     "/ventas"),
        (ft.Icons.INVENTORY_2,   "Productos",  "/productos"),
        (ft.Icons.PEOPLE,        "Clientes",   "/clientes"),
        (ft.Icons.WAREHOUSE,     "Inventario", "/inventarios"),
        (ft.Icons.BAR_CHART,     "Reporte",    "/reportes"),
        (ft.Icons.PERSON,        "Usuario",    "/usuarios"),
        (ft.Icons.POINT_OF_SALE, "Caja",       "/caja"),
    ]

    def construir_item(icono, etiqueta, ruta):

        activo = ruta == ruta_actual

        def on_click(e, r=ruta):
            if r:
                page.cambiar_vista(r)

        return ft.Container(
            bgcolor=MENU_ACTIVE if activo else "transparent",
            border_radius=10,
            padding=12,
            on_click=on_click,
            ink=True,
            animate=ft.Animation(200, ft.AnimationCurve.EASE_IN_OUT),
            content=ft.Row(
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        icono,
                        color=TEXT_WHITE if activo else "#CFCFD6",
                        size=20,
                    ),
                    ft.Text(
                        etiqueta,
                        color=TEXT_WHITE if activo else "#CFCFD6",
                        size=14,
                        weight=ft.FontWeight.BOLD if activo else ft.FontWeight.W_400,
                    ),
                ],
            ),
        )

    logo = ft.Container(
        content=ft.Text(
            "MiPOS",
            size=22,
            weight=ft.FontWeight.BOLD,
            color=TEXT_WHITE,
        ),
        padding=20,
    )

    menu = ft.Column(
        controls=[construir_item(i, e, r) for i, e, r in menu_items],
        spacing=6,
    )

    return ft.Container(
        width=200,
        bgcolor=SIDEBAR_BG,
        content=ft.Column(
            controls=[
                logo,
                ft.Divider(color="#ffffff22"),
                menu
            ],
            spacing=0,
        ),
    )


# =========================
# TOPBAR
# =========================
def crear_topbar(page):

    nombre = "Admin"
    rol = "Administrador"

    if hasattr(page, "usuario_activo") and page.usuario_activo:
        nombre = page.usuario_activo.get("nombre", "Admin")
        rol = page.usuario_activo.get("rol", "Administrador")

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Text(
                    "Punto de venta y Gestión de inventario",
                    size=14,
                    color=TEXT_DARK,
                ),
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ACCOUNT_CIRCLE, color=ACCENT_BLUE, size=28),
                        ft.Column(
                            controls=[
                                ft.Text(nombre, size=13, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
                                ft.Text(f"({rol})", size=11, color="#888888"),
                            ],
                            spacing=0,
                        ),
                        ft.Icon(ft.Icons.SETTINGS, color="#888888", size=20),
                    ],
                    spacing=8,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        padding=20,
        bgcolor=TEXT_WHITE,
    )


# =========================
# EJEMPLO DE USO (INICIO)
# =========================
def inicio_view(page: ft.Page):

    page.title = "MiPOS - Inicio"
    page.bgcolor = CONTENT_BG
    page.padding = 0
    page.window.maximized = True

    sidebar = crear_sidebar(page, ruta_actual="/inicio")

    area_derecha = ft.Column(
        controls=[
            crear_topbar(page),
            ft.Container(
                content=ft.Text("Dashboard principal"),
                padding=24,
                expand=True
            )
        ],
        expand=True,
        spacing=0,
    )

    page.add(
        ft.Row(
            controls=[
                sidebar,
                area_derecha,
            ],
            expand=True
        )
    )


# =========================
# EJEMPLO DE USO (VENTAS)
# =========================
def ventas_view(page: ft.Page):

    page.title = "MiPOS - Ventas"
    page.bgcolor = CONTENT_BG
    page.padding = 0

    sidebar = crear_sidebar(page, ruta_actual="/ventas")

    content = ft.Container(
        expand=True,
        padding=20,
        content=ft.Text("Pantalla de ventas"),
    )

    page.add(
        ft.Row(
            controls=[sidebar, content],
            expand=True
        )
    )

    def ventas_view(page: ft.Page):

        page.title = "MiPOS - Ventas"
        page.bgcolor = CONTENT_BG
        page.padding = 0

    sidebar = crear_sidebar(page, ruta_actual="/clientes")

    content = ft.Container(
        expand=True,
        padding=20,
        content=ft.Text("Pantalla de clientes"),
    )

    page.add(
        ft.Row(
            controls=[sidebar, content],
            expand=True
        )
    )

