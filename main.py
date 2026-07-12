# main.py
# Interfaz gráfica con Flet (>= 0.80.0) - 4 pestañas
# Adaptado a los modelos reales: Cliente, Reloj, Usuario, Venta
# Práctica U4 - Relojería UTH (3 llaves foráneas)

import flet as ft
from datetime import datetime
from modelos import Cliente, Reloj, Usuario, Venta
from repositorio import (
    RepositorioClienteMySQL,
    RepositorioRelojMySQL,
    RepositorioUsuarioMySQL,
    RepositorioVentaMySQL
)
from excepciones_repositorio import ClaveForaneaInvalidaError, RegistroEnUsoError


def main(page: ft.Page):
    page.title = "⌚ POS Hware - Gestión de Ventas (3 Llaves Foráneas)"
    page.bgcolor = ft.Colors.BLUE_GREY_50
    page.padding = 20
    page.window.width = 1300
    page.window.height = 800
    page.scroll = ft.ScrollMode.AUTO

    # Repositorios
    repo_clientes = RepositorioClienteMySQL()
    repo_relojes = RepositorioRelojMySQL()
    repo_usuarios = RepositorioUsuarioMySQL()
    repo_ventas = RepositorioVentaMySQL()

    # ====================================================
    # PESTAÑA 1: CLIENTES (4 campos)
    # ====================================================
    cliente_editando = [None]
    txt_cli_nombre = ft.TextField(label="Nombre", expand=True)
    txt_cli_telefono = ft.TextField(label="Teléfono", expand=True)
    txt_cli_email = ft.TextField(label="Email", expand=True)
    txt_cli_direccion = ft.TextField(label="Dirección", expand=True)
    lbl_cli_estado = ft.Text("", size=14, color=ft.Colors.GREEN_700)

    tabla_clientes = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Nombre", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Teléfono", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Email", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Acciones", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        bgcolor=ft.Colors.WHITE,
        border_radius=8,
    )

    def limpiar_cliente():
        txt_cli_nombre.value = ""
        txt_cli_telefono.value = ""
        txt_cli_email.value = ""
        txt_cli_direccion.value = ""
        cliente_editando[0] = None
        lbl_cli_estado.value = ""
        lbl_cli_estado.color = ft.Colors.GREEN_700
        page.update()

    def actualizar_tabla_clientes():
        clientes = repo_clientes.leer_todos()
        tabla_clientes.rows = []
        for c in clientes:
            def editar(e, c=c):
                cliente_editando[0] = c
                txt_cli_nombre.value = c.nombre
                txt_cli_telefono.value = c.telefono
                txt_cli_email.value = c.email
                txt_cli_direccion.value = c.direccion
                lbl_cli_estado.value = f"✏️ Editando: {c.nombre}"
                lbl_cli_estado.color = ft.Colors.BLUE_700
                page.update()

            def borrar(e, c=c):
                try:
                    repo_clientes.eliminar(c.id_cliente)
                    lbl_cli_estado.value = f"🗑️ '{c.nombre}' eliminado."
                    lbl_cli_estado.color = ft.Colors.ORANGE_700
                    actualizar_tabla_clientes()
                except RegistroEnUsoError as ex:
                    lbl_cli_estado.value = f"❌ {ex}"
                    lbl_cli_estado.color = ft.Colors.RED_700
                    page.update()
                except Exception as ex:
                    lbl_cli_estado.value = f"❌ {ex}"
                    lbl_cli_estado.color = ft.Colors.RED_700
                    page.update()

            tabla_clientes.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(c.id_cliente))),
                    ft.DataCell(ft.Text(c.nombre)),
                    ft.DataCell(ft.Text(c.telefono)),
                    ft.DataCell(ft.Text(c.email)),
                    ft.DataCell(ft.Row([
                        ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.BLUE, on_click=editar),
                        ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, on_click=borrar),
                    ])),
                ])
            )
        page.update()

    def guardar_cliente(e):
        if not txt_cli_nombre.value:
            lbl_cli_estado.value = "❌ El nombre es obligatorio."
            lbl_cli_estado.color = ft.Colors.RED_700
            page.update()
            return
        if cliente_editando[0] is None:
            nuevo = Cliente(
                nombre=txt_cli_nombre.value,
                telefono=txt_cli_telefono.value,
                email=txt_cli_email.value,
                direccion=txt_cli_direccion.value
            )
            repo_clientes.crear(nuevo)
            lbl_cli_estado.value = f"✅ '{nuevo.nombre}' guardado."
        else:
            c = cliente_editando[0]
            c.nombre = txt_cli_nombre.value
            c.telefono = txt_cli_telefono.value
            c.email = txt_cli_email.value
            c.direccion = txt_cli_direccion.value
            repo_clientes.actualizar(c)
            lbl_cli_estado.value = f"✅ '{c.nombre}' actualizado."
        lbl_cli_estado.color = ft.Colors.GREEN_700
        limpiar_cliente()
        actualizar_tabla_clientes()

    tab_clientes = ft.Container(
        content=ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.Text("➕ Clientes", size=16, weight=ft.FontWeight.BOLD),
                    ft.Row([txt_cli_nombre, txt_cli_telefono]),
                    ft.Row([txt_cli_email, txt_cli_direccion]),
                    ft.Row([
                        ft.Button("💾 Guardar", style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE), on_click=guardar_cliente),
                        ft.OutlinedButton("🔄 Limpiar", on_click=lambda e: limpiar_cliente()),
                    ]),
                    lbl_cli_estado,
                ]),
                padding=20,
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.BLUE_GREY_100),
                margin=ft.Margin(0, 16, 0, 16),
            ),
            ft.Text("📋 Lista de Clientes", size=16, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Column([tabla_clientes], scroll=ft.ScrollMode.AUTO),
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                padding=10,
            ),
        ])
    )

    # ====================================================
    # PESTAÑA 2: RELOJES (4 campos)
    # ====================================================
    reloj_editando = [None]
    txt_rel_modelo = ft.TextField(label="Modelo", expand=True)
    txt_rel_marca = ft.TextField(label="Marca", expand=True)
    txt_rel_precio = ft.TextField(label="Precio ($)", keyboard_type=ft.KeyboardType.NUMBER, expand=True)
    txt_rel_stock = ft.TextField(label="Stock", keyboard_type=ft.KeyboardType.NUMBER, expand=True)
    lbl_rel_estado = ft.Text("", size=14, color=ft.Colors.GREEN_700)

    tabla_relojes = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Modelo", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Marca", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Precio", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Stock", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Acciones", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        bgcolor=ft.Colors.WHITE,
        border_radius=8,
    )

    def limpiar_reloj():
        txt_rel_modelo.value = ""
        txt_rel_marca.value = ""
        txt_rel_precio.value = ""
        txt_rel_stock.value = ""
        reloj_editando[0] = None
        lbl_rel_estado.value = ""
        lbl_rel_estado.color = ft.Colors.GREEN_700
        page.update()

    def actualizar_tabla_relojes():
        relojes = repo_relojes.leer_todos()
        tabla_relojes.rows = []
        for r in relojes:
            def editar(e, r=r):
                reloj_editando[0] = r
                txt_rel_modelo.value = r.modelo
                txt_rel_marca.value = r.marca
                txt_rel_precio.value = str(r.precio)
                txt_rel_stock.value = str(r.stock)
                lbl_rel_estado.value = f"✏️ Editando: {r.modelo}"
                lbl_rel_estado.color = ft.Colors.BLUE_700
                page.update()

            def borrar(e, r=r):
                try:
                    repo_relojes.eliminar(r.id_reloj)
                    lbl_rel_estado.value = f"🗑️ '{r.modelo}' eliminado."
                    lbl_rel_estado.color = ft.Colors.ORANGE_700
                    actualizar_tabla_relojes()
                except RegistroEnUsoError as ex:
                    lbl_rel_estado.value = f"❌ {ex}"
                    lbl_rel_estado.color = ft.Colors.RED_700
                    page.update()
                except Exception as ex:
                    lbl_rel_estado.value = f"❌ {ex}"
                    lbl_rel_estado.color = ft.Colors.RED_700
                    page.update()

            tabla_relojes.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(r.id_reloj))),
                    ft.DataCell(ft.Text(r.modelo)),
                    ft.DataCell(ft.Text(r.marca)),
                    ft.DataCell(ft.Text(f"${r.precio:,.2f}")),
                    ft.DataCell(ft.Text(str(r.stock))),
                    ft.DataCell(ft.Row([
                        ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.BLUE, on_click=editar),
                        ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, on_click=borrar),
                    ])),
                ])
            )
        page.update()

    def guardar_reloj(e):
        if not txt_rel_modelo.value or not txt_rel_marca.value or not txt_rel_precio.value or not txt_rel_stock.value:
            lbl_rel_estado.value = "❌ Todos los campos son obligatorios."
            lbl_rel_estado.color = ft.Colors.RED_700
            page.update()
            return
        try:
            precio = float(txt_rel_precio.value)
            stock = int(txt_rel_stock.value)
        except ValueError:
            lbl_rel_estado.value = "❌ Precio y stock deben ser números."
            lbl_rel_estado.color = ft.Colors.RED_700
            page.update()
            return
        if reloj_editando[0] is None:
            nuevo = Reloj(
                modelo=txt_rel_modelo.value,
                marca=txt_rel_marca.value,
                precio=precio,
                stock=stock
            )
            repo_relojes.crear(nuevo)
            lbl_rel_estado.value = f"✅ '{nuevo.modelo}' guardado."
        else:
            r = reloj_editando[0]
            r.modelo = txt_rel_modelo.value
            r.marca = txt_rel_marca.value
            r.precio = precio
            r.stock = stock
            repo_relojes.actualizar(r)
            lbl_rel_estado.value = f"✅ '{r.modelo}' actualizado."
        lbl_rel_estado.color = ft.Colors.GREEN_700
        limpiar_reloj()
        actualizar_tabla_relojes()

    tab_relojes = ft.Container(
        content=ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.Text("➕ Relojes", size=16, weight=ft.FontWeight.BOLD),
                    ft.Row([txt_rel_modelo, txt_rel_marca]),
                    ft.Row([txt_rel_precio, txt_rel_stock]),
                    ft.Row([
                        ft.Button("💾 Guardar", style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE), on_click=guardar_reloj),
                        ft.OutlinedButton("🔄 Limpiar", on_click=lambda e: limpiar_reloj()),
                    ]),
                    lbl_rel_estado,
                ]),
                padding=20,
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.BLUE_GREY_100),
                margin=ft.Margin(0, 16, 0, 16),
            ),
            ft.Text("📋 Lista de Relojes", size=16, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Column([tabla_relojes], scroll=ft.ScrollMode.AUTO),
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                padding=10,
            ),
        ])
    )

    # ====================================================
    # PESTAÑA 3: USUARIOS (4 campos)
    # ====================================================
    usuario_editando = [None]
    txt_usr_nombre = ft.TextField(label="Nombre", expand=True)
    txt_usr_usuario = ft.TextField(label="Usuario", expand=True)
    txt_usr_password = ft.TextField(
        label="Contraseña",
        password=True,
        can_reveal_password=True,
        expand=True
    )
    dd_usr_rol = ft.Dropdown(
        label="Rol",
        options=[
            ft.dropdown.Option("admin", "Admin"),
            ft.dropdown.Option("vendedor", "Vendedor"),
        ],
        expand=True
    )
    lbl_usr_estado = ft.Text("", size=14, color=ft.Colors.GREEN_700)

    tabla_usuarios = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Nombre", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Usuario", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Rol", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Acciones", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        bgcolor=ft.Colors.WHITE,
        border_radius=8,
    )

    def limpiar_usuario():
        txt_usr_nombre.value = ""
        txt_usr_usuario.value = ""
        txt_usr_password.value = ""
        dd_usr_rol.value = None
        usuario_editando[0] = None
        lbl_usr_estado.value = ""
        lbl_usr_estado.color = ft.Colors.GREEN_700
        page.update()

    def actualizar_tabla_usuarios():
        usuarios = repo_usuarios.leer_todos()
        tabla_usuarios.rows = []
        for u in usuarios:
            def editar(e, u=u):
                usuario_editando[0] = u
                txt_usr_nombre.value = u.nombre
                txt_usr_usuario.value = u.usuario
                txt_usr_password.value = u.password_hash
                dd_usr_rol.value = u.rol
                lbl_usr_estado.value = f"✏️ Editando: {u.nombre}"
                lbl_usr_estado.color = ft.Colors.BLUE_700
                page.update()

            def borrar(e, u=u):
                try:
                    repo_usuarios.eliminar(u.id_usuario)
                    lbl_usr_estado.value = f"🗑️ '{u.nombre}' eliminado."
                    lbl_usr_estado.color = ft.Colors.ORANGE_700
                    actualizar_tabla_usuarios()
                except RegistroEnUsoError as ex:
                    lbl_usr_estado.value = f"❌ {ex}"
                    lbl_usr_estado.color = ft.Colors.RED_700
                    page.update()
                except Exception as ex:
                    lbl_usr_estado.value = f"❌ {ex}"
                    lbl_usr_estado.color = ft.Colors.RED_700
                    page.update()

            tabla_usuarios.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(u.id_usuario))),
                    ft.DataCell(ft.Text(u.nombre)),
                    ft.DataCell(ft.Text(u.usuario)),
                    ft.DataCell(ft.Text(u.rol)),
                    ft.DataCell(ft.Row([
                        ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.BLUE, on_click=editar),
                        ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, on_click=borrar),
                    ])),
                ])
            )
        page.update()

    def guardar_usuario(e):
        if not txt_usr_nombre.value or not txt_usr_usuario.value or not txt_usr_password.value or not dd_usr_rol.value:
            lbl_usr_estado.value = "❌ Todos los campos son obligatorios."
            lbl_usr_estado.color = ft.Colors.RED_700
            page.update()
            return
        if usuario_editando[0] is None:
            nuevo = Usuario(
                nombre=txt_usr_nombre.value,
                usuario=txt_usr_usuario.value,
                password_hash=txt_usr_password.value,  # En producción usar hashing
                rol=dd_usr_rol.value
            )
            repo_usuarios.crear(nuevo)
            lbl_usr_estado.value = f"✅ '{nuevo.nombre}' guardado."
        else:
            u = usuario_editando[0]
            u.nombre = txt_usr_nombre.value
            u.usuario = txt_usr_usuario.value
            u.password_hash = txt_usr_password.value
            u.rol = dd_usr_rol.value
            repo_usuarios.actualizar(u)
            lbl_usr_estado.value = f"✅ '{u.nombre}' actualizado."
        lbl_usr_estado.color = ft.Colors.GREEN_700
        limpiar_usuario()
        actualizar_tabla_usuarios()

    tab_usuarios = ft.Container(
        content=ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.Text("➕ Usuarios", size=16, weight=ft.FontWeight.BOLD),
                    ft.Row([txt_usr_nombre, txt_usr_usuario]),
                    ft.Row([txt_usr_password, dd_usr_rol]),
                    ft.Row([
                        ft.Button("💾 Guardar", style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE), on_click=guardar_usuario),
                        ft.OutlinedButton("🔄 Limpiar", on_click=lambda e: limpiar_usuario()),
                    ]),
                    lbl_usr_estado,
                ]),
                padding=20,
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.BLUE_GREY_100),
                margin=ft.Margin(0, 16, 0, 16),
            ),
            ft.Text("📋 Lista de Usuarios", size=16, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Column([tabla_usuarios], scroll=ft.ScrollMode.AUTO),
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                padding=10,
            ),
        ])
    )

    # ====================================================
    # PESTAÑA 4: VENTAS (con 3 llaves foráneas)
    # ====================================================
    venta_editando = [None]
    txt_vent_total = ft.TextField(
        label="Total ($)",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True
    )
    dd_cliente = ft.Dropdown(
        label="Cliente",
        hint_text="Selecciona un cliente",
        options=[],
        expand=True
    )
    dd_usuario = ft.Dropdown(
        label="Vendedor",
        hint_text="Selecciona un usuario",
        options=[],
        expand=True
    )
    dd_reloj = ft.Dropdown(
        label="Reloj",
        hint_text="Selecciona un reloj",
        options=[],
        expand=True
    )

    lbl_vent_estado = ft.Text("", size=14, color=ft.Colors.GREEN_700)

    tabla_ventas = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Total", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Fecha", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Cliente", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Vendedor", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Reloj", weight=ft.FontWeight.BOLD)),  # ← NUEVA COLUMNA
            ft.DataColumn(ft.Text("Acciones", weight=ft.FontWeight.BOLD)),
        ],
        rows=[],
        bgcolor=ft.Colors.WHITE,
        border_radius=8,
    )

    def actualizar_dropdowns_ventas():
        dd_cliente.options = [
            ft.dropdown.Option(key=str(c.id_cliente), text=c.nombre)
            for c in repo_clientes.leer_todos()
        ]
        dd_usuario.options = [
            ft.dropdown.Option(key=str(u.id_usuario), text=u.nombre)
            for u in repo_usuarios.leer_todos()
        ]
        dd_reloj.options = [  # ← NUEVO
            ft.dropdown.Option(key=str(r.id_reloj), text=f"{r.marca} {r.modelo}")
            for r in repo_relojes.leer_todos()
        ]
        page.update()

    def limpiar_venta():
        txt_vent_total.value = ""
        dd_cliente.value = None
        dd_usuario.value = None
        dd_reloj.value = None  # ← NUEVO
        venta_editando[0] = None
        lbl_vent_estado.value = ""
        lbl_vent_estado.color = ft.Colors.GREEN_700
        page.update()

    def actualizar_tabla_ventas():
        ventas = repo_ventas.leer_todos()
        tabla_ventas.rows = []

        for v in ventas:
            def editar(e, v=v):
                venta_editando[0] = v
                txt_vent_total.value = str(v.total)
                dd_cliente.value = str(v.id_cliente)
                dd_usuario.value = str(v.id_usuario)
                dd_reloj.value = str(v.id_reloj)  # ← NUEVO
                lbl_vent_estado.value = f"✏️ Editando venta #{v.id_venta}"
                lbl_vent_estado.color = ft.Colors.BLUE_700
                page.update()

            def borrar(e, v=v):
                try:
                    repo_ventas.eliminar(v.id_venta)
                    lbl_vent_estado.value = f"🗑️ Venta #{v.id_venta} eliminada."
                    lbl_vent_estado.color = ft.Colors.ORANGE_700
                    actualizar_tabla_ventas()
                except Exception as ex:
                    lbl_vent_estado.value = f"❌ {ex}"
                    lbl_vent_estado.color = ft.Colors.RED_700
                    page.update()

            # Usamos los nombres que ya vienen del repositorio (asignados en leer_todos)
            nombre_cliente = getattr(v, 'nombre_cliente', 'Desconocido')
            nombre_usuario = getattr(v, 'nombre_usuario', 'Desconocido')
            nombre_reloj = getattr(v, 'nombre_reloj', 'Desconocido')

            tabla_ventas.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(v.id_venta))),
                    ft.DataCell(ft.Text(f"${v.total:,.2f}")),
                    ft.DataCell(ft.Text(v.fecha.strftime("%d/%m/%Y %H:%M"))),
                    ft.DataCell(ft.Text(nombre_cliente)),
                    ft.DataCell(ft.Text(nombre_usuario)),
                    ft.DataCell(ft.Text(nombre_reloj)),  # ← NUEVA CELDA
                    ft.DataCell(ft.Row([
                        ft.IconButton(icon=ft.Icons.EDIT, icon_color=ft.Colors.BLUE, on_click=editar),
                        ft.IconButton(icon=ft.Icons.DELETE, icon_color=ft.Colors.RED, on_click=borrar),
                    ])),
                ])
            )
        page.update()

    def guardar_venta(e):
        # Validar que todos los campos estén llenos
        if not txt_vent_total.value or not dd_cliente.value or not dd_usuario.value or not dd_reloj.value:
            lbl_vent_estado.value = "❌ Todos los campos son obligatorios."
            lbl_vent_estado.color = ft.Colors.RED_700
            page.update()
            return
        try:
            total = float(txt_vent_total.value)
        except ValueError:
            lbl_vent_estado.value = "❌ Total debe ser un número."
            lbl_vent_estado.color = ft.Colors.RED_700
            page.update()
            return

        id_cliente = int(dd_cliente.value)
        id_usuario = int(dd_usuario.value)
        id_reloj = int(dd_reloj.value)  # ← NUEVO
        fecha_actual = datetime.now()

        try:
            if venta_editando[0] is None:
                nueva = Venta(
                    id_cliente=id_cliente,
                    id_usuario=id_usuario,
                    id_reloj=id_reloj,  # ← NUEVO
                    fecha=fecha_actual,
                    total=total
                )
                repo_ventas.crear(nueva)
                lbl_vent_estado.value = f"✅ Venta #{nueva.id_venta} guardada."
            else:
                v = venta_editando[0]
                v.id_cliente = id_cliente
                v.id_usuario = id_usuario
                v.id_reloj = id_reloj  # ← NUEVO
                v.total = total
                # La fecha no se actualiza en la edición (se mantiene la original)
                repo_ventas.actualizar(v)
                lbl_vent_estado.value = f"✅ Venta #{v.id_venta} actualizada."
            lbl_vent_estado.color = ft.Colors.GREEN_700
        except ClaveForaneaInvalidaError as ex:
            lbl_vent_estado.value = f"❌ {ex}"
            lbl_vent_estado.color = ft.Colors.RED_700
            page.update()
            return
        except Exception as ex:
            lbl_vent_estado.value = f"❌ {ex}"
            lbl_vent_estado.color = ft.Colors.RED_700
            page.update()
            return

        limpiar_venta()
        actualizar_tabla_ventas()

    tab_ventas = ft.Container(
        content=ft.Column([
            ft.Container(
                content=ft.Column([
                    ft.Text("💰 Ventas — 3 Llaves Foráneas (Cliente, Vendedor y Reloj)", size=16, weight=ft.FontWeight.BOLD),
                    ft.Row([txt_vent_total]),
                    ft.Row([dd_cliente, dd_usuario, dd_reloj]),  # ← INCLUYE dd_reloj
                    ft.Row([
                        ft.Button("💾 Guardar", style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_700, color=ft.Colors.WHITE), on_click=guardar_venta),
                        ft.OutlinedButton("🔄 Limpiar", on_click=lambda e: limpiar_venta()),
                    ]),
                    lbl_vent_estado,
                ]),
                padding=20,
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.BLUE_GREY_100),
                margin=ft.Margin(0, 16, 0, 16),
            ),
            ft.Text("📋 Historial de Ventas", size=16, weight=ft.FontWeight.BOLD),
            ft.Container(
                content=ft.Column([tabla_ventas], scroll=ft.ScrollMode.AUTO),
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                padding=10,
            ),
        ])
    )

    # ====================================================
    # TÍTULO Y PESTAÑAS
    # ====================================================
    titulo = ft.Text(
        "⌚ POS Hware — Gestión de Ventas (3 Llaves Foráneas)",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.BLUE_900
    )

    tabs = ft.Tabs(
        length=4,
        selected_index=0,
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label=ft.Text("👤 Clientes")),
                        ft.Tab(label=ft.Text("⌚ Relojes")),
                        ft.Tab(label=ft.Text("👥 Usuarios")),
                        ft.Tab(label=ft.Text("💰 Ventas")),
                    ],
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        tab_clientes,
                        tab_relojes,
                        tab_usuarios,
                        tab_ventas,
                    ],
                ),
            ],
        ),
    )

    page.add(titulo, tabs)

    # Carga inicial de datos
    actualizar_tabla_clientes()
    actualizar_tabla_relojes()
    actualizar_tabla_usuarios()
    actualizar_dropdowns_ventas()
    actualizar_tabla_ventas()


# Punto de entrada actualizado para Flet >= 0.80.0
ft.run(main)