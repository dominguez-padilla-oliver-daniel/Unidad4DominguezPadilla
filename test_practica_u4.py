# test_practica_u4.py
# Pruebas unitarias para el CRUD de la práctica U4 (Relojería)
# Ejecutar con: python -m unittest test_practica_u4.py -v

import unittest
from datetime import datetime
from modelos import Cliente, Reloj, Usuario, Venta
from repositorio import (
    RepositorioClienteMySQL,
    RepositorioRelojMySQL,
    RepositorioUsuarioMySQL,
    RepositorioVentaMySQL
)


class TestPracticaU4(unittest.TestCase):
    """Suite de pruebas para Clientes, Relojes, Usuarios y Ventas."""

    def setUp(self):
        """Crea registros de prueba antes de cada test."""
        self.repo_cli = RepositorioClienteMySQL()
        self.repo_rel = RepositorioRelojMySQL()
        self.repo_usr = RepositorioUsuarioMySQL()
        self.repo_vent = RepositorioVentaMySQL()

        # Crear un cliente de prueba
        self.cliente = Cliente(
            nombre="Test Cliente",
            telefono="123456789",
            email="test@cliente.com",
            direccion="Calle Falsa 123"
        )
        self.repo_cli.crear(self.cliente)

        # Crear un reloj de prueba
        self.reloj = Reloj(
            modelo="Test Modelo",
            marca="Test Marca",
            precio=99.99,
            stock=10
        )
        self.repo_rel.crear(self.reloj)

        # Crear un usuario de prueba
        self.usuario = Usuario(
            nombre="Test Usuario",
            usuario="testuser",
            password_hash="hash123",
            rol="vendedor"
        )
        self.repo_usr.crear(self.usuario)

        # Lista para guardar IDs de ventas creadas y limpiarlas después
        self.ids_ventas = []

    def tearDown(self):
        """Limpia los registros de prueba después de cada test."""
        # Eliminar ventas primero (tabla hija)
        for id_venta in self.ids_ventas:
            try:
                self.repo_vent.eliminar(id_venta)
            except:
                pass

        # Eliminar padre (reloj, cliente, usuario)
        self.repo_rel.eliminar(self.reloj.id_reloj)
        self.repo_cli.eliminar(self.cliente.id_cliente)
        self.repo_usr.eliminar(self.usuario.id_usuario)

    # ─── PRUEBAS DE CLIENTES ───
    def test_crear_cliente(self):
        """Verifica que se puede crear un cliente correctamente."""
        nuevo = Cliente(
            nombre="Cliente Prueba",
            telefono="987654321",
            email="prueba@mail.com",
            direccion="Av. Siempre Viva"
        )
        self.repo_cli.crear(nuevo)
        self.assertIsNotNone(nuevo.id_cliente)
        # Limpiar
        self.repo_cli.eliminar(nuevo.id_cliente)

    def test_leer_clientes(self):
        """Verifica que leer_todos devuelve una lista no vacía."""
        clientes = self.repo_cli.leer_todos()
        self.assertGreaterEqual(len(clientes), 1)

    # ─── PRUEBAS DE RELOJES ───
    def test_crear_reloj(self):
        """Verifica que se puede crear un reloj correctamente."""
        nuevo = Reloj(
            modelo="Reloj Prueba",
            marca="Marca Test",
            precio=150.00,
            stock=5
        )
        self.repo_rel.crear(nuevo)
        self.assertIsNotNone(nuevo.id_reloj)
        self.repo_rel.eliminar(nuevo.id_reloj)

    def test_leer_relojes(self):
        """Verifica que leer_todos de relojes devuelve lista."""
        relojes = self.repo_rel.leer_todos()
        self.assertGreaterEqual(len(relojes), 1)

    # ─── PRUEBAS DE USUARIOS ───
    def test_crear_usuario(self):
        """Verifica que se puede crear un usuario correctamente."""
        nuevo = Usuario(
            nombre="Usuario Prueba",
            usuario="prueba",
            password_hash="hash456",
            rol="admin"
        )
        self.repo_usr.crear(nuevo)
        self.assertIsNotNone(nuevo.id_usuario)
        self.repo_usr.eliminar(nuevo.id_usuario)

    def test_leer_usuarios(self):
        """Verifica que leer_todos de usuarios devuelve lista."""
        usuarios = self.repo_usr.leer_todos()
        self.assertGreaterEqual(len(usuarios), 1)

    # ─── PRUEBAS DE VENTAS (con 2 FK) ───
    def test_crear_venta_valida(self):
        """Crea una venta con cliente y usuario existentes."""
        venta = Venta(
            id_cliente=self.cliente.id_cliente,
            id_usuario=self.usuario.id_usuario,
            fecha=datetime.now(),
            total=250.00
        )
        self.repo_vent.crear(venta)
        self.ids_ventas.append(venta.id_venta)
        self.assertIsNotNone(venta.id_venta)

    def test_leer_ventas(self):
        """Verifica que leer_todos de ventas devuelve lista."""
        ventas = self.repo_vent.leer_todos()
        self.assertIsInstance(ventas, list)

    def test_actualizar_venta(self):
        """Actualiza el total de una venta existente."""
        venta = Venta(
            id_cliente=self.cliente.id_cliente,
            id_usuario=self.usuario.id_usuario,
            fecha=datetime.now(),
            total=100.00
        )
        self.repo_vent.crear(venta)
        self.ids_ventas.append(venta.id_venta)

        venta.total = 200.00
        self.repo_vent.actualizar(venta)

        # Verificar que se actualizó (releer todas y buscar)
        ventas = self.repo_vent.leer_todos()
        encontrada = next((v for v in ventas if v.id_venta == venta.id_venta), None)
        self.assertIsNotNone(encontrada)
        self.assertEqual(encontrada.total, 200.00)

    def test_eliminar_venta(self):
        """Elimina una venta y verifica que ya no está."""
        venta = Venta(
            id_cliente=self.cliente.id_cliente,
            id_usuario=self.usuario.id_usuario,
            fecha=datetime.now(),
            total=50.00
        )
        self.repo_vent.crear(venta)
        self.repo_vent.eliminar(venta.id_venta)

        ventas = self.repo_vent.leer_todos()
        ids = [v.id_venta for v in ventas]
        self.assertNotIn(venta.id_venta, ids)


if __name__ == "__main__":
    unittest.main(verbosity=2)