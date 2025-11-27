import datetime
from db import query_one, query_all, execute


def obtener_plan_hoy(id_usuario):
    hoy = datetime.date.today()
    sql = """
        SELECT *
        FROM plan_dia
        WHERE id_usuario = %s AND fecha = %s
        LIMIT 1
    """
    return query_one(sql, (id_usuario, hoy))


def crear_plan_hoy(id_usuario):
    hoy = datetime.date.today()
    # Verificar si ya existe
    existente = obtener_plan_hoy(id_usuario)
    if existente:
        return existente["id_plan"]

    sql = """
        INSERT INTO plan_dia (id_usuario, fecha)
        VALUES (%s, %s)
    """
    return execute(sql, (id_usuario, hoy))


def actividades_del_plan(id_plan):
    """
    Lista las actividades del plan, excluyendo las que han sido eliminadas (soft-delete).
    """
    sql = """
        SELECT a.*, pda.metas_pomodoros, pda.orden
        FROM plan_dia_actividad pda
        JOIN actividad a ON a.id_actividad = pda.id_actividad
        WHERE pda.id_plan = %s
          AND a.eliminada = 0 
        ORDER BY pda.orden ASC
    """
    return query_all(sql, (id_plan,))


def agregar_actividad_al_plan(id_plan, id_actividad, metas_pomodoros=1, orden=None):
    sql = """
        INSERT INTO plan_dia_actividad (id_plan, id_actividad, metas_pomodoros, orden)
        VALUES (%s, %s, %s, %s)
    """
    if orden is None:
        orden = 1
    execute(sql, (id_plan, id_actividad, metas_pomodoros, orden))


def eliminar_actividad_del_plan(id_plan, id_actividad):
    sql = """
        DELETE FROM plan_dia_actividad
        WHERE id_plan = %s AND id_actividad = %s
    """
    execute(sql, (id_plan, id_actividad))
