import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="#Kartik@123",
        database="smart_attendance"
    )