import pymysql

def get_connection():
    conn = pymysql.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="1234",
        database="ptdatabase",
        connect_timeout=5
    )
    return conn