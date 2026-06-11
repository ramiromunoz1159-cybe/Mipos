import flet as ft
from database.clientes_controller import (
    obtener_clientes, 
    agregar_cliente, 
    actualizar_cliente, 
    eliminar_cliente,
    buscar_clientes
)


class ClientesView(ft.Row):

    def __init__(self, pg):

        super().__init__()

        self.pg = pg
        self.expand = True
        self.cliente_editando_id = None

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
        # CARGAR CLIENTES DESDE BD
        # =========================
        self.clientes_bd = obtener_clientes()

        # =========================
        # SIDEBAR (COMPLETO)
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
                    self.menu_item(ft.Icons.PEOPLE,        "Clientes",  "/clientes", activo=True),
                    self.menu_item(ft.Icons.WAREHOUSE,     "Inventarios", "/inventarios"),
                    self.menu_item(ft.Icons.BAR_CHART,     "Reportes",  "/reportes"),  # ← AGREGADO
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
                    ft.Text("Gestión de Clientes", size=18, weight=ft.FontWeight.BOLD, color=TEXT),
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
            hint_text="Buscar cliente por nombre o documento...",
            prefix_icon=ft.Icons.SEARCH,
            height=40,
            filled=True,
            bgcolor=self.WHITE,
            border_color="transparent",
            on_change=self.buscar_clientes,
        )

        buscador = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Container(width=300, content=self.buscador_textfield),
                ft.ElevatedButton(
                    "+ Nuevo Cliente",
                    bgcolor=self.PRIMARY,
                    color="white",
                    height=40,
                    on_click=self.abrir_dialogo_nuevo_cliente,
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
                    ft.DataColumn(ft.Text("Nombre",   color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Documento", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Teléfono", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Email",    color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Acciones", color="white", weight=ft.FontWeight.BOLD)),
                ],
                rows=self.cargar_filas_clientes(self.clientes_bd),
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
    # CARGAR FILAS CLIENTES
    # =========================
    def cargar_filas_clientes(self, clientes):
        filas = []
        
        if clientes:
            for cliente in clientes:
                filas.append(self.fila_cliente(
                    cliente["nombre"],
                    cliente["documento"],
                    cliente["telefono"],
                    cliente["email"],
                    cliente["id"],
                ))
        else:
            filas.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text("No hay clientes registrados", color="gray")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
            ]))
        
        return filas

    # =========================
    # FILA CLIENTE
    # =========================
    def fila_cliente(self, nombre, documento, telefono, email, id_cliente):
        
        return ft.DataRow(
            cells=[
                ft.DataCell(ft.Text(nombre, weight=ft.FontWeight.NORMAL)),
                ft.DataCell(ft.Text(documento)),
                ft.DataCell(ft.Text(telefono if telefono else "-")),
                ft.DataCell(ft.Text(email if email else "-")),
                ft.DataCell(
                    ft.Row(
                        spacing=5,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.EDIT,
                                icon_color=self.PRIMARY,
                                tooltip="Editar",
                                on_click=lambda e, id=id_cliente: self.abrir_dialogo_editar_cliente(id),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color="red",
                                tooltip="Eliminar",
                                on_click=lambda e, id=id_cliente: self.confirmar_eliminar_cliente(id),
                            ),
                        ]
                    )
                ),
            ]
        )

    # =========================
    # BUSCAR CLIENTES
    # =========================
    def buscar_clientes(self, e):
        termino = self.buscador_textfield.value.strip()
        
        if termino:
            resultados = buscar_clientes(termino)
        else:
            resultados = obtener_clientes()
        
        self.tabla_control.content.rows = self.cargar_filas_clientes(resultados)
        self.pg.update()

    # =========================
    # DIALOGO NUEVO CLIENTE
    # =========================
    def abrir_dialogo_nuevo_cliente(self, e):
        self.cliente_editando_id = None
        self.abrir_formulario_cliente("Nuevo Cliente")

    # =========================
    # DIALOGO EDITAR CLIENTE
    # =========================
    def abrir_dialogo_editar_cliente(self, id_cliente):
        self.cliente_editando_id = id_cliente
        
        cliente = None
        for c in self.clientes_bd:
            if c["id"] == id_cliente:
                cliente = c
                break
        
        if cliente:
            self.abrir_formulario_cliente(
                "Editar Cliente", 
                cliente["nombre"], 
                cliente["documento"],
                cliente["telefono"],
                cliente["email"],
                cliente.get("direccion", "")
            )

    # =========================
    # FORMULARIO CLIENTE
    # =========================
    def abrir_formulario_cliente(self, titulo, nombre="", documento="", telefono="", email="", direccion=""):
        
        self.campo_nombre = ft.TextField(label="Nombre", value=nombre, width=350)
        self.campo_documento = ft.TextField(label="Documento (DNI/RUC)", value=documento, width=350)
        self.campo_telefono = ft.TextField(label="Teléfono", value=telefono, width=350)
        self.campo_email = ft.TextField(label="Email", value=email, width=350)
        self.campo_direccion = ft.TextField(label="Dirección", value=direccion, width=350, multiline=True, max_lines=3)
        self.mensaje_error = ft.Text("", color="red", size=12)
        
        self.dialogo_activo = ft.AlertDialog(
            modal=True,
            title=ft.Text(titulo),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[
                    self.campo_nombre,
                    self.campo_documento,
                    self.campo_telefono,
                    self.campo_email,
                    self.campo_direccion,
                    self.mensaje_error,
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo()),
                ft.ElevatedButton(
                    "Guardar",
                    bgcolor=self.PRIMARY,
                    color="white",
                    on_click=self.guardar_cliente,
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
    # GUARDAR CLIENTE
    # =========================
    def guardar_cliente(self, e):
        
        nombre = self.campo_nombre.value.strip()
        documento = self.campo_documento.value.strip()
        telefono = self.campo_telefono.value.strip()
        email = self.campo_email.value.strip()
        direccion = self.campo_direccion.value.strip()
        
        if not nombre or not documento:
            self.mensaje_error.value = "Nombre y documento son obligatorios."
            self.pg.update()
            return
        
        if email and "@" not in email:
            self.mensaje_error.value = "Email inválido."
            self.pg.update()
            return
        
        exito = False
        
        if self.cliente_editando_id is None:
            exito = agregar_cliente(nombre, documento, telefono, email, direccion)
            if exito:
                self.clientes_bd = obtener_clientes()
                self.tabla_control.content.rows = self.cargar_filas_clientes(self.clientes_bd)
                self.buscador_textfield.value = ""
        else:
            exito = actualizar_cliente(self.cliente_editando_id, nombre, documento, telefono, email, direccion)
            if exito:
                self.clientes_bd = obtener_clientes()
                self.tabla_control.content.rows = self.cargar_filas_clientes(self.clientes_bd)
                self.buscador_textfield.value = ""
        
        if not exito:
            self.mensaje_error.value = "Error al guardar. El documento podría estar duplicado."
            self.pg.update()
            return
        
        self.cerrar_dialogo()
        self.pg.update()

    # =========================
    # CONFIRMAR ELIMINAR CLIENTE
    # =========================
    def confirmar_eliminar_cliente(self, id_cliente):
        
        cliente_nombre = ""
        for c in self.clientes_bd:
            if c["id"] == id_cliente:
                cliente_nombre = c["nombre"]
                break
        
        dialogo_confirmacion = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar Eliminación"),
            content=ft.Text(f"¿Estás seguro de eliminar al cliente '{cliente_nombre}'?\nEsta acción no se puede deshacer."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.cerrar_dialogo_confirmacion(dialogo_confirmacion)),
                ft.ElevatedButton(
                    "Eliminar",
                    bgcolor="red",
                    color="white",
                    on_click=lambda e, id=id_cliente: self.eliminar_cliente(id, dialogo_confirmacion),
                ),
            ],
        )
        
        self.pg.overlay.append(dialogo_confirmacion)
        dialogo_confirmacion.open = True
        self.pg.update()
    
    def cerrar_dialogo_confirmacion(self, dialogo):
        dialogo.open = False
        self.pg.update()
    
    def eliminar_cliente(self, id_cliente, dialogo_confirmacion):
        
        exito = eliminar_cliente(id_cliente)
        
        if exito:
            self.clientes_bd = obtener_clientes()
            self.tabla_control.content.rows = self.cargar_filas_clientes(self.clientes_bd)
            self.buscador_textfield.value = ""
            
            self.pg.snack_bar = ft.SnackBar(
                content=ft.Text("Cliente eliminado correctamente"),
                bgcolor="green",
            )
            self.pg.snack_bar.open = True
        else:
            self.pg.snack_bar = ft.SnackBar(
                content=ft.Text("Error al eliminar el cliente"),
                bgcolor="red",
            )
            self.pg.snack_bar.open = True
        
        dialogo_confirmacion.open = False
        self.pg.update()


def clientes_view(pg):
    return ClientesView(pg)