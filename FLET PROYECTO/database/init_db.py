# database/init_db.py

from database.conexion import get_connection


def inicializar_db():

    conexion = get_connection()

    if conexion:

        print("✅ Conexión exitosa a MySQL")

        conexion.close()

    else:

        print("❌ Error de conexión")