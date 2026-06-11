import flet as ft
from database.auth_controller import verificar_login


def login_view(page: ft.Page):

    page.title = "Iniciar Sesion"
    page.bgcolor = "#FFFFFF"
    page.window.width = 500
    page.window.height = 320
    page.window.resizable = False

    # =========================
    # FUNCIÓN BOTÓN ENTRAR
    # =========================
    def entrar_click(e):

        mensaje_error.value = ""

        if txt_usuario.value == "" or txt_contrasena.value == "":
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Por favor completa todos los campos")
            )
            page.snack_bar.open = True
            page.update()
            return

        # Verificar en la base de datos
        usuario = verificar_login(txt_usuario.value.strip(), txt_contrasena.value)

        if usuario:
            page.usuario_activo = usuario
            page.cambiar_vista("/inicio")
        else:
            mensaje_error.value = "Usuario o contraseña incorrectos."
            txt_contrasena.value = ""
            page.update()

    # =========================
    # CONTROLES
    # =========================
    txt_usuario = ft.TextField(
        width=180,
        height=35,
        bgcolor="#D9D9D9",
        border_color="transparent",
        color="#000000",
        on_submit=entrar_click,
    )

    txt_contrasena = ft.TextField(
        width=180,
        height=35,
        bgcolor="#D9D9D9",
        border_color="transparent",
        color="#000000",
        password=True,
        can_reveal_password=True,
        on_submit=entrar_click,
    )

    mensaje_error = ft.Text("", color="red", size=12)

    btn_entrar = ft.ElevatedButton(
        content=ft.Text("Entrar", color="#FFFFFF"),
        width=120,
        bgcolor="#0000FF",
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=4)),
        on_click=entrar_click,
    )

    imagen_perfil = ft.Container(
        content=ft.Icon(ft.Icons.PEOPLE, size=130, color="#000000"),
        width=190,
        height=220,
        bgcolor="#D9D9D9",
        alignment=ft.Alignment(0, 0),
    )

    columna_formulario = ft.Column(
        controls=[
            ft.Text("Iniciar sesion", size=26,
                    weight=ft.FontWeight.BOLD, color="#000000"),
            ft.Container(height=15),
            ft.Row(controls=[
                ft.Text("Usuario:", size=14, width=90, color="#000000"),
                txt_usuario,
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Container(height=12),
            ft.Row(controls=[
                ft.Text("Contraseña:", size=14, width=90, color="#000000"),
                txt_contrasena,
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Container(height=8),
            mensaje_error,
            ft.Container(height=8),
            ft.Row(controls=[btn_entrar],
                   alignment=ft.MainAxisAlignment.CENTER),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    fila_principal = ft.Row(
        controls=[
            imagen_perfil,
            ft.Container(width=30),
            columna_formulario,
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    page.add(ft.Container(
        content=fila_principal,
        alignment=ft.Alignment(0, 0),
        expand=True,
    ))