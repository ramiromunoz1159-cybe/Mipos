import flet as ft
from database.usuarios_controller import (
    obtener_usuarios,
    agregar_usuario,
    actualizar_usuario,
    eliminar_usuario,
    buscar_usuarios
)


def usuarios_view(page: ft.Page):
    """Vista de gestión de usuarios - Conectada a base de datos"""
    
    print("🔵 Iniciando usuarios_view...")
    
    # Limpiar la página
    page.clean()
    
    # Configurar la página
    page.title = "MiPOS - Usuarios"
    page.bgcolor = "#f3f4f6"
    page.padding = 0
    page.window.maximized = True
    
    # Variables de estado
    usuarios_bd = []
    usuario_editando_id = None
    tabla_container = ft.Container()  # Contenedor para la tabla
    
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
                menu_item(ft.Icons.PERSON, "Usuarios", "/usuarios", activo=True),
                menu_item(ft.Icons.POINT_OF_SALE, "Caja", "/caja"),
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
                ft.Text("Gestión de Usuarios", size=18, weight=ft.FontWeight.BOLD, color="#1f2937"),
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
    # FUNCIONES
    # =========================
    def chip_estado(estado):
        color = "#22c55e" if estado == "Activo" else "#ef4444"
        return ft.Container(
            content=ft.Text(estado, color="white", size=11, weight=ft.FontWeight.BOLD),
            bgcolor=color,
            border_radius=15,
            padding=10,
        )
    
    def cargar_usuarios():
        nonlocal usuarios_bd
        try:
            usuarios_bd = obtener_usuarios()
            print(f"✅ Usuarios cargados: {len(usuarios_bd)}")
            return usuarios_bd
        except Exception as e:
            print(f"❌ Error al cargar usuarios: {e}")
            return []
    
    def construir_tabla():
        usuarios = cargar_usuarios()
        
        # Crear la tabla
        tabla = ft.DataTable(
            heading_row_color="#1e3a8a",
            heading_row_height=45,
            columns=[
                ft.DataColumn(ft.Text("Nombre", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Usuario", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Rol", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Estado", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Acciones", color="white", weight=ft.FontWeight.BOLD, size=12)),
            ],
            rows=[],
        )
        
        filas = []
        for u in usuarios:
            filas.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(u.get("nombre", ""), size=13)),
                    ft.DataCell(ft.Text(u.get("usuario", ""), size=13)),
                    ft.DataCell(ft.Text(u.get("rol", ""), size=13)),
                    ft.DataCell(chip_estado(u.get("estado", "Activo"))),
                    ft.DataCell(
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.EDIT,
                                    icon_color="#1e3a8a",
                                    icon_size=18,
                                    tooltip="Editar",
                                    on_click=lambda e, id=u.get("id"): abrir_dialogo_editar(id),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE,
                                    icon_color="red",
                                    icon_size=18,
                                    tooltip="Eliminar",
                                    on_click=lambda e, id=u.get("id"): confirmar_eliminar(id),
                                ),
                            ]
                        )
                    ),
                ])
            )
        
        if not filas:
            filas.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text("No hay usuarios registrados", color="gray")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
            ]))
        
        tabla.rows = filas
        
        # Actualizar el contenedor
        tabla_container.content = ft.Container(
            bgcolor="white",
            border_radius=10,
            padding=10,
            content=tabla,
        )
        page.update()
    
    def buscar_usuarios_evento(e):
        termino = buscador.value.strip()
        if termino:
            resultados = buscar_usuarios(termino)
        else:
            resultados = obtener_usuarios()
        
        tabla = ft.DataTable(
            heading_row_color="#1e3a8a",
            heading_row_height=45,
            columns=[
                ft.DataColumn(ft.Text("Nombre", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Usuario", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Rol", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Estado", color="white", weight=ft.FontWeight.BOLD, size=12)),
                ft.DataColumn(ft.Text("Acciones", color="white", weight=ft.FontWeight.BOLD, size=12)),
            ],
            rows=[],
        )
        
        filas = []
        for u in resultados:
            filas.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(u.get("nombre", ""), size=13)),
                    ft.DataCell(ft.Text(u.get("usuario", ""), size=13)),
                    ft.DataCell(ft.Text(u.get("rol", ""), size=13)),
                    ft.DataCell(chip_estado(u.get("estado", "Activo"))),
                    ft.DataCell(
                        ft.Row(
                            spacing=5,
                            controls=[
                                ft.IconButton(ft.Icons.EDIT, icon_color="#1e3a8a", icon_size=18, tooltip="Editar"),
                                ft.IconButton(ft.Icons.DELETE, icon_color="red", icon_size=18, tooltip="Eliminar"),
                            ]
                        )
                    ),
                ])
            )
        
        if not filas:
            filas.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text("No hay usuarios registrados", color="gray")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
            ]))
        
        tabla.rows = filas
        
        tabla_container.content = ft.Container(
            bgcolor="white",
            border_radius=10,
            padding=10,
            content=tabla,
        )
        page.update()
    
    # =========================
    # DIALOGOS
    # =========================
    def abrir_dialogo_nuevo(e):
        nonlocal usuario_editando_id
        usuario_editando_id = None
        
        campo_nombre = ft.TextField(label="Nombre completo", width=350)
        campo_usuario = ft.TextField(label="Usuario", width=350)
        campo_contrasena = ft.TextField(label="Contraseña", password=True, width=350)
        campo_rol = ft.Dropdown(
            label="Rol", width=350, value="Cajero",
            options=[
                ft.dropdown.Option("Administrador"),
                ft.dropdown.Option("Cajero"),
                ft.dropdown.Option("Aseador"),
            ],
        )
        campo_estado = ft.Dropdown(
            label="Estado", width=350, value="Activo",
            options=[
                ft.dropdown.Option("Activo"),
                ft.dropdown.Option("Inactivo"),
            ],
        )
        mensaje_error = ft.Text("", color="red", size=12)
        
        def guardar(e):
            nombre = campo_nombre.value.strip()
            usuario = campo_usuario.value.strip()
            contrasena = campo_contrasena.value.strip()
            rol = campo_rol.value
            estado = campo_estado.value
            
            if not nombre or not usuario or not contrasena:
                mensaje_error.value = "Todos los campos son obligatorios"
                page.update()
                return
            
            exito = agregar_usuario(nombre, usuario, contrasena, rol, estado)
            
            if exito:
                dialog.open = False
                construir_tabla()
                page.snack_bar = ft.SnackBar(content=ft.Text("Usuario creado correctamente"), bgcolor="green")
                page.snack_bar.open = True
                page.update()
            else:
                mensaje_error.value = "Error al guardar. El usuario podría existir"
                page.update()
        
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Nuevo Usuario"),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[
                    campo_nombre, campo_usuario, campo_contrasena,
                    campo_rol, campo_estado, mensaje_error
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dialog, "open", False) or page.update()),
                ft.ElevatedButton("Guardar", bgcolor="#1e3a8a", color="white", on_click=guardar),
            ],
        )
        
        page.overlay.append(dialog)
        dialog.open = True
        page.update()
    
    def abrir_dialogo_editar(id_usuario):
        nonlocal usuario_editando_id
        usuario_editando_id = id_usuario
        
        # Buscar usuario
        usuario = None
        for u in usuarios_bd:
            if u.get("id") == id_usuario:
                usuario = u
                break
        
        if not usuario:
            return
        
        campo_nombre = ft.TextField(label="Nombre completo", value=usuario.get("nombre", ""), width=350)
        campo_usuario = ft.TextField(label="Usuario", value=usuario.get("usuario", ""), width=350)
        campo_rol = ft.Dropdown(
            label="Rol", width=350, value=usuario.get("rol", "Cajero"),
            options=[
                ft.dropdown.Option("Administrador"),
                ft.dropdown.Option("Cajero"),
                ft.dropdown.Option("Aseador"),
            ],
        )
        campo_estado = ft.Dropdown(
            label="Estado", width=350, value=usuario.get("estado", "Activo"),
            options=[
                ft.dropdown.Option("Activo"),
                ft.dropdown.Option("Inactivo"),
            ],
        )
        mensaje_error = ft.Text("", color="red", size=12)
        
        def guardar(e):
            nombre = campo_nombre.value.strip()
            usuario_val = campo_usuario.value.strip()
            rol = campo_rol.value
            estado = campo_estado.value
            
            if not nombre or not usuario_val:
                mensaje_error.value = "Nombre y usuario son obligatorios"
                page.update()
                return
            
            exito = actualizar_usuario(id_usuario, nombre, usuario_val, rol, estado)
            
            if exito:
                dialog.open = False
                construir_tabla()
                page.snack_bar = ft.SnackBar(content=ft.Text("Usuario actualizado correctamente"), bgcolor="green")
                page.snack_bar.open = True
                page.update()
            else:
                mensaje_error.value = "Error al actualizar"
                page.update()
        
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Usuario"),
            content=ft.Column(
                tight=True,
                spacing=10,
                width=400,
                controls=[campo_nombre, campo_usuario, campo_rol, campo_estado, mensaje_error],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dialog, "open", False) or page.update()),
                ft.ElevatedButton("Guardar", bgcolor="#1e3a8a", color="white", on_click=guardar),
            ],
        )
        
        page.overlay.append(dialog)
        dialog.open = True
        page.update()
    
    def confirmar_eliminar(id_usuario):
        usuario_nombre = ""
        for u in usuarios_bd:
            if u.get("id") == id_usuario:
                usuario_nombre = u.get("nombre", "")
                break
        
        def eliminar(e):
            exito = eliminar_usuario(id_usuario)
            if exito:
                dialog.open = False
                construir_tabla()
                page.snack_bar = ft.SnackBar(content=ft.Text("Usuario eliminado correctamente"), bgcolor="green")
                page.snack_bar.open = True
                page.update()
            else:
                mensaje_error.value = "Error al eliminar"
                page.update()
        
        mensaje_error = ft.Text("", color="red", size=12)
        
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar Eliminación"),
            content=ft.Column([
                ft.Text(f"¿Estás seguro de eliminar al usuario '{usuario_nombre}'?"),
                mensaje_error,
            ]),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dialog, "open", False) or page.update()),
                ft.ElevatedButton("Eliminar", bgcolor="red", color="white", on_click=eliminar),
            ],
        )
        
        page.overlay.append(dialog)
        dialog.open = True
        page.update()
    
    # =========================
    # BUSCADOR Y BOTÓN
    # =========================
    buscador = ft.TextField(
        hint_text="Buscar usuario...",
        prefix_icon=ft.Icons.SEARCH,
        height=40,
        filled=True,
        bgcolor="white",
        border_color="transparent",
        expand=True,
        on_change=buscar_usuarios_evento,
    )
    
    boton_nuevo = ft.ElevatedButton(
        "+ Nuevo Usuario",
        bgcolor="#1e3a8a",
        color="white",
        height=40,
        on_click=abrir_dialogo_nuevo,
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
                ft.Container(height=10),
                ft.Row([buscador, boton_nuevo], spacing=15),
                ft.Container(height=20),
                tabla_container,  # Usamos el contenedor aquí
            ]
        )
    )
    
    # =========================
    # LAYOUT FINAL
    # =========================
    page.add(ft.Row([sidebar, contenido], expand=True, spacing=0))
    
    # Cargar datos iniciales
    construir_tabla()
    print("🟢 usuarios_view cargada correctamente")