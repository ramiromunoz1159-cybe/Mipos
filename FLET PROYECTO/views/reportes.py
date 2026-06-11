import flet as ft
from database.reportes_controller import (
    obtener_ventas_por_periodo,
    obtener_resumen_ventas,
    obtener_ventas_por_mes,
    obtener_top_productos_mes,
    obtener_clientes_frecuentes,
    get_meses_nombres
)
from datetime import datetime, timedelta


class ReportesView(ft.Row):

    def __init__(self, pg):

        super().__init__()

        self.pg = pg
        self.expand = True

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
        # FECHAS POR DEFECTO (MES ACTUAL)
        # =========================
        hoy = datetime.now()
        self.fecha_inicio = datetime(hoy.year, hoy.month, 1)
        self.fecha_fin = datetime(hoy.year, hoy.month + 1, 1) - timedelta(days=1) if hoy.month < 12 else datetime(hoy.year, 12, 31)
        
        # Cargar datos iniciales
        self.cargar_datos_reporte()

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
                    self.menu_item(ft.Icons.WAREHOUSE,     "Inventario", "/inventarios"),
                    self.menu_item(ft.Icons.BAR_CHART,     "Reportes",  "/reportes", activo=True),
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
                    ft.Text("Reportes y Estadísticas", size=18, weight=ft.FontWeight.BOLD, color=TEXT),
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
        # FILTRO DE FECHAS
        # =========================
        self.fecha_inicio_field = ft.TextField(
            label="Fecha Inicio",
            value=self.fecha_inicio.strftime('%Y-%m-%d'),
            width=200,
            height=40,
        )
        
        self.fecha_fin_field = ft.TextField(
            label="Fecha Fin",
            value=self.fecha_fin.strftime('%Y-%m-%d'),
            width=200,
            height=40,
        )
        
        filtro_fechas = ft.Container(
            bgcolor=self.WHITE,
            border_radius=10,
            padding=15,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("Filtrar por fecha:", size=14, weight=ft.FontWeight.BOLD),
                    self.fecha_inicio_field,
                    ft.Text("a", size=14),
                    self.fecha_fin_field,
                    ft.ElevatedButton(
                        "Aplicar Filtro",
                        bgcolor=self.PRIMARY,
                        color="white",
                        on_click=self.aplicar_filtro,
                    ),
                ]
            )
        )

        # =========================
        # TARJETAS DE RESUMEN
        # =========================
        self.tarjeta_total_ventas = self.tarjeta_resumen("Total Ventas", "$0", ft.Icons.ATTACH_MONEY, "green")
        self.tarjeta_cantidad_ventas = self.tarjeta_resumen("Número de Ventas", "0", ft.Icons.SHOPPING_CART, "blue")
        self.tarjeta_promedio_venta = self.tarjeta_resumen("Promedio por Venta", "$0", ft.Icons.TRENDING_UP, "orange")
        
        tarjetas_resumen = ft.Row(
            spacing=20,
            controls=[
                self.tarjeta_total_ventas,
                self.tarjeta_cantidad_ventas,
                self.tarjeta_promedio_venta,
            ]
        )

        # =========================
        # GRÁFICO DE VENTAS MENSUALES (Vista simplificada con barras)
        # =========================
        self.grafico_container = ft.Container(
            bgcolor=self.WHITE,
            border_radius=10,
            padding=15,
            content=ft.Column(
                controls=[
                    ft.Text("Ventas Mensuales", size=16, weight=ft.FontWeight.BOLD),
                    ft.Container(height=10),
                    self.grafico_barras,
                ]
            )
        )

        # =========================
        # TABLA DE PRODUCTOS MÁS VENDIDOS
        # =========================
        self.tabla_productos = ft.Container(
            bgcolor=self.WHITE,
            border_radius=10,
            padding=10,
            content=ft.DataTable(
                heading_row_color=self.PRIMARY,
                columns=[
                    ft.DataColumn(ft.Text("Producto", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Cantidad", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Total Vendido", color="white", weight=ft.FontWeight.BOLD)),
                ],
                rows=self.cargar_filas_productos(),
            )
        )

        # =========================
        # TABLA DE CLIENTES FRECUENTES
        # =========================
        self.tabla_clientes = ft.Container(
            bgcolor=self.WHITE,
            border_radius=10,
            padding=10,
            content=ft.DataTable(
                heading_row_color=self.PRIMARY,
                columns=[
                    ft.DataColumn(ft.Text("Cliente", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Documento", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Compras", color="white", weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Total Gastado", color="white", weight=ft.FontWeight.BOLD)),
                ],
                rows=self.cargar_filas_clientes(),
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
                    ft.Container(height=10),
                    filtro_fechas,
                    ft.Container(height=20),
                    tarjetas_resumen,
                    ft.Container(height=20),
                    ft.Row(
                        spacing=20,
                        controls=[
                            ft.Column(
                                expand=2,
                                controls=[self.grafico_container]
                            ),
                            ft.Column(
                                expand=1,
                                controls=[
                                    ft.Text("Productos más vendidos", size=16, weight=ft.FontWeight.BOLD),
                                    ft.Container(height=5),
                                    self.tabla_productos,
                                ]
                            ),
                        ]
                    ),
                    ft.Container(height=20),
                    ft.Text("Clientes frecuentes", size=16, weight=ft.FontWeight.BOLD),
                    ft.Container(height=5),
                    self.tabla_clientes,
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
    # TARJETA DE RESUMEN
    # =========================
    def tarjeta_resumen(self, titulo, valor, icono, color):
        return ft.Container(
            bgcolor=self.WHITE,
            border_radius=10,
            padding=15,
            expand=True,
            content=ft.Column(
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(titulo, size=12, color="gray"),
                            ft.Icon(icono, color=color, size=20),
                        ]
                    ),
                    ft.Container(height=5),
                    ft.Text(valor, size=24, weight=ft.FontWeight.BOLD, color=self.PRIMARY),
                ]
            )
        )

    # =========================
    # GRÁFICO DE BARRAS
    # =========================
    @property
    def grafico_barras(self):
        meses_nombres = get_meses_nombres()
        max_valor = max([m['total_mes'] for m in self.ventas_mensuales]) if self.ventas_mensuales else 1
        
        barras = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.END,
            height=200,
            controls=[]
        )
        
        for i, mes in enumerate(self.ventas_mensuales):
            altura = (mes['total_mes'] / max_valor * 150) if max_valor > 0 else 0
            barras.controls.append(
                ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=5,
                    controls=[
                        ft.Container(
                            width=40,
                            height=altura,
                            bgcolor=self.PRIMARY,
                            border_radius=5,
                            content=ft.Text(
                                f"${mes['total_mes']:,.0f}" if mes['total_mes'] > 0 else "",
                                size=10,
                                color="white",
                                text_align=ft.TextAlign.CENTER,
                            ) if mes['total_mes'] > 0 else None,
                        ),
                        ft.Text(meses_nombres[i], size=11, weight=ft.FontWeight.BOLD),
                    ]
                )
            )
        
        return barras

    # =========================
    # CARGAR FILAS DE PRODUCTOS
    # =========================
    def cargar_filas_productos(self):
        filas = []
        
        if self.top_productos:
            for p in self.top_productos:
                filas.append(
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text(p['producto_nombre'], weight=ft.FontWeight.NORMAL)),
                        ft.DataCell(ft.Text(str(p['cantidad_vendida']))),
                        ft.DataCell(ft.Text(f"${p['total_vendido']:,.0f}")),
                    ])
                )
        else:
            filas.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text("No hay datos disponibles", color="gray")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
            ]))
        
        return filas

    # =========================
    # CARGAR FILAS DE CLIENTES
    # =========================
    def cargar_filas_clientes(self):
        filas = []
        
        if self.clientes_frecuentes:
            for c in self.clientes_frecuentes:
                filas.append(
                    ft.DataRow(cells=[
                        ft.DataCell(ft.Text(c['cliente_nombre'], weight=ft.FontWeight.NORMAL)),
                        ft.DataCell(ft.Text(c['documento'])),
                        ft.DataCell(ft.Text(str(c['cantidad_compras']))),
                        ft.DataCell(ft.Text(f"${c['total_gastado']:,.0f}")),
                    ])
                )
        else:
            filas.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text("No hay datos disponibles", color="gray")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
                ft.DataCell(ft.Text("")),
            ]))
        
        return filas

    # =========================
    # ACTUALIZAR TARJETAS
    # =========================
    def actualizar_tarjetas(self):
        self.tarjeta_total_ventas.content.controls[1].value = f"${self.resumen_ventas['total_ventas']:,.0f}"
        self.tarjeta_cantidad_ventas.content.controls[1].value = str(self.resumen_ventas['cantidad_ventas'])
        self.tarjeta_promedio_venta.content.controls[1].value = f"${self.resumen_ventas['promedio_venta']:,.0f}"
        
        self.tarjeta_total_ventas.update()
        self.tarjeta_cantidad_ventas.update()
        self.tarjeta_promedio_venta.update()

    # =========================
    # ACTUALIZAR TABLAS
    # =========================
    def actualizar_tablas(self):
        self.tabla_productos.content.rows = self.cargar_filas_productos()
        self.tabla_clientes.content.rows = self.cargar_filas_clientes()
        self.tabla_productos.update()
        self.tabla_clientes.update()

    # =========================
    # ACTUALIZAR GRÁFICO
    # =========================
    def actualizar_grafico(self):
        self.grafico_container.content.controls[2] = self.grafico_barras
        self.grafico_container.update()

    # =========================
    # CARGAR DATOS DEL REPORTE
    # =========================
    def cargar_datos_reporte(self):
        fecha_ini = self.fecha_inicio.strftime('%Y-%m-%d')
        fecha_fin = self.fecha_fin.strftime('%Y-%m-%d')
        
        self.resumen_ventas = obtener_resumen_ventas(fecha_ini, fecha_fin)
        self.ventas_mensuales = obtener_ventas_por_mes(self.fecha_inicio.year)
        self.top_productos = obtener_top_productos_mes()
        self.clientes_frecuentes = obtener_clientes_frecuentes(fecha_ini, fecha_fin, 5)

    # =========================
    # APLICAR FILTRO DE FECHAS
    # =========================
    def aplicar_filtro(self, e):
        try:
            self.fecha_inicio = datetime.strptime(self.fecha_inicio_field.value, '%Y-%m-%d')
            self.fecha_fin = datetime.strptime(self.fecha_fin_field.value, '%Y-%m-%d')
            
            self.cargar_datos_reporte()
            
            self.actualizar_tarjetas()
            self.actualizar_tablas()
            self.actualizar_grafico()
            
            self.pg.update()
            
        except Exception as ex:
            print(f"Error al aplicar filtro: {ex}")


def reportes_view(pg):
    return ReportesView(pg)