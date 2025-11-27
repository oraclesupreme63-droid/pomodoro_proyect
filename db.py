import mysql.connector
from mysql.connector import Error

db = None
db_config = None


def init_db(config):
    global db, db_config
    db_config = config
    try:
        db = mysql.connector.connect(**db_config)
    except Error as e:
        print(f"Error conectando a MySQL: {e}")


def get_cursor():
    global db
    try:
        if db is None or not db.is_connected():
            print("⚠️ Reconectando a la Base de Datos...")
            db = mysql.connector.connect(**db_config)
        return db.cursor(dictionary=True)
    except Error as e:
        print(f"Error Crítico DB: {e}")
        try:
            db = mysql.connector.connect(**db_config)
            return db.cursor(dictionary=True)
        except:
            raise Exception("No se pudo restablecer la conexión a la BD.")


def query_one(sql, params=None):
    cur = get_cursor()
    cur.execute(sql, params or ())
    data = cur.fetchone()
    cur.close()
    return data


def query_all(sql, params=None):
    cur = get_cursor()
    cur.execute(sql, params or ())
    data = cur.fetchall()
    cur.close()
    return data


def execute(sql, params=None):
    cur = get_cursor()
    cur.execute(sql, params or ())
    db.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id
