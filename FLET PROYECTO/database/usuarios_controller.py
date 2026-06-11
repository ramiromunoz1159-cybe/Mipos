from database.conexion import get_connection


def obtener_usuarios():
    conexion = get_connection()
    if conexion is None:
        return []
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre, usuario, rol, estado FROM usuarios WHERE activo = 1")
        usuarios = cursor.fetchall()
        return usuarios
    except Exception as e:
        print(f"Error en obtener_usuarios: {e}")
        return []
    finally:
        cursor.close()
        conexion.close()


def agregar_usuario(nombre, usuario, contrasena, rol, estado):
    conexion = get_connection()
    if conexion is None:
        return False
    try:
        cursor = conexion.cursor()
        cursor.execute("""
            INSERT INTO usuarios (nombre, usuario, contrasena, rol, estado, activo)
            VALUES (%s, %s, %s, %s, %s, 1)
        """, (nombre, usuario, contrasena, rol, estado))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error en agregar_usuario: {e}")
        return False
    finally:
        cursor.close()
        conexion.close()


def actualizar_usuario(id_usuario, nombre, usuario, rol, estado):
    conexion = get_connection()
    if conexion is None:
        return False
    try:
        cursor = conexion.cursor()
        cursor.execute("""
            UPDATE usuarios SET nombre=%s, usuario=%s, rol=%s, estado=%s
            WHERE id=%s AND activo=1
        """, (nombre, usuario, rol, estado, id_usuario))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error en actualizar_usuario: {e}")
        return False
    finally:
        cursor.close()
        conexion.close()


def eliminar_usuario(id_usuario):
    conexion = get_connection()
    if conexion is None:
        return False
    try:
        cursor = conexion.cursor()
        cursor.execute("UPDATE usuarios SET activo=0 WHERE id=%s", (id_usuario,))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error en eliminar_usuario: {e}")
        return False
    finally:
        cursor.close()
        conexion.close()


def buscar_usuarios(termino):
    conexion = get_connection()
    if conexion is None:
        return []
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("""
            SELECT id, nombre, usuario, rol, estado
            FROM usuarios
            WHERE activo=1 AND (nombre LIKE %s OR usuario LIKE %s)
        """, (f'%{termino}%', f'%{termino}%'))
        return cursor.fetchall()
    except Exception as e:
        print(f"Error en buscar_usuarios: {e}")
        return []
    finally:
        cursor.close()
        conexion.close()