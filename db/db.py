import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",        # tu usuario MySQL
        password="",        # tu contraseña
        database="biometrico_u"
    )