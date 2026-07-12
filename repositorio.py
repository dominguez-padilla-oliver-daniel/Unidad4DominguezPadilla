# repositorio.py
# Capa de acceso a datos: CRUD para 4 tablas (clientes, relojes, usuarios, ventas)
# Ventas tiene 3 llaves foráneas: id_cliente, id_usuario, id_reloj
# Maneja excepciones personalizadas para errores de integridad referencial

from abc import ABC, abstractmethod
import pymysql
from pymysql import Error
from configuracion import (
    CONFIGURACION_BD,
    TABLA_CLIENTES, TABLA_RELOJES, TABLA_USUARIOS, TABLA_VENTAS
)
from modelos import Cliente, Reloj, Usuario, Venta
# Importamos las excepciones personalizadas (debes tener el archivo excepciones_repositorio.py)
from excepciones_repositorio import (
    ClaveForaneaInvalidaError,
    RegistroEnUsoError,
    ConexionFallidaError
)


# ─── CLASE BASE ───
class RepositorioBaseMySQL(ABC):
    def __init__(self):
        self._conexion = None
        self._conectar()
        self._crear_tabla()

    def _conectar(self):
        try:
            self._conexion = pymysql.connect(**CONFIGURACION_BD, cursorclass=pymysql.cursors.DictCursor)
            print(f"✅ {self.__class__.__name__}: conexión exitosa.")
        except Error as e:
            print(f"❌ {self.__class__.__name__}: error al conectar: {e}")
            raise ConexionFallidaError(str(e))

    @abstractmethod
    def _crear_tabla(self):
        pass

    def cerrar(self):
        if self._conexion and self._conexion.open:
            self._conexion.close()
            print(f"🔌 {self.__class__.__name__}: conexión cerrada.")


# ─── CLIENTES ───
class IRepositorioCliente(ABC):
    @abstractmethod
    def crear(self, cliente: Cliente) -> bool:
        pass

    @abstractmethod
    def leer_todos(self) -> list:
        pass

    @abstractmethod
    def actualizar(self, cliente: Cliente) -> bool:
        pass

    @abstractmethod
    def eliminar(self, id_cliente: int) -> bool:
        pass


class RepositorioClienteMySQL(RepositorioBaseMySQL, IRepositorioCliente):
    def _crear_tabla(self):
        if not self._conexion:
            return
        sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLA_CLIENTES} (
                id_cliente INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                telefono VARCHAR(20) NOT NULL,
                email VARCHAR(100) NOT NULL,
                direccion VARCHAR(200)
            ) ENGINE=InnoDB
        """
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            self._conexion.commit()
            print(f"✅ Tabla '{TABLA_CLIENTES}' lista.")
        except Error as e:
            print(f"❌ Error al crear tabla '{TABLA_CLIENTES}': {e}")

    def crear(self, cliente: Cliente) -> bool:
        if not self._conexion:
            return False
        sql = f"INSERT INTO {TABLA_CLIENTES} (nombre, telefono, email, direccion) VALUES (%s, %s, %s, %s)"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (cliente.nombre, cliente.telefono, cliente.email, cliente.direccion))
            self._conexion.commit()
            cliente.id_cliente = cursor.lastrowid
            print(f"✅ Cliente '{cliente.nombre}' creado con ID {cliente.id_cliente}.")
            return True
        except Error as e:
            print(f"❌ Error al crear cliente: {e}")
            return False

    def leer_todos(self) -> list:
        if not self._conexion:
            return []
        sql = f"SELECT * FROM {TABLA_CLIENTES} ORDER BY nombre"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            return [Cliente(**f) for f in filas]
        except Error as e:
            print(f"❌ Error al leer clientes: {e}")
            return []

    def actualizar(self, cliente: Cliente) -> bool:
        if not self._conexion:
            return False
        sql = f"UPDATE {TABLA_CLIENTES} SET nombre=%s, telefono=%s, email=%s, direccion=%s WHERE id_cliente=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (cliente.nombre, cliente.telefono, cliente.email, cliente.direccion, cliente.id_cliente))
            self._conexion.commit()
            print(f"✅ Cliente ID {cliente.id_cliente} actualizado.")
            return True
        except Error as e:
            print(f"❌ Error al actualizar cliente: {e}")
            return False

    def eliminar(self, id_cliente: int) -> bool:
        if not self._conexion:
            return False
        sql = f"DELETE FROM {TABLA_CLIENTES} WHERE id_cliente=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (id_cliente,))
            self._conexion.commit()
            print(f"✅ Cliente ID {id_cliente} eliminado.")
            return True
        except Error as e:
            if e.args[0] == 1451:
                raise RegistroEnUsoError("cliente", id_cliente)  # o "reloj" o "usuario"
            print(f"❌ Error al eliminar: {e}")
            return False


# ─── RELOJES ───
class IRepositorioReloj(ABC):
    @abstractmethod
    def crear(self, reloj: Reloj) -> bool:
        pass

    @abstractmethod
    def leer_todos(self) -> list:
        pass

    @abstractmethod
    def actualizar(self, reloj: Reloj) -> bool:
        pass

    @abstractmethod
    def eliminar(self, id_reloj: int) -> bool:
        pass


class RepositorioRelojMySQL(RepositorioBaseMySQL, IRepositorioReloj):
    def _crear_tabla(self):
        if not self._conexion:
            return
        sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLA_RELOJES} (
                id_reloj INT AUTO_INCREMENT PRIMARY KEY,
                modelo VARCHAR(100) NOT NULL,
                marca VARCHAR(60) NOT NULL,
                precio DECIMAL(10,2) NOT NULL,
                stock INT NOT NULL DEFAULT 0
            ) ENGINE=InnoDB
        """
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            self._conexion.commit()
            print(f"✅ Tabla '{TABLA_RELOJES}' lista.")
        except Error as e:
            print(f"❌ Error al crear tabla '{TABLA_RELOJES}': {e}")

    def crear(self, reloj: Reloj) -> bool:
        if not self._conexion:
            return False
        sql = f"INSERT INTO {TABLA_RELOJES} (modelo, marca, precio, stock) VALUES (%s, %s, %s, %s)"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (reloj.modelo, reloj.marca, reloj.precio, reloj.stock))
            self._conexion.commit()
            reloj.id_reloj = cursor.lastrowid
            print(f"✅ Reloj '{reloj.modelo}' creado con ID {reloj.id_reloj}.")
            return True
        except Error as e:
            print(f"❌ Error al crear reloj: {e}")
            return False

    def leer_todos(self) -> list:
        if not self._conexion:
            return []
        sql = f"SELECT * FROM {TABLA_RELOJES} ORDER BY marca, modelo"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            return [Reloj(**f) for f in filas]
        except Error as e:
            print(f"❌ Error al leer relojes: {e}")
            return []

    def actualizar(self, reloj: Reloj) -> bool:
        if not self._conexion:
            return False
        sql = f"UPDATE {TABLA_RELOJES} SET modelo=%s, marca=%s, precio=%s, stock=%s WHERE id_reloj=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (reloj.modelo, reloj.marca, reloj.precio, reloj.stock, reloj.id_reloj))
            self._conexion.commit()
            print(f"✅ Reloj ID {reloj.id_reloj} actualizado.")
            return True
        except Error as e:
            print(f"❌ Error al actualizar reloj: {e}")
            return False

    def eliminar(self, id_reloj: int) -> bool:
        if not self._conexion:
            return False
        sql = f"DELETE FROM {TABLA_RELOJES} WHERE id_reloj=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (id_reloj,))
            self._conexion.commit()
            print(f"✅ Reloj ID {id_reloj} eliminado.")
            return True
        except Error as e:
            if e.args[0] == 1451:
                raise RegistroEnUsoError("reloj", id_reloj)  # o "reloj" o "usuario"
            print(f"❌ Error al eliminar: {e}")
            return False


# ─── USUARIOS ───
class IRepositorioUsuario(ABC):
    @abstractmethod
    def crear(self, usuario: Usuario) -> bool:
        pass

    @abstractmethod
    def leer_todos(self) -> list:
        pass

    @abstractmethod
    def actualizar(self, usuario: Usuario) -> bool:
        pass

    @abstractmethod
    def eliminar(self, id_usuario: int) -> bool:
        pass


class RepositorioUsuarioMySQL(RepositorioBaseMySQL, IRepositorioUsuario):
    def _crear_tabla(self):
        if not self._conexion:
            return
        sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLA_USUARIOS} (
                id_usuario INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                usuario VARCHAR(50) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                rol VARCHAR(20) NOT NULL
            ) ENGINE=InnoDB
        """
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            self._conexion.commit()
            print(f"✅ Tabla '{TABLA_USUARIOS}' lista.")
        except Error as e:
            print(f"❌ Error al crear tabla '{TABLA_USUARIOS}': {e}")

    def crear(self, usuario: Usuario) -> bool:
        if not self._conexion:
            return False
        sql = f"INSERT INTO {TABLA_USUARIOS} (nombre, usuario, password_hash, rol) VALUES (%s, %s, %s, %s)"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (usuario.nombre, usuario.usuario, usuario.password_hash, usuario.rol))
            self._conexion.commit()
            usuario.id_usuario = cursor.lastrowid
            print(f"✅ Usuario '{usuario.usuario}' creado con ID {usuario.id_usuario}.")
            return True
        except Error as e:
            print(f"❌ Error al crear usuario: {e}")
            return False

    def leer_todos(self) -> list:
        if not self._conexion:
            return []
        sql = f"SELECT * FROM {TABLA_USUARIOS} ORDER BY nombre"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            return [Usuario(**f) for f in filas]
        except Error as e:
            print(f"❌ Error al leer usuarios: {e}")
            return []

    def actualizar(self, usuario: Usuario) -> bool:
        if not self._conexion:
            return False
        sql = f"UPDATE {TABLA_USUARIOS} SET nombre=%s, usuario=%s, password_hash=%s, rol=%s WHERE id_usuario=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (usuario.nombre, usuario.usuario, usuario.password_hash, usuario.rol, usuario.id_usuario))
            self._conexion.commit()
            print(f"✅ Usuario ID {usuario.id_usuario} actualizado.")
            return True
        except Error as e:
            print(f"❌ Error al actualizar usuario: {e}")
            return False

    def eliminar(self, id_usuario: int) -> bool:
        if not self._conexion:
            return False
        sql = f"DELETE FROM {TABLA_USUARIOS} WHERE id_usuario=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (id_usuario,))
            self._conexion.commit()
            print(f"✅ Usuario ID {id_usuario} eliminado.")
            return True
        except Error as e:
            if e.args[0] == 1451:
                raise RegistroEnUsoError("usuario", id_usuario)  # o "reloj" o "usuario"
            print(f"❌ Error al eliminar: {e}")
            return False


# ─── VENTAS ───
class IRepositorioVenta(ABC):
    @abstractmethod
    def crear(self, venta: Venta) -> bool:
        pass

    @abstractmethod
    def leer_todos(self) -> list:
        pass

    @abstractmethod
    def actualizar(self, venta: Venta) -> bool:
        pass

    @abstractmethod
    def eliminar(self, id_venta: int) -> bool:
        pass


class RepositorioVentaMySQL(RepositorioBaseMySQL, IRepositorioVenta):
    def _crear_tabla(self):
        if not self._conexion:
            return
        sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLA_VENTAS} (
                id_venta INT AUTO_INCREMENT PRIMARY KEY,
                id_cliente INT NOT NULL,
                id_usuario INT NOT NULL,
                id_reloj INT NOT NULL,
                fecha DATETIME NOT NULL,
                total DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (id_cliente) REFERENCES {TABLA_CLIENTES}(id_cliente) ON DELETE RESTRICT,
                FOREIGN KEY (id_usuario) REFERENCES {TABLA_USUARIOS}(id_usuario) ON DELETE RESTRICT,
                FOREIGN KEY (id_reloj)   REFERENCES {TABLA_RELOJES}(id_reloj) ON DELETE RESTRICT
            ) ENGINE=InnoDB
        """
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            self._conexion.commit()
            print(f"✅ Tabla '{TABLA_VENTAS}' lista.")
        except Error as e:
            if e.args[0] == 1452:
                raise ClaveForaneaInvalidaError(f"cliente, usuario o reloj no existen ({e})")
            print(f"❌ Error al crear venta: {e}")
            return False  
        
    def crear(self, venta: Venta) -> bool:
        if not self._conexion:
            return False
        sql = f"INSERT INTO {TABLA_VENTAS} (id_cliente, id_usuario, id_reloj, fecha, total) VALUES (%s, %s, %s, %s, %s)"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (venta.id_cliente, venta.id_usuario, venta.id_reloj, venta.fecha, venta.total))
            self._conexion.commit()
            venta.id_venta = cursor.lastrowid
            print(f"✅ Venta #{venta.id_venta} creada.")
            return True
        except Error as e:
            # Error 1452: Foreign key constraint fails (algún ID no existe)
            if e.args[0] == 1452:
                raise ClaveForaneaInvalidaError(f"cliente, usuario o reloj no existen ({e})")
            print(f"❌ Error al crear venta: {e}")
            return False

    def leer_todos(self) -> list:
        """
        Devuelve todas las ventas con los NOMBRES de cliente, usuario y reloj
        mediante JOIN con las tres tablas padre.
        Los nombres se asignan como atributos adicionales al objeto Venta.
        """
        if not self._conexion:
            return []
        sql = f"""
            SELECT v.id_venta, v.id_cliente, v.id_usuario, v.id_reloj, v.fecha, v.total,
                   c.nombre AS nombre_cliente,
                   u.nombre AS nombre_usuario,
                   r.modelo AS nombre_reloj
            FROM {TABLA_VENTAS} v
            JOIN {TABLA_CLIENTES} c ON v.id_cliente = c.id_cliente
            JOIN {TABLA_USUARIOS} u ON v.id_usuario = u.id_usuario
            JOIN {TABLA_RELOJES} r ON v.id_reloj = r.id_reloj
            ORDER BY v.id_venta DESC
        """
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
            ventas = []
            for f in filas:
                # Creamos el objeto Venta con los campos básicos
                venta = Venta(
                    id_venta=f['id_venta'],
                    id_cliente=f['id_cliente'],
                    id_usuario=f['id_usuario'],
                    id_reloj=f['id_reloj'],
                    fecha=f['fecha'],
                    total=float(f['total'])
                )
                # Asignamos los nombres como atributos adicionales (para mostrar en la interfaz)
                venta.nombre_cliente = f['nombre_cliente']
                venta.nombre_usuario = f['nombre_usuario']
                venta.nombre_reloj = f['nombre_reloj']
                ventas.append(venta)
            return ventas
        except Error as e:
            print(f"❌ Error al leer ventas: {e}")
            return []

    def actualizar(self, venta: Venta) -> bool:
        if not self._conexion:
            return False
        sql = f"""
            UPDATE {TABLA_VENTAS}
            SET id_cliente=%s, id_usuario=%s, id_reloj=%s, fecha=%s, total=%s
            WHERE id_venta=%s
        """
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (
                venta.id_cliente,
                venta.id_usuario,
                venta.id_reloj,
                venta.fecha,
                venta.total,
                venta.id_venta
            ))
            self._conexion.commit()
            print(f"✅ Venta #{venta.id_venta} actualizada.")
            return True
        except Error as e:
            if e.args[0] == 1452:
                raise ClaveForaneaInvalidaError(f"cliente, usuario o reloj no existen ({e})")
            print(f"❌ Error al actualizar venta: {e}")
            return False

    def eliminar(self, id_venta: int) -> bool:
        if not self._conexion:
            return False
        sql = f"DELETE FROM {TABLA_VENTAS} WHERE id_venta=%s"
        try:
            cursor = self._conexion.cursor()
            cursor.execute(sql, (id_venta,))
            self._conexion.commit()
            print(f"✅ Venta #{id_venta} eliminada.")
            return True
        except Error as e:
            print(f"❌ Error al eliminar venta: {e}")
            return False