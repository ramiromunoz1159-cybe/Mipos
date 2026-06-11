from database.conexion import get_connection
from datetime import datetime, timedelta


def obtener_ventas_por_periodo(fecha_inicio, fecha_fin):
    """Obtiene las ventas en un período específico"""
    conexion = get_connection()
    
    if conexion is None:
        return []
    
    try:
        cursor = conexion.cursor(dictionary=True)
        
        query = """
            SELECT 
                v.id,
                v.fecha,
                v.total,
                c.nombre as cliente_nombre,
                c.documento
            FROM ventas v
            LEFT JOIN clientes c ON v.cliente_id = c.id
            WHERE v.fecha BETWEEN %s AND %s
            AND v.activo = 1
            ORDER BY v.fecha DESC
        """
        
        cursor.execute(query, (fecha_inicio, fecha_fin))
        ventas = cursor.fetchall()
        return ventas
        
    except Exception as e:
        print(f"❌ Error en obtener_ventas_por_periodo: {e}")
        return []
    
    finally:
        cursor.close()
        conexion.close()


def obtener_resumen_ventas(fecha_inicio, fecha_fin):
    """Obtiene resumen de ventas: total, cantidad, promedio"""
    conexion = get_connection()
    
    if conexion is None:
        return {
            'total_ventas': 0,
            'cantidad_ventas': 0,
            'promedio_venta': 0
        }
    
    try:
        cursor = conexion.cursor(dictionary=True)
        
        query = """
            SELECT 
                COALESCE(SUM(total), 0) as total_ventas,
                COUNT(*) as cantidad_ventas,
                COALESCE(AVG(total), 0) as promedio_venta
            FROM ventas
            WHERE fecha BETWEEN %s AND %s
            AND activo = 1
        """
        
        cursor.execute(query, (fecha_inicio, fecha_fin))
        resumen = cursor.fetchone()
        return resumen
        
    except Exception as e:
        print(f"❌ Error en obtener_resumen_ventas: {e}")
        return {
            'total_ventas': 0,
            'cantidad_ventas': 0,
            'promedio_venta': 0
        }
    
    finally:
        cursor.close()
        conexion.close()


def obtener_ventas_por_mes(anio):
    """Obtiene ventas agrupadas por mes del año"""
    conexion = get_connection()
    
    if conexion is None:
        return []
    
    try:
        cursor = conexion.cursor(dictionary=True)
        
        query = """
            SELECT 
                MONTH(fecha) as mes,
                COALESCE(SUM(total), 0) as total_mes,
                COUNT(*) as cantidad_ventas
            FROM ventas
            WHERE YEAR(fecha) = %s
            AND activo = 1
            GROUP BY MONTH(fecha)
            ORDER BY mes ASC
        """
        
        cursor.execute(query, (anio,))
        ventas_mensuales = cursor.fetchall()
        
        # Crear array con todos los meses (1-12)
        resultado = []
        for mes in range(1, 13):
            encontrado = False
            for v in ventas_mensuales:
                if v['mes'] == mes:
                    resultado.append(v)
                    encontrado = True
                    break
            if not encontrado:
                resultado.append({
                    'mes': mes,
                    'total_mes': 0,
                    'cantidad_ventas': 0
                })
        
        return resultado
        
    except Exception as e:
        print(f"❌ Error en obtener_ventas_por_mes: {e}")
        return []
    
    finally:
        cursor.close()
        conexion.close()


def obtener_productos_mas_vendidos(fecha_inicio, fecha_fin, limite=5):
    """Obtiene los productos más vendidos en un período"""
    conexion = get_connection()
    
    if conexion is None:
        return []
    
    try:
        cursor = conexion.cursor(dictionary=True)
        
        query = """
            SELECT 
                p.nombre as producto_nombre,
                p.codigo,
                SUM(dv.cantidad) as cantidad_vendida,
                SUM(dv.subtotal) as total_vendido
            FROM detalle_ventas dv
            INNER JOIN ventas v ON dv.venta_id = v.id
            INNER JOIN productos p ON dv.producto_id = p.id
            WHERE v.fecha BETWEEN %s AND %s
            AND v.activo = 1
            GROUP BY p.id, p.nombre, p.codigo
            ORDER BY cantidad_vendida DESC
            LIMIT %s
        """
        
        cursor.execute(query, (fecha_inicio, fecha_fin, limite))
        productos = cursor.fetchall()
        return productos
        
    except Exception as e:
        print(f"❌ Error en obtener_productos_mas_vendidos: {e}")
        return []
    
    finally:
        cursor.close()
        conexion.close()


def obtener_clientes_frecuentes(fecha_inicio, fecha_fin, limite=5):
    """Obtiene los clientes con más compras en un período"""
    conexion = get_connection()
    
    if conexion is None:
        return []
    
    try:
        cursor = conexion.cursor(dictionary=True)
        
        query = """
            SELECT 
                c.id,
                c.nombre as cliente_nombre,
                c.documento,
                c.telefono,
                COUNT(v.id) as cantidad_compras,
                COALESCE(SUM(v.total), 0) as total_gastado
            FROM clientes c
            INNER JOIN ventas v ON c.id = v.cliente_id
            WHERE v.fecha BETWEEN %s AND %s
            AND v.activo = 1
            AND c.activo = 1
            GROUP BY c.id, c.nombre, c.documento, c.telefono
            ORDER BY total_gastado DESC
            LIMIT %s
        """
        
        cursor.execute(query, (fecha_inicio, fecha_fin, limite))
        clientes = cursor.fetchall()
        return clientes
        
    except Exception as e:
        print(f"❌ Error en obtener_clientes_frecuentes: {e}")
        return []
    
    finally:
        cursor.close()
        conexion.close()


def obtener_top_productos_mes():
    """Obtiene los productos más vendidos del mes actual"""
    hoy = datetime.now()
    primer_dia_mes = datetime(hoy.year, hoy.month, 1)
    ultimo_dia_mes = datetime(hoy.year, hoy.month + 1, 1) - timedelta(days=1) if hoy.month < 12 else datetime(hoy.year, 12, 31)
    
    return obtener_productos_mas_vendidos(
        primer_dia_mes.strftime('%Y-%m-%d'), 
        ultimo_dia_mes.strftime('%Y-%m-%d'), 
        5
    )


def get_meses_nombres():
    """Retorna los nombres de los meses en español"""
    return ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']