from database.conexion import get_connection


def obtener_productos_inventario():
    """Obtiene todos los productos con información de inventario"""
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
                stock,
                stock_minimo,
                precio,
                activo
            FROM productos
            WHERE activo = 1
            ORDER BY nombre ASC
        """

        cursor.execute(query)
        productos = cursor.fetchall()
        
        # Calcular estado para cada producto
        for producto in productos:
            if producto['stock'] <= 0:
                producto['estado'] = "Agotado"
                producto['estado_color'] = "red"
                producto['estado_icono'] = "CANCEL"
            elif producto['stock'] <= producto['stock_minimo']:
                producto['estado'] = "Bajo Stock"
                producto['estado_color'] = "orange"
                producto['estado_icono'] = "WARNING"
            else:
                producto['estado'] = "OK"
                producto['estado_color'] = "green"
                producto['estado_icono'] = "CHECK_CIRCLE"
        
        return productos

    except Exception as e:
        print(f"❌ Error en obtener_productos_inventario: {e}")
        return []

    finally:
        cursor.close()
        conexion.close()


def actualizar_stock(producto_id, nuevo_stock):
    """Actualiza el stock de un producto"""
    conexion = get_connection()

    if conexion is None:
        return False

    try:
        cursor = conexion.cursor()

        query = """
            UPDATE productos 
            SET stock = %s
            WHERE id = %s AND activo = 1
        """

        cursor.execute(query, (nuevo_stock, producto_id))
        conexion.commit()
        return True

    except Exception as e:
        print(f"❌ Error en actualizar_stock: {e}")
        conexion.rollback()
        return False

    finally:
        cursor.close()
        conexion.close()


def actualizar_stock_minimo(producto_id, stock_minimo):
    """Actualiza el stock mínimo de un producto"""
    conexion = get_connection()

    if conexion is None:
        return False

    try:
        cursor = conexion.cursor()

        query = """
            UPDATE productos 
            SET stock_minimo = %s
            WHERE id = %s AND activo = 1
        """

        cursor.execute(query, (stock_minimo, producto_id))
        conexion.commit()
        return True

    except Exception as e:
        print(f"❌ Error en actualizar_stock_minimo: {e}")
        conexion.rollback()
        return False

    finally:
        cursor.close()
        conexion.close()


def obtener_productos_bajo_stock():
    """Obtiene productos con stock por debajo del mínimo"""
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
                stock,
                stock_minimo,
                precio
            FROM productos
            WHERE activo = 1 AND stock <= stock_minimo
            ORDER BY (stock_minimo - stock) DESC
        """

        cursor.execute(query)
        productos = cursor.fetchall()
        return productos

    except Exception as e:
        print(f"❌ Error en obtener_productos_bajo_stock: {e}")
        return []

    finally:
        cursor.close()
        conexion.close()