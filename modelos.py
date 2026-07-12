# modelos.py
# Modelos de datos: 7 entidades

class Cliente:
    def __init__(self, nombre: str, telefono: str, email: str, direccion: str, id_cliente: int = None):
        self.id_cliente = id_cliente
        self.nombre = nombre
        self.telefono = telefono
        self.email = email
        self.direccion = direccion

    def __str__(self): return f"[{self.id_cliente}] {self.nombre} - {self.telefono}"
    def __repr__(self): return f"Cliente(id={self.id_cliente}, nombre='{self.nombre}')"

class Reloj:
    def __init__(self, modelo: str, marca: str, precio: float, stock: int, id_reloj: int = None):
        self.id_reloj = id_reloj
        self.modelo = modelo
        self.marca = marca
        self.precio = precio
        self.stock = stock

    def valor_total(self) -> float: return self.precio * self.stock
    def hay_stock(self) -> bool: return self.stock > 0
    def __str__(self): return f"[{self.id_reloj}] {self.marca} {self.modelo} - ${self.precio:.2f} ({self.stock} u.)"
    def __repr__(self): return f"Reloj(id={self.id_reloj}, modelo='{self.modelo}')"

class Usuario:
    def __init__(self, nombre: str, usuario: str, password_hash: str, rol: str, id_usuario: int = None):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.usuario = usuario
        self.password_hash = password_hash
        self.rol = rol

    def es_admin(self) -> bool: return self.rol.lower() == "admin"
    def __str__(self): return f"[{self.id_usuario}] {self.nombre} (@{self.usuario}) - {self.rol}"
    def __repr__(self): return f"Usuario(id={self.id_usuario}, usuario='{self.usuario}')"

class Venta:
    def __init__(self, id_cliente: int, id_usuario: int, id_reloj: int, fecha, total: float, id_venta: int = None):
        self.id_venta = id_venta
        self.id_cliente = id_cliente
        self.id_usuario = id_usuario
        self.id_reloj = id_reloj          
        self.fecha = fecha
        self.total = total

    def __str__(self): return f"Venta #{self.id_venta} - Cliente {self.id_cliente} - ${self.total:.2f}"
    def __repr__(self): return f"Venta(id={self.id_venta}, total={self.total})"

