# configuracion.py
# Datos de conexión a la base de datos MySQL

CONFIGURACION_BD = {
    "host":     "localhost",
    "user":     "root",
    "password": "123",
    "database": "Hware",
    "port":     3306,
    "charset":  "utf8mb4"
}

# Tablas originales
TABLA_CLIENTES = "clientes"
TABLA_RELOJES  = "relojes"
TABLA_USUARIOS = "usuarios"
TABLA_VENTAS   = "ventas"

# Nuevas tablas (2da práctica U3)
TABLA_CATEGORIAS  = "categorias"
TABLA_PROVEEDORES = "proveedores"
TABLA_PRODUCTOS   = "productos"