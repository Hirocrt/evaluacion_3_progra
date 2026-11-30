import bcrypt
import oracledb
from models.conexion_bd import ConexionBD


class Usuario:

    def __init__(self, nombre_usuario=""):
        self.nombre_usuario = nombre_usuario

    def validar_datos(self, nombre_usuario, contrasena):
        if nombre_usuario.strip() == "" or contrasena.strip() == "":
            print("El usuario y la contraseña no pueden estar vacíos.")
            return False

        nombre_usuario = nombre_usuario.strip()
        if len(nombre_usuario) < 4 or len(nombre_usuario) > 50:
            print("El usuario debe tener entre 4 y 50 caracteres.")
            return False

        if not nombre_usuario.replace("_", "").isalnum():
            print("El usuario solo puede tener letras, números y guion bajo (_).")
            return False

        if len(contrasena) < 4:
            print("La contraseña debe tener al menos 4 caracteres.")
            return False

        if len(contrasena.encode("utf-8")) > 72:
            print("La contraseña es demasiado larga (máximo 72 caracteres).")
            return False

        return True

    def encriptar(self, contrasena):
        hash_bytes = bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt())
        return hash_bytes.decode("utf-8")

    def verificar_contrasena(self, contrasena, hash_guardado):
        try:
            return bcrypt.checkpw(contrasena.encode("utf-8"), hash_guardado.encode("utf-8"))
        except ValueError:
            return False

    def existe_usuario(self, nombre_usuario):
        c = ConexionBD()
        if c.conexion is None:
            return None

        try:
            sql = "SELECT COUNT(*) FROM usuarios WHERE nombre_usuario = :nombre"
            c.cursor.execute(sql, {"nombre": nombre_usuario})
            cantidad = c.cursor.fetchone()[0]
            return cantidad > 0
        except oracledb.DatabaseError:
            print("Error al acceder a la base de datos. Intenta nuevamente más tarde.")
            return None
        finally:
            c.cursor.close()
            c.conexion.close()

    def registrar_usuario(self, nombre_usuario, contrasena):
        if not self.validar_datos(nombre_usuario, contrasena):
            return False

        nombre_usuario = nombre_usuario.strip().lower()

        existe = self.existe_usuario(nombre_usuario)
        if existe is None:
            return False
        if existe:
            print("Ese nombre de usuario ya está registrado.")
            return False

        contrasena_hash = self.encriptar(contrasena)

        c = ConexionBD()
        if c.conexion is None:
            return False

        try:
            sql = """INSERT INTO usuarios (nombre_usuario, contrasena_hash)
                     VALUES (:nombre, :hash)"""
            c.cursor.execute(sql, {"nombre": nombre_usuario, "hash": contrasena_hash})
            c.conexion.commit()
            print("Usuario registrado correctamente.")
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo registrar el usuario. Intenta nuevamente más tarde.")
            return False
        finally:
            c.cursor.close()
            c.conexion.close()

    def iniciar_sesion(self, nombre_usuario, contrasena):
        if nombre_usuario.strip() == "" or contrasena.strip() == "":
            print("El usuario y la contraseña no pueden estar vacíos.")
            return False

        nombre_usuario = nombre_usuario.strip().lower()

        c = ConexionBD()
        if c.conexion is None:
            return False

        try:
            sql = "SELECT contrasena_hash FROM usuarios WHERE nombre_usuario = :nombre"
            c.cursor.execute(sql, {"nombre": nombre_usuario})
            fila = c.cursor.fetchone()

            # Mismo mensaje si el usuario no existe o la clave es incorrecta
            if fila is None:
                print("Usuario o contraseña incorrectos.")
                return False

            if self.verificar_contrasena(contrasena, fila[0]):
                self.nombre_usuario = nombre_usuario
                print("Inicio de sesión exitoso. Bienvenido/a,", nombre_usuario)
                return True

            print("Usuario o contraseña incorrectos.")
            return False
        except oracledb.DatabaseError:
            print("Error al acceder a la base de datos. Intenta nuevamente más tarde.")
            return False
        finally:
            c.cursor.close()
            c.conexion.close()