from db import query_one, execute


def crear_usuario(nombre, email, hash_password):
    sql = """
        INSERT INTO usuario (nombre, email, hash_password)
        VALUES (%s, %s, %s)
    """
    return execute(sql, (nombre, email, hash_password))


def obtener_por_email(email):
    sql = "SELECT * FROM usuario WHERE email = %s"
    return query_one(sql, (email,))


def obtener_por_id(id_usuario):
    sql = "SELECT * FROM usuario WHERE id_usuario = %s"
    return query_one(sql, (id_usuario,))
