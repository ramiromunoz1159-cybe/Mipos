from database.conexion import get_connection

def obtener_clientes():
    """Obtiene todos los clientes de la base de datos"""
    conexion = get_connection()
    if not conexion:
        return []
    
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, nombre, documento, telefono, email, direccion 
        FROM clientes 
        ORDER BY nombre
    """)
    
    clientes = cursor.fetchall()
    cursor.close()
    conexion.close()
    return clientes

def agregar_cliente(nombre, documento, telefono, email, direccion):
    """Agrega un nuevo cliente a la base de datos"""
    try:
        conexion = get_connection()
        if not conexion:
            return False
        
        cursor = conexion.cursor()
        cursor.execute("""
            INSERT INTO clientes (nombre, documento, telefono, email, direccion)
            VALUES (%s, %s, %s, %s, %s)
        """, (nombre, documento, telefono, email, direccion))
        
        conexion.commit()
        cursor.close()
        conexion.close()
        return True
    except Exception as e:
        print(f"Error al agregar cliente: {e}")
        return False

def actualizar_cliente(id_cliente, nombre, documento, telefono, email, direccion):
    """Actualiza los datos de un cliente existente"""
    try:
        conexion = get_connection()
        if not conexion:
            return False
        
        cursor = conexion.cursor()
        cursor.execute("""
            UPDATE clientes 
            SET nombre = %s, documento = %s, telefono = %s, email = %s, direccion = %s
            WHERE id = %s
        """, (nombre, documento, telefono, email, direccion, id_cliente))
        
        conexion.commit()
        cursor.close()
        conexion.close()
        return True
    except Exception as e:
        print(f"Error al actualizar cliente: {e}")
        return False

def eliminar_cliente(id_cliente):
    """Elimina un cliente de la base de datos"""
    try:
        conexion = get_connection()
        if not conexion:
            return False
        
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM clientes WHERE id = %s", (id_cliente,))
        
        conexion.commit()
        cursor.close()
        conexion.close()
        return True
    except Exception as e:
        print(f"Error al eliminar cliente: {e}")
        return False

def buscar_clientes(termino):
    """Busca clientes por nombre o documento"""
    conexion = get_connection()
    if not conexion:
        return []
    
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, nombre, documento, telefono, email, direccion 
        FROM clientes 
        WHERE nombre LIKE %s OR documento LIKE %s
        ORDER BY nombre
    """, (f'%{termino}%', f'%{termino}%'))
    
    clientes = cursor.fetchall()
    cursor.close()
    conexion.close()
    return clientes