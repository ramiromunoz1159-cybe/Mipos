from database.conexion import get_connection


def obtener_productos():
    """Obtiene todos los productos activos"""
    conexion = get_connection()

    if conexion is None:
        return []

    try:
        cursor = conexion.cursor(dictionary=True)

        query = """
            SELECT
                id,
                codigo,
                nombre,
                precio,
                stock
            FROM productos
            WHERE activo = 1
            ORDER BY nombre ASC
        """

        cursor.execute(query)
        productos = cursor.fetchall()
        return productos

    except Exception as e:
        print(f"❌ Error en obtener_productos: {e}")
        return []

    finally:
        cursor.close()
        conexion.close()


def agregar_producto(codigo, nombre, precio, stock):
    """Agrega un nuevo producto"""
    conexion = get_connection()

    if conexion is None:
        return False

    try:
        cursor = conexion.cursor()

        query = """
            INSERT INTO productos (codigo, nombre, precio, stock, activo)
            VALUES (%s, %s, %s, %s, 1)
        """

        cursor.execute(query, (codigo, nombre, float(precio), int(stock)))
        conexion.commit()
        return True

    except Exception as e:
        print(f"❌ Error en agregar_producto: {e}")
        conexion.rollback()
        return False

    finally:
        cursor.close()
        conexion.close()


def actualizar_producto(id_producto, codigo, nombre, precio, stock):
    """Actualiza un producto existente"""
    conexion = get_connection()

    if conexion is None:
        return False

    try:
        cursor = conexion.cursor()

        query = """
            UPDATE productos 
            SET codigo = %s, 
                nombre = %s, 
                precio = %s, 
                stock = %s
            WHERE id = %s AND activo = 1
        """

        cursor.execute(query, (codigo, nombre, float(precio), int(stock), id_producto))
        conexion.commit()
        return True

    except Exception as e:
        print(f"❌ Error en actualizar_producto: {e}")
        conexion.rollback()
        return False

    finally:
        cursor.close()
        conexion.close()


def eliminar_producto(id_producto):
    """Eliminación lógica del producto (cambia activo a 0)"""
    conexion = get_connection()

    if conexion is None:
        return False

    try:
        cursor = conexion.cursor()

        query = "UPDATE productos SET activo = 0 WHERE id = %s"
        cursor.execute(query, (id_producto,))
        conexion.commit()
        return True

    except Exception as e:
        print(f"❌ Error en eliminar_producto: {e}")
        conexion.rollback()
        return False

    finally:
        cursor.close()
        conexion.close()


def obtener_producto_por_id(id_producto):
    """Obtiene un producto específico por su ID"""
    conexion = get_connection()

    if conexion is None:
        return None

    try:
        cursor = conexion.cursor(dictionary=True)

        query = """
            SELECT id, codigo, nombre, precio, stock
            FROM productos
            WHERE id = %s AND activo = 1
        """

        cursor.execute(query, (id_producto,))
        producto = cursor.fetchone()
        return producto

    except Exception as e:
        print(f"❌ Error en obtener_producto_por_id: {e}")
        return None

    finally:
        cursor.close()
        conexion.close()


def buscar_productos(termino):
    """Busca productos por código o nombre"""
    conexion = get_connection()

    if conexion is None:
        return []

    try:
        cursor = conexion.cursor(dictionary=True)

        query = """
            SELECT id, codigo, nombre, precio, stock
            FROM productos
            WHERE activo = 1 
            AND (codigo LIKE %s OR nombre LIKE %s)
            ORDER BY nombre ASC
        """

        cursor.execute(query, (f'%{termino}%', f'%{termino}%'))
        productos = cursor.fetchall()
        return productos

    except Exception as e:
        print(f"❌ Error en buscar_productos: {e}")
        return []

    finally:
        cursor.close()
        conexion.close()