import flet as ft
from database.productos_controller import obtener_productos
from decimal import Decimal


def ventas_view(page: ft.Page):

    # ---------------- CONFIGURACIÓN ----------------
    page.title = "MiPOS - Ventas"
    page.padding = 0
    page.bgcolor = "#f5f5f5"
    page.window.width = 1200
    page.window.height = 800

    # ---------------- CARGAR PRODUCTOS ----------------
    productos_bd = obtener_productos()

    # ---------------- COLORES ----------------
    colores = ["#f97316", "#a855f7", "#3b82f6", "#0ea5e9", "#14b8a6", "#2563eb", "#e11d48", "#16a34a"]

    # ---------------- CARRITO ----------------
    carrito = {}

    lista_carrito = ft.Column(spacing=8)
    texto_subtotal = ft.Text("$0", size=14)
    texto_iva = ft.Text("$0", size=14)
    texto_total = ft.Text("$0", size=22, color="#22c55e", weight=ft.FontWeight.BOLD)
    texto_vacio = ft.Text("Agrega productos al carrito.", color="gray", size=13)

    # ---------------- ACTUALIZAR CARRITO ----------------
    def actualizar_carrito_ui():

        lista_carrito.controls.clear()

        if not carrito:
            lista_carrito.controls.append(texto_vacio)
        else:
            for codigo, item in carrito.items():

                precio = Decimal(item["precio"])
                cantidad = item["cantidad"]
                subtotal_item = precio * cantidad

                lista_carrito.controls.append(
                    ft.Container(
                        bgcolor="#f8fafc",
                        border_radius=8,
                        padding=10,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Text(item["nombre"], size=13, weight=ft.FontWeight.BOLD),
                                        ft.Text(f"${precio:,.0f} c/u", size=11, color="gray"),
                                    ],
                                ),
                                ft.Row(
                                    spacing=6,
                                    controls=[
                                        ft.IconButton(ft.Icons.REMOVE, on_click=lambda e, c=codigo: restar_item(c)),
                                        ft.Text(str(cantidad), width=20, text_align="center"),
                                        ft.IconButton(ft.Icons.ADD, on_click=lambda e, c=codigo: sumar_item(c)),
                                        ft.Text(f"${subtotal_item:,.0f}", width=70, text_align="right"),
                                        ft.IconButton(ft.Icons.DELETE, on_click=lambda e, c=codigo: eliminar_item(c)),
                                    ],
                                ),
                            ],
                        ),
                    )
                )

        subtotal = sum(Decimal(i["precio"]) * i["cantidad"] for i in carrito.values())
        iva = subtotal * Decimal("0.19")
        total = subtotal + iva

        texto_subtotal.value = f"${subtotal:,.0f}"
        texto_iva.value = f"${iva:,.0f}"
        texto_total.value = f"${total:,.0f}"

        page.update()

    # ---------------- ACCIONES ----------------
    def agregar_al_carrito(codigo, nombre, precio):
        precio = Decimal(precio)

        if codigo in carrito:
            carrito[codigo]["cantidad"] += 1
        else:
            carrito[codigo] = {"nombre": nombre, "precio": precio, "cantidad": 1}

        actualizar_carrito_ui()

    def sumar_item(codigo):
        carrito[codigo]["cantidad"] += 1
        actualizar_carrito_ui()

    def restar_item(codigo):
        carrito[codigo]["cantidad"] -= 1
        if carrito[codigo]["cantidad"] <= 0:
            del carrito[codigo]
        actualizar_carrito_ui()

    def eliminar_item(codigo):
        if codigo in carrito:
            del carrito[codigo]
        actualizar_carrito_ui()

    # ---------------- PRODUCT CARD ----------------
    def product_card(codigo, nombre, precio, color):

        return ft.Container(
            width=220,
            height=130,
            bgcolor="white",
            border_radius=12,
            padding=12,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Container(
                                width=45,
                                height=45,
                                bgcolor=color,
                                border_radius=10,
                                content=ft.Icon(ft.Icons.SHOPPING_BAG, color="white"),
                            ),
                            ft.ElevatedButton(
                                "Agregar",
                                bgcolor="#22c55e",
                                color="white",
                                on_click=lambda e, c=codigo, n=nombre, p=precio: agregar_al_carrito(c, n, p),
                            ),
                        ],
                    ),
                    ft.Text(nombre, weight=ft.FontWeight.BOLD),
                    ft.Text(f"$ {precio:,.0f}"),
                ],
            ),
        )

    # ---------------- SIDEBAR CORREGIDO ----------------
    def menu_item(icono, texto, ruta, activo=False):

        def on_click(e, r=ruta):
            if r:
                page.cambiar_vista(r)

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
                menu_item(ft.Icons.POINT_OF_SALE, "Ventas", "/ventas", activo=True),
                menu_item(ft.Icons.INVENTORY_2, "Productos", "/productos"),
                menu_item(ft.Icons.PEOPLE, "Clientes", "/clientes"),
                menu_item(ft.Icons.WAREHOUSE, "Inventarios", "/inventarios"),
                menu_item(ft.Icons.BAR_CHART, "Reportes", "/reportes"),
                menu_item(ft.Icons.PERSON, "Usuarios", "/usuarios"),
                menu_item(ft.Icons.PAYMENTS, "Caja", "/caja"),  
            ],
        ),
    )

    # ---------------- PRODUCTOS ----------------
    tarjetas = []
    if productos_bd:
        for i, p in enumerate(productos_bd):
            tarjetas.append(
                product_card(p["codigo"], p["nombre"], p["precio"], colores[i % len(colores)])
            )
    else:
        tarjetas.append(ft.Text("No hay productos", color="gray"))

    products = ft.ResponsiveRow(controls=tarjetas)

    lista_carrito.controls.append(texto_vacio)

    # ---------------- CARRITO ----------------
    cart = ft.Container(
        expand=True,
        bgcolor="white",
        padding=20,
        border_radius=12,
        content=ft.Column([
            ft.Text("Carrito", size=18, weight=ft.FontWeight.BOLD),
            lista_carrito
        ])
    )

    # ---------------- PAGO ----------------
    payment = ft.Container(
        width=320,
        bgcolor="white",
        padding=20,
        border_radius=12,
        content=ft.Column([
            ft.Text("Pago", size=18, weight=ft.FontWeight.BOLD),
            ft.TextField(label="Cliente"),
            ft.Divider(),
            ft.Row([ft.Text("Subtotal"), texto_subtotal], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([ft.Text("IVA"), texto_iva], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([ft.Text("Total"), texto_total], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ])
    )

    # ---------------- UI FINAL ----------------
    content = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column([
            ft.Text("Gestión de Ventas", size=28, weight=ft.FontWeight.BOLD),
            ft.TextField(hint_text="Buscar productos..."),
            products,
            ft.Row([cart, payment], spacing=20)
        ])
    )

    page.add(ft.Row([sidebar, ft.VerticalDivider(), content], expand=True))