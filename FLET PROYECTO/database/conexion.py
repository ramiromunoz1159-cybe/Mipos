# database/conexion.py

import mysql.connector
from mysql.connector import Error


def get_connection():

    try:

        conexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="mipos"
        )

        if conexion.is_connected():
            return conexion

    except Error as e:
        print(f"❌ Error al conectar a MySQL: {e}")

    return None