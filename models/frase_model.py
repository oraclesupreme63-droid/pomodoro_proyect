from db import query_one, query_all, execute
from datetime import date
import random


# Obtener frase del día ya asignada
def frase_del_dia(id_usuario):
    hoy = date.today()
    sql = """
        SELECT f.id_frase, f.texto, f.autor
        FROM frase_usuario_dia fud
        JOIN frase f ON fud.id_frase = f.id_frase
        WHERE fud.id_usuario = %s AND fud.fecha = %s
    """
    return query_one(sql, (id_usuario, hoy))


# Asignar una frase aleatoria del catálogo
def asignar_frase_diaria(id_usuario):
    hoy = date.today()

    # 1. obtener una frase aleatoria
    frases = query_all("SELECT id_frase FROM frase")
    if not frases:
        return None

    id_frase = random.choice(frases)["id_frase"]

    # 2. Insertar en frase_usuario_dia
    sql = """
        INSERT INTO frase_usuario_dia (id_usuario, fecha, id_frase)
        VALUES (%s, %s, %s)
    """
    execute(sql, (id_usuario, hoy, id_frase))

    # 3. Devolver la frase completa
    return query_one("SELECT * FROM frase WHERE id_frase = %s", (id_frase,))


# Historial de frases del usuario
def historial_frases(id_usuario):
    sql = """
        SELECT fud.fecha, f.texto, f.autor
        FROM frase_usuario_dia fud
        JOIN frase f ON fud.id_frase = f.id_frase
        WHERE fud.id_usuario = %s
        ORDER BY fud.fecha DESC
    """
    return query_all(sql, (id_usuario,))
