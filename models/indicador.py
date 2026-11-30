import requests
import oracledb
from datetime import datetime
from models.conexion_bd import ConexionBD


class Indicador:

    INDICADORES_PERMITIDOS = ["dolar", "euro", "uf", "utm", "ipc"]
    URL_BASE = "https://findic.cl/api/"
    TIEMPO_ESPERA = 10

    def __init__(self):
        self.codigo = ""
        self.nombre = ""
        self.unidad_medida = ""
        self.valor = 0.0
        self.fecha = ""


    def validar_indicador(self, codigo):
        return codigo.strip().lower() in self.INDICADORES_PERMITIDOS

    def normalizar_fecha_api(self, texto_fecha):
        """Deja la fecha de la API como AAAA-MM-DD (por si viene con hora)."""
        solo_fecha = str(texto_fecha)[:10]
        fecha = datetime.strptime(solo_fecha, "%Y-%m-%d")
        return fecha.strftime("%Y-%m-%d")

    def formatear_fecha(self, fecha_iso):
        """Convierte AAAA-MM-DD a DD-MM-AAAA para mostrar al usuario."""
        try:
            return datetime.strptime(fecha_iso, "%Y-%m-%d").strftime("%d-%m-%Y")
        except ValueError:
            return fecha_iso


    def obtener_desde_api(self, codigo):
        """Consulta findic.cl y deja en el objeto el valor más reciente del indicador."""
        if not self.validar_indicador(codigo):
            print("Indicador no permitido.")
            return False

        url = self.URL_BASE + codigo.strip().lower()
        respuesta = None

        try:
            respuesta = requests.get(url, timeout=self.TIEMPO_ESPERA)
            respuesta.raise_for_status()
            datos = respuesta.json()

            codigo_api = str(datos["codigo"])
            nombre = str(datos["nombre"])
            unidad = str(datos["unidad_medida"])
            serie = datos["serie"]

            if len(serie) == 0:
                print("El servicio no entregó valores para este indicador.")
                return False

            # Buscar el registro con la fecha más reciente
            elegido = None
            mejor_fecha = ""
            for item in serie:
                fecha_item = self.normalizar_fecha_api(item["fecha"])
                if fecha_item > mejor_fecha:
                    mejor_fecha = fecha_item
                    elegido = item

            valor = round(float(elegido["valor"]), 2)
            if abs(valor) >= 10000000000:
                print("El valor recibido está fuera del rango permitido.")
                return False

            self.codigo = codigo_api
            self.nombre = nombre[:100]
            self.unidad_medida = unidad[:30]
            self.valor = valor
            self.fecha = mejor_fecha
            return True

        except requests.exceptions.Timeout:
            print("El servicio tardó demasiado en responder. Intenta nuevamente.")
        except requests.exceptions.HTTPError:
            if respuesta is not None and respuesta.status_code == 404:
                print("No se encontró el indicador en el servicio (error 404).")
            elif respuesta is not None and respuesta.status_code >= 500:
                print("El servicio externo tiene problemas (error del servidor). Intenta más tarde.")
            else:
                print("El servicio rechazó la consulta.")
        except requests.exceptions.ConnectionError:
            print("No hay conexión con el servicio. Revisa tu internet.")
        except (ValueError, KeyError, TypeError):
            print("Los datos recibidos del servicio no tienen el formato esperado.")
        except requests.exceptions.RequestException:
            print("Ocurrió un error al consultar el servicio externo.")
        finally:
            if respuesta is not None:
                respuesta.close()

        return False

    def mostrar(self):
        print("\n----- RESULTADO -----")
        print("Indicador :", self.nombre, "(" + self.codigo + ")")
        print("Valor     :", self.valor, self.unidad_medida)
        print("Fecha     :", self.formatear_fecha(self.fecha))
        print("---------------------")


    def insertar(self, usuario_consulta):
        c = ConexionBD()
        if c.conexion is None:
            return False

        try:
            sql = """INSERT INTO historial_indicadores
                        (codigo_indicador, nombre_indicador, unidad_medida,
                         valor, fecha_indicador, usuario_consulta)
                     VALUES (:codigo, :nombre, :unidad, :valor, :fecha, :usuario)"""
            c.cursor.execute(sql, {
                "codigo": self.codigo,
                "nombre": self.nombre,
                "unidad": self.unidad_medida,
                "valor": self.valor,
                "fecha": self.fecha,
                "usuario": usuario_consulta
            })
            c.conexion.commit()
            return True
        except oracledb.DatabaseError:
            c.conexion.rollback()
            print("No se pudo guardar la consulta en la base de datos.")
            return False
        finally:
            c.cursor.close()
            c.conexion.close()

    def obtener_historial(self, usuario_consulta):
        c = ConexionBD()
        if c.conexion is None:
            return None

        try:
            sql = """SELECT codigo_indicador, nombre_indicador, unidad_medida, valor,
                            fecha_indicador, TO_CHAR(fecha_registro, 'DD-MM-YYYY HH24:MI')
                     FROM historial_indicadores
                     WHERE usuario_consulta = :usuario
                     ORDER BY id_consulta DESC
                     FETCH FIRST 20 ROWS ONLY"""
            c.cursor.execute(sql, {"usuario": usuario_consulta})
            return c.cursor.fetchall()
        except oracledb.DatabaseError:
            print("No se pudo leer el historial desde la base de datos.")
            return None
        finally:
            c.cursor.close()
            c.conexion.close()