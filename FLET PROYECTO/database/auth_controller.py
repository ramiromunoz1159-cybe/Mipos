# database/auth_controller.py

from database.conexion import get_connection


def verificar_login(usuario: str, contrasena: str):

    conexion = get_connection()

    if conexion is None:
        return None

    try:

        cursor = conexion.cursor(dictionary=True)

        query = """
            SELECT
                id,
                usuario,
                nombre,
                rol
            FROM usuarios
            WHERE usuario = %s
              AND contrasena = %s
              AND activo = 1
        """

        cursor.execute(query, (usuario.strip(), contrasena.strip()))

        resultado = cursor.fetchone()

        return resultado

    except Exception as e:

        print(f"❌ Error en verificar_login: {e}")

        return None

    finally:

        cursor.close()
        conexion.close()