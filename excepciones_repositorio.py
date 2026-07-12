# excepciones_repositorio.py
# Excepciones personalizadas para la capa de acceso a datos

class ErrorRepositorio(Exception):
    """Clase base para todos los errores de la capa de datos."""
    pass


class ConexionFallidaError(ErrorRepositorio):
    """Se lanza cuando no se puede conectar a la base de datos."""
    def __init__(self, detalle: str):
        super().__init__(f"No se pudo conectar a la base de datos: {detalle}")


class ClaveForaneaInvalidaError(ErrorRepositorio):
    """Se lanza al insertar/actualizar con un ID de FK que no existe (error MySQL 1452)."""
    def __init__(self, detalle: str):
        super().__init__(f"Llave foránea inválida: {detalle}")


class RegistroEnUsoError(ErrorRepositorio):
    """Se lanza al eliminar un registro padre referenciado por otra tabla (error MySQL 1451)."""
    def __init__(self, entidad: str, id_usado: int):
        super().__init__(f"No se puede eliminar {entidad} (id {id_usado}): está en uso por otra tabla.")