import flet as ft
from database.inventario_controller import (
    obtener_productos_inventario,
    actualizar_stock,
    actualizar_stock_minimo,
    obtener_productos_bajo_stock
)


class InventarioView(ft.Row):

    def __init__(self, pg):

        super().__init__()

        self.pg = pg
        self.expand = True
        self.producto_editando_id = None
        self.tipo_movimiento = None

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
        self.productos_bd = obtener_productos_inventario()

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
                    self.menu_item(ft.Icons.INVENTORY_2,   "Productos", "/productos"),
                    self.menu_item(ft.Icons.PEOPLE,        "Clientes",  "/clientes"),
                    self.menu_item(ft.Icons.WAREHOUSE,     "Inventario", "/inventarios", activo=True),
                    self.menu_item(ft.Icons.BAR_CHART,     "Reportes",  "/reportes"),
                    self.menu_item(ft.Icons.PERSON,        "Usuarios",  "/usuarios"),
                    self.menu_item(ft.Icons.POINT_OF_SALE, "Caja",      "/caja"),
                ],
            ),
        )

        # =========================
        # TOPBAR
        # =========================
        topbar = ft.Container(
            bgcolor=self.WHITE,
            padding=15,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("Gestión de Inventario", size=18, weight=ft.FontWeight.BOLD, color=TEXT),
                    ft.Row(controls=[
                        ft.Icon(ft.Icons.ACCOUNT_CIRCLE, color="gray"),
                        ft.Column(spacing=0, controls=[
                            ft.Text("Admin", size=12, weight=ft.FontWeight.BOLD),
                            ft.Text("(Administrador)", size=10, color="gray"),
                        ]),
                        ft.Icon(ft.Icons.SETTINGS, color="gray"),
                    ])
                ]
            )
        )

        # =========================
        # BOTONES DE ACCIÓN RÁPIDA
        # =========================
        botones_accion = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.ElevatedButton(
                    "📊 Productos Bajo Stock",
                    bgcolor="orange",
                    color="white",
                    height=40,
                    on_click=self.mostrar_productos_bajo_stock,
                ),
                ft.ElevatedButton(
                    "+ Movimiento de Stock",
                    bgcolor=self.PRIMARY,
                    color="white",
                    height=40,
                    on_click=self.abrir_dialogo_movimiento,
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
                    ft.DataColumn(ft.Text("Producto", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Stock Actual", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Stock Mínimo", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Estado", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Acciones", color="white", weight=ft.FontWeight.BOLD)),
                ],
                rows=self.cargar_filas_inventario(self.productos_bd),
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
                    botones_accion,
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
    # CARGAR FILAS INVENTARIO
    # =========================
    def cargar_filas_inventario(self, productos):
        filas = []
        
        if productos:
            for producto in productos:
                filas.append(self.fila_inventario(producto))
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
    # FILA INVENTARIO
    # =========================
    def fila_inventario(self, producto):
        
        # Determinar color del stock
        if producto['stock'] <= 0:
            stock_color = "red"
            estado_texto = "Agotado"
            estado_color = "red"
            estado_icono = ft.Icons.CANCEL
        elif producto['stock'] <= producto['stock_minimo']:
            stock_color = "orange"
            estado_texto = "Bajo Stock"
            estado_color = "orange"
            estado_icono = ft.Icons.WARNING
        else:
            stock_color = "green"
            estado_texto = "OK"
            estado_color = "green"
            estado_icono = ft.Icons.CHECK_CIRCLE
        
        # Crear badge de estado (sin padding.all)
        estado_badge = ft.Container(
            content=ft.Row(
                spacing=5,
                controls=[
                    ft.Icon(estado_icono, size=16, color=estado_color),
                    ft.Text(estado_texto, size=12, color=estado_color, weight=ft.FontWeight.BOLD),
                ]
            ),
            bgcolor=estado_color + "20" if estado_color != "green" else None,
            border_radius=15,
            padding=5,  # Usar número entero directamente
        )
        
        return ft.DataRow(
            cells=[
                ft.DataCell(ft.Text(producto['nombre'], weight=ft.FontWeight.NORMAL)),
                ft.DataCell(ft.Text(str(producto['stock']), color=stock_color, weight=ft.FontWeight.BOLD)),
                ft.DataCell(ft.Text(str(producto['stock_minimo']))),
                ft.DataCell(estado_badge),
                ft.DataCell(
                    ft.Row(
                        spacing=5,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.ADD_CIRCLE,
                                icon_color="green",
                                tooltip="Agregar Stock",
                                on_click=lambda e, id=producto['id']: self.abrir_dialogo_movimiento_producto(id, "agregar"),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.REMOVE_CIRCLE,
                                icon_color="red",
                                tooltip="Quitar Stock",
                                on_click=lambda e, id=producto['id']: self.abrir_dialogo_movimiento_producto(id, "quitar"),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.SETTINGS,
                                icon_color=self.PRIMARY,
                                tooltip="Configurar Stock Mínimo",
                                on_click=lambda e, id=producto['id'], min=producto['stock_minimo']: self.abrir_dialogo_configurar_minimo(id, min),
                            ),
                        ]
                    )
                ),
            ]
        )

    # =========================
    # DIALOGO MOVIMIENTO DE STOCK (GENERAL)
    # =========================
    def abrir_dialogo_movimiento(self, e):
        self.producto_editando_id = None
        
        # Cargar lista de productos para selector
        productos = obtener_productos_inventario()
        
        self.producto_selector = ft.Dropdown(
            label="Seleccionar Producto",
            width=350,
            options=[ft.dropdown.Option(str(p['id']), p['nombre']) for p in productos]
        )
        
        self.campo_cantidad = ft.TextField(
            label="Cantidad", 
            width=350, 
            keyboard_type=ft.KeyboardType.NUMBER
        )
        
        self.tipo_selector = ft.Dropdown(
            label="Tipo de Movimiento",
            width=350,
            value="agregar",
            options=[
                ft.dropdown.Option("agregar", "➕ Agregar Stock"),
                ft.dropdown.Option("quitar", "➖ Quitar Stock"),
            ]
        )
        
        self.mensaje_error = ft.Text("", color="red", size=12)
        
        self.dialogo_activo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Movimiento de Stock"),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[
                    self.producto_selector,
                    self.tipo_selector,
                    self.campo_cantidad,
                    self.mensaje_error,
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo()),
                ft.ElevatedButton(
                    "Procesar",
                    bgcolor=self.PRIMARY,
                    color="white",
                    on_click=self.procesar_movimiento_general,
                ),
            ],
        )
        
        self.pg.overlay.append(self.dialogo_activo)
        self.dialogo_activo.open = True
        self.pg.update()
    
    def procesar_movimiento_general(self, e):
        try:
            if not self.producto_selector.value:
                self.mensaje_error.value = "Seleccione un producto"
                self.pg.update()
                return
            
            producto_id = int(self.producto_selector.value)
            tipo = self.tipo_selector.value
            cantidad = int(self.campo_cantidad.value)
            
            if cantidad <= 0:
                self.mensaje_error.value = "La cantidad debe ser mayor a 0"
                self.pg.update()
                return
            
            # Buscar producto actual
            producto_actual = None
            for p in self.productos_bd:
                if p['id'] == producto_id:
                    producto_actual = p
                    break
            
            if producto_actual:
                if tipo == "agregar":
                    nuevo_stock = producto_actual['stock'] + cantidad
                else:
                    nuevo_stock = producto_actual['stock'] - cantidad
                    if nuevo_stock < 0:
                        self.mensaje_error.value = "No se puede quitar más stock del disponible"
                        self.pg.update()
                        return
                
                exito = actualizar_stock(producto_id, nuevo_stock)
                
                if exito:
                    # Recargar datos
                    self.productos_bd = obtener_productos_inventario()
                    self.tabla_control.content.rows = self.cargar_filas_inventario(self.productos_bd)
                    self.cerrar_dialogo()
                    self.pg.update()
                    
                    # Mostrar mensaje de éxito
                    self.pg.snack_bar = ft.SnackBar(
                        content=ft.Text(f"Stock actualizado: {nuevo_stock} unidades"),
                        bgcolor="green",
                    )
                    self.pg.snack_bar.open = True
                    self.pg.update()
                else:
                    self.mensaje_error.value = "Error al actualizar el stock"
                    self.pg.update()
                    
        except ValueError:
            self.mensaje_error.value = "Ingrese una cantidad válida"
            self.pg.update()

    # =========================
    # DIALOGO MOVIMIENTO DE STOCK (POR PRODUCTO)
    # =========================
    def abrir_dialogo_movimiento_producto(self, producto_id, tipo):
        self.producto_editando_id = producto_id
        self.tipo_movimiento = tipo
        
        # Buscar producto
        producto = None
        for p in self.productos_bd:
            if p['id'] == producto_id:
                producto = p
                break
        
        self.campo_cantidad = ft.TextField(
            label="Cantidad", 
            width=350, 
            keyboard_type=ft.KeyboardType.NUMBER,
            hint_text=f"Stock actual: {producto['stock']}" if producto else ""
        )
        
        self.mensaje_error = ft.Text("", color="red", size=12)
        
        titulo = f"{'Agregar' if tipo == 'agregar' else 'Quitar'} Stock - {producto['nombre'] if producto else ''}"
        
        self.dialogo_activo = ft.AlertDialog(
            modal=True,
            title=ft.Text(titulo),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[
                    self.campo_cantidad,
                    self.mensaje_error,
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo()),
                ft.ElevatedButton(
                    "Procesar",
                    bgcolor=self.PRIMARY,
                    color="white",
                    on_click=self.procesar_movimiento_producto,
                ),
            ],
        )
        
        self.pg.overlay.append(self.dialogo_activo)
        self.dialogo_activo.open = True
        self.pg.update()
    
    def procesar_movimiento_producto(self, e):
        try:
            cantidad = int(self.campo_cantidad.value)
            
            if cantidad <= 0:
                self.mensaje_error.value = "La cantidad debe ser mayor a 0"
                self.pg.update()
                return
            
            # Buscar producto actual
            producto_actual = None
            for p in self.productos_bd:
                if p['id'] == self.producto_editando_id:
                    producto_actual = p
                    break
            
            if producto_actual:
                if self.tipo_movimiento == "agregar":
                    nuevo_stock = producto_actual['stock'] + cantidad
                else:
                    nuevo_stock = producto_actual['stock'] - cantidad
                    if nuevo_stock < 0:
                        self.mensaje_error.value = "No se puede quitar más stock del disponible"
                        self.pg.update()
                        return
                
                exito = actualizar_stock(self.producto_editando_id, nuevo_stock)
                
                if exito:
                    # Recargar datos
                    self.productos_bd = obtener_productos_inventario()
                    self.tabla_control.content.rows = self.cargar_filas_inventario(self.productos_bd)
                    self.cerrar_dialogo()
                    self.pg.update()
                    
                    # Mostrar mensaje de éxito
                    self.pg.snack_bar = ft.SnackBar(
                        content=ft.Text(f"Stock actualizado: {nuevo_stock} unidades"),
                        bgcolor="green",
                    )
                    self.pg.snack_bar.open = True
                    self.pg.update()
                else:
                    self.mensaje_error.value = "Error al actualizar el stock"
                    self.pg.update()
                    
        except ValueError:
            self.mensaje_error.value = "Ingrese una cantidad válida"
            self.pg.update()
    
    # =========================
    # DIALOGO CONFIGURAR STOCK MÍNIMO
    # =========================
    def abrir_dialogo_configurar_minimo(self, producto_id, stock_minimo_actual):
        
        self.producto_editando_id = producto_id
        self.campo_stock_minimo = ft.TextField(
            label="Stock Mínimo", 
            value=str(stock_minimo_actual),
            width=350, 
            keyboard_type=ft.KeyboardType.NUMBER
        )
        self.mensaje_error = ft.Text("", color="red", size=12)
        
        self.dialogo_activo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Configurar Stock Mínimo"),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[
                    self.campo_stock_minimo,
                    self.mensaje_error,
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo()),
                ft.ElevatedButton(
                    "Guardar",
                    bgcolor=self.PRIMARY,
                    color="white",
                    on_click=self.guardar_stock_minimo,
                ),
            ],
        )
        
        self.pg.overlay.append(self.dialogo_activo)
        self.dialogo_activo.open = True
        self.pg.update()
    
    def guardar_stock_minimo(self, e):
        try:
            nuevo_minimo = int(self.campo_stock_minimo.value)
            
            if nuevo_minimo < 0:
                self.mensaje_error.value = "El stock mínimo no puede ser negativo"
                self.pg.update()
                return
            
            exito = actualizar_stock_minimo(self.producto_editando_id, nuevo_minimo)
            
            if exito:
                # Recargar datos
                self.productos_bd = obtener_productos_inventario()
                self.tabla_control.content.rows = self.cargar_filas_inventario(self.productos_bd)
                self.cerrar_dialogo()
                self.pg.update()
                
                self.pg.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Stock mínimo actualizado a {nuevo_minimo}"),
                    bgcolor="green",
                )
                self.pg.snack_bar.open = True
                self.pg.update()
            else:
                self.mensaje_error.value = "Error al actualizar"
                self.pg.update()
                
        except ValueError:
            self.mensaje_error.value = "Ingrese un número válido"
            self.pg.update()
    
    # =========================
    # MOSTRAR PRODUCTOS BAJO STOCK
    # =========================
    def mostrar_productos_bajo_stock(self, e):
        productos_bajo = obtener_productos_bajo_stock()
        
        if not productos_bajo:
            contenido = ft.Text("No hay productos con stock bajo", size=14)
        else:
            # Crear lista de productos
            lista_productos = ft.Column(spacing=10)
            for p in productos_bajo:
                lista_productos.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Text(p['nombre'], expand=True, weight=ft.FontWeight.BOLD),
                            ft.Text(f"Stock: {p['stock']}", color="orange"),
                            ft.Text(f"Mínimo: {p['stock_minimo']}", color="red"),
                        ]),
                        padding=10,
                        bgcolor="#fff3e0",
                        border_radius=5,
                    )
                )
            contenido = lista_productos
        
        dialogo = ft.AlertDialog(
            title=ft.Text("⚠️ Productos con Stock Bajo", color="orange"),
            content=ft.Container(content=contenido, width=400, height=300),
            actions=[
                ft.TextButton("Cerrar", on_click=lambda e: self.cerrar_dialogo_generico(dialogo)),
            ],
        )
        
        self.pg.overlay.append(dialogo)
        dialogo.open = True
        self.pg.update()
    
    # =========================
    # CERRAR DIALOGOS
    # =========================
    def cerrar_dialogo(self):
        self.dialogo_activo.open = False
        self.pg.update()
    
    def cerrar_dialogo_generico(self, dialogo):
        dialogo.open = False
        self.pg.update()


def inventario_view(pg):
    return InventarioView(pg)