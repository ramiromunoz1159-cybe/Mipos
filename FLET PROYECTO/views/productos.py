import flet as ft
from database.productos_controller import (
    obtener_productos, 
    agregar_producto,
    actualizar_producto,
    eliminar_producto,
    buscar_productos
)


class ProductosView(ft.Row):

    def __init__(self, pg):

        super().__init__()

        self.pg = pg
        self.expand = True
        self.producto_editando_id = None

        # =========================
        # COLORES
        # =========================
        self.PRIMARY = "#1e3a8a"
        SIDEBAR_BG   = "#0f172a"
        BG           = "#f3f4f6"
        self.WHITE   = "#ffffff"
        TEXT         = "#1f2937"

        self.pg.bgcolor = BG
        self.pg.padding = 0
        self.pg.window.maximized = True

        # =========================
        # CARGAR PRODUCTOS DESDE BD
        # =========================
        self.productos_bd = obtener_productos()

        # =========================
        # SIDEBAR
        # =========================
        sidebar = ft.Container(
            width=220,
            bgcolor=SIDEBAR_BG,
            padding=20,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Text("MiPOS", size=28, weight=ft.FontWeight.BOLD, color="white"),
                    ft.Divider(color="white24"),
                    self.menu_item(ft.Icons.HOME,          "Inicio",    "/inicio"),
                    self.menu_item(ft.Icons.POINT_OF_SALE, "Ventas",    "/ventas"),
                    self.menu_item(ft.Icons.INVENTORY_2,   "Productos", "/productos", activo=True),
                    self.menu_item(ft.Icons.PEOPLE,        "Clientes",  "/clientes"),
                    self.menu_item(ft.Icons.WAREHOUSE,     "Inventario", "/inventarios"),
                    self.menu_item(ft.Icons.BAR_CHART,     "Reportes",  "/reportes"),
                    self.menu_item(ft.Icons.PERSON,        "Usuarios",  "/usuarios"),
                    self.menu_item(ft.Icons.POINT_OF_SALE, "Caja",      "/caja"),
                ],
            ),
        )

        # =========================
        # TOPBAR
        # =========================
        nombre = "Admin"
        rol = "Administrador"
        
        if hasattr(self.pg, "usuario_activo") and self.pg.usuario_activo:
            nombre = self.pg.usuario_activo.get("nombre", "Admin")
            rol = self.pg.usuario_activo.get("rol", "Administrador")
        
        topbar = ft.Container(
            bgcolor=self.WHITE,
            padding=15,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("Gestión de Productos", size=18, weight=ft.FontWeight.BOLD, color=TEXT),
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
        # BUSCADOR
        # =========================
        self.buscador_textfield = ft.TextField(
            hint_text="Buscar producto por código o nombre...",
            prefix_icon=ft.Icons.SEARCH,
            height=40,
            filled=True,
            bgcolor=self.WHITE,
            border_color="transparent",
            on_change=self.buscar_productos,
        )

        buscador = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Container(width=300, content=self.buscador_textfield),
                ft.ElevatedButton(
                    "+ Nuevo Producto",
                    bgcolor=self.PRIMARY,
                    color="white",
                    height=40,
                    on_click=self.abrir_dialogo_nuevo_producto,
                ),
            ]
        )

        # =========================
        # TABLA
        # =========================
        self.tabla_control = ft.Container(
            bgcolor=self.WHITE,
            border_radius=10,
            padding=10,
            content=ft.DataTable(
                heading_row_color=self.PRIMARY,
                columns=[
                    ft.DataColumn(ft.Text("Código",   color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Nombre",   color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Precio",   color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Stock",    color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Acciones", color="white", weight=ft.FontWeight.BOLD)),
                ],
                rows=self.cargar_filas_productos(self.productos_bd),
            )
        )

        # =========================
        # CONTENIDO
        # =========================
        contenido = ft.Container(
            expand=True,
            padding=20,
            content=ft.Column(
                scroll=ft.ScrollMode.AUTO,
                controls=[
                    topbar,
                    ft.Container(height=10),
                    buscador,
                    ft.Container(height=20),
                    self.tabla_control,
                    ft.Container(height=20),
                ]
            )
        )

        # =========================
        # LAYOUT
        # =========================
        self.controls = [sidebar, contenido]

    # =========================
    # ITEM MENU
    # =========================
    def menu_item(self, icono, texto, ruta, activo=False):

        def on_click(e, r=ruta):
            if r:
                self.pg.cambiar_vista(r)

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

    # =========================
    # CARGAR FILAS PRODUCTOS
    # =========================
    def cargar_filas_productos(self, productos):
        filas = []
        
        if productos:
            for producto in productos:
                filas.append(self.fila_producto(producto))
        else:
            filas.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text("No hay productos registrados", color="gray")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
            ]))
        
        return filas

    # =========================
    # FILA PRODUCTO
    # =========================
    def fila_producto(self, producto):

        stock_int = int(producto['stock'])
        color_stock = "red" if stock_int <= 5 else "black"

        return ft.DataRow(
            cells=[
                ft.DataCell(ft.Text(producto['codigo'])),
                ft.DataCell(ft.Text(producto['nombre'])),
                ft.DataCell(ft.Text(f"${producto['precio']:,.0f}")),
                ft.DataCell(ft.Text(str(producto['stock']), color=color_stock, weight=ft.FontWeight.BOLD)),
                ft.DataCell(
                    ft.Row(
                        spacing=5,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.EDIT,
                                icon_color=self.PRIMARY,
                                tooltip="Editar",
                                on_click=lambda e, id=producto['id']: self.abrir_dialogo_editar_producto(id),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color="red",
                                tooltip="Eliminar",
                                on_click=lambda e, id=producto['id']: self.confirmar_eliminar_producto(id),
                            ),
                        ]
                    )
                ),
            ]
        )

    # =========================
    # BUSCAR PRODUCTOS
    # =========================
    def buscar_productos(self, e):
        termino = self.buscador_textfield.value.strip()
        
        if termino:
            resultados = buscar_productos(termino)
        else:
            resultados = obtener_productos()
        
        self.tabla_control.content.rows = self.cargar_filas_productos(resultados)
        self.pg.update()

    # =========================
    # DIALOGO NUEVO PRODUCTO
    # =========================
    def abrir_dialogo_nuevo_producto(self, e):
        self.producto_editando_id = None
        self.abrir_formulario_producto("Nuevo Producto")

    # =========================
    # DIALOGO EDITAR PRODUCTO
    # =========================
    def abrir_dialogo_editar_producto(self, id_producto):
        self.producto_editando_id = id_producto
        
        # Buscar el producto
        producto = None
        for p in self.productos_bd:
            if p["id"] == id_producto:
                producto = p
                break
        
        if producto:
            self.abrir_formulario_producto(
                "Editar Producto",
                producto["codigo"],
                producto["nombre"],
                producto["precio"],
                producto["stock"]
            )

    # =========================
    # FORMULARIO PRODUCTO
    # =========================
    def abrir_formulario_producto(self, titulo, codigo="", nombre="", precio="", stock=""):
        
        self.campo_codigo = ft.TextField(label="Código", value=codigo, width=350)
        self.campo_nombre = ft.TextField(label="Nombre", value=nombre, width=350)
        self.campo_precio = ft.TextField(label="Precio", value=str(precio) if precio else "", width=350, keyboard_type=ft.KeyboardType.NUMBER)
        self.campo_stock = ft.TextField(label="Stock", value=str(stock) if stock else "", width=350, keyboard_type=ft.KeyboardType.NUMBER)
        self.mensaje_error = ft.Text("", color="red", size=12)
        
        self.dialogo_activo = ft.AlertDialog(
            modal=True,
            title=ft.Text(titulo),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[
                    self.campo_codigo,
                    self.campo_nombre,
                    self.campo_precio,
                    self.campo_stock,
                    self.mensaje_error,
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo()),
                ft.ElevatedButton(
                    "Guardar",
                    bgcolor=self.PRIMARY,
                    color="white",
                    on_click=self.guardar_producto,
                ),
            ],
        )
        
        self.pg.overlay.append(self.dialogo_activo)
        self.dialogo_activo.open = True
        self.pg.update()

    # =========================
    # CERRAR DIALOGO
    # =========================
    def cerrar_dialogo(self):
        self.dialogo_activo.open = False
        self.pg.update()

    # =========================
    # GUARDAR PRODUCTO
    # =========================
    def guardar_producto(self, e):
        
        codigo = self.campo_codigo.value.strip()
        nombre = self.campo_nombre.value.strip()
        precio = self.campo_precio.value.strip()
        stock = self.campo_stock.value.strip()
        
        if not codigo or not nombre or not precio or not stock:
            self.mensaje_error.value = "Todos los campos son obligatorios."
            self.pg.update()
            return
        
        try:
            precio_f = float(precio)
            stock_i = int(stock)
        except ValueError:
            self.mensaje_error.value = "Precio y stock deben ser numéricos."
            self.pg.update()
            return
        
        exito = False
        
        if self.producto_editando_id is None:
            exito = agregar_producto(codigo, nombre, precio_f, stock_i)
            if exito:
                self.productos_bd = obtener_productos()
                self.tabla_control.content.rows = self.cargar_filas_productos(self.productos_bd)
                self.buscador_textfield.value = ""
        else:
            exito = actualizar_producto(self.producto_editando_id, codigo, nombre, precio_f, stock_i)
            if exito:
                self.productos_bd = obtener_productos()
                self.tabla_control.content.rows = self.cargar_filas_productos(self.productos_bd)
                self.buscador_textfield.value = ""
        
        if not exito:
            self.mensaje_error.value = "Error al guardar. El código podría estar duplicado."
            self.pg.update()
            return
        
        self.cerrar_dialogo()
        self.pg.update()

    # =========================
    # CONFIRMAR ELIMINAR PRODUCTO
    # =========================
    def confirmar_eliminar_producto(self, id_producto):
        
        producto_nombre = ""
        for p in self.productos_bd:
            if p["id"] == id_producto:
                producto_nombre = p["nombre"]
                break
        
        dialogo_confirmacion = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar Eliminación"),
            content=ft.Text(f"¿Estás seguro de eliminar el producto '{producto_nombre}'?\nEsta acción no se puede deshacer."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo_confirmacion(dialogo_confirmacion)),
                ft.ElevatedButton(
                    "Eliminar",
                    bgcolor="red",
                    color="white",
                    on_click=lambda e, id=id_producto: self.eliminar_producto(id, dialogo_confirmacion),
                ),
            ],
        )
        
        self.pg.overlay.append(dialogo_confirmacion)
        dialogo_confirmacion.open = True
        self.pg.update()
    
    def cerrar_dialogo_confirmacion(self, dialogo):
        dialogo.open = False
        self.pg.update()
    
    def eliminar_producto(self, id_producto, dialogo_confirmacion):
        
        exito = eliminar_producto(id_producto)
        
        if exito:
            self.productos_bd = obtener_productos()
            self.tabla_control.content.rows = self.cargar_filas_productos(self.productos_bd)
            self.buscador_textfield.value = ""
            
            self.pg.snack_bar = ft.SnackBar(
                content=ft.Text("Producto eliminado correctamente"),
                bgcolor="green",
            )
            self.pg.snack_bar.open = True
        else:
            self.pg.snack_bar = ft.SnackBar(
                content=ft.Text("Error al eliminar el producto"),
                bgcolor="red",
            )
            self.pg.snack_bar.open = True
        
        dialogo_confirmacion.open = False
        self.pg.update()


def productos_view(pg):
    return ProductosView(pg)