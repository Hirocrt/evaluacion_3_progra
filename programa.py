from getpass import getpass
from models.usuario import Usuario
from models.indicador import Indicador


def pedir_texto(mensaje):
    return input(mensaje).strip()


def mostrar_menu_principal():
    print("\n===== MENÚ PRINCIPAL =====")
    print("1. Registrarse")
    print("2. Iniciar sesión")
    print("3. Salir")


def mostrar_menu_consultas(usuario):
    print("\n===== MENÚ DE CONSULTAS (usuario:", usuario.nombre_usuario + ") =====")
    print("1. Consultar un indicador")
    print("2. Ver mi historial")
    print("3. Cerrar sesión")


def menu_registrarse():
    print("\n--- REGISTRO DE USUARIO ---")
    nombre = pedir_texto("Nombre de usuario: ")
    contrasena = getpass("Contraseña: ")
    confirmacion = getpass("Repite la contraseña: ")

    if contrasena != confirmacion:
        print("Las contraseñas no coinciden.")
        return

    usuario = Usuario()
    usuario.registrar_usuario(nombre, contrasena)


def menu_iniciar_sesion():
    print("\n--- INICIAR SESIÓN ---")
    for intento in range(1, 4):
        nombre = pedir_texto("Usuario: ")
        contrasena = getpass("Contraseña: ")

        usuario = Usuario()
        if usuario.iniciar_sesion(nombre, contrasena):
            return usuario

        print("Intento", intento, "de 3.")

    print("Demasiados intentos fallidos. Volviendo al menú principal.")
    return None


def menu_consultar_indicador(usuario):
    # Solo usuarios autenticados pueden consultar la API
    if usuario is None or usuario.nombre_usuario == "":
        print("Debes iniciar sesión para consultar indicadores.")
        return

    print("\nIndicadores disponibles:", ", ".join(Indicador.INDICADORES_PERMITIDOS))
    codigo = pedir_texto("Indicador: ").lower()

    indicador = Indicador()
    if not indicador.validar_indicador(codigo):
        print("Indicador no válido. Elige uno de la lista.")
        return

    if indicador.obtener_desde_api(codigo):
        indicador.mostrar()
        if indicador.insertar(usuario.nombre_usuario):
            print("Consulta guardada en tu historial.")


def menu_ver_historial(usuario):
    if usuario is None or usuario.nombre_usuario == "":
        print("Debes iniciar sesión para ver el historial.")
        return

    indicador = Indicador()
    filas = indicador.obtener_historial(usuario.nombre_usuario)

    if filas is None:
        return
    if len(filas) == 0:
        print("Aún no tienes consultas guardadas.")
        return

    print("\n--- TUS ÚLTIMAS CONSULTAS ---")
    for fila in filas:
        fecha_valor = indicador.formatear_fecha(fila[4])
        print(fila[1], "|", fila[3], fila[2], "| fecha del valor:", fecha_valor,
              "| consultado el:", fila[5])


def menu_consultas(usuario):
    sesion_activa = True
    while sesion_activa:
        mostrar_menu_consultas(usuario)
        opcion = pedir_texto("Elige una opción: ")

        if opcion == "1":
            menu_consultar_indicador(usuario)
        elif opcion == "2":
            menu_ver_historial(usuario)
        elif opcion == "3":
            print("Sesión cerrada.")
            sesion_activa = False
        else:
            print("Opción no válida.")


def main():
    salir = False
    while not salir:
        mostrar_menu_principal()
        opcion = pedir_texto("Elige una opción: ")

        if opcion == "1":
            menu_registrarse()
        elif opcion == "2":
            usuario = menu_iniciar_sesion()
            if usuario is not None:
                menu_consultas(usuario)
        elif opcion == "3":
            print("xau xau.")
            salir = True
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")