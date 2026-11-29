import mysql.connector

# Connecting Python with MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="zainab@@@12345",
    database="bank_management"
)

if conn.is_connected():
    print("MySQL Database Connected Successfully!")