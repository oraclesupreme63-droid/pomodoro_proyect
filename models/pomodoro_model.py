from db import query_one, query_all, execute


def iniciar_sesion(id_usuario, modo, id_actividad=None):
    """
    Crea una sesión de pomodoro.
    """
    sql = """
        INSERT INTO sesion_pomodoro (id_usuario, id_actividad, modo, inicio_ts, fin_ts)
        VALUES (%s, %s, %s, NOW(), NULL)
    """
    return execute(sql, (id_usuario, id_actividad, modo))


def finalizar_sesion(id_sesion, exito):
    sql = """
        UPDATE sesion_pomodoro
        SET fin_ts = NOW(),
            exito = %s
        WHERE id_sesion = %s
    """
    execute(sql, (exito, id_sesion))


def sesiones_de_hoy(id_usuario):
    sql = """
        SELECT 
            sp.*,
            a.titulo as actividad_titulo,
            p.nombre as proyecto_nombre
        FROM sesion_pomodoro sp
        LEFT JOIN actividad a ON sp.id_actividad = a.id_actividad
        LEFT JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE sp.id_usuario = %s
          AND DATE(sp.inicio_ts) = CURDATE()
        ORDER BY sp.inicio_ts DESC
    """
    return query_all(sql, (id_usuario,))


def obtener_sesion_activa(id_usuario):
    """
    Obtiene la sesión activa (donde fin_ts es NULL).
    """
    sql = """
        SELECT sp.*, a.titulo AS actividad_titulo
        FROM sesion_pomodoro sp
        LEFT JOIN actividad a ON sp.id_actividad = a.id_actividad
        WHERE sp.id_usuario = %s AND sp.fin_ts IS NULL
        LIMIT 1
    """
    return query_one(sql, (id_usuario,))


def pomodoros_completados_actividad(id_actividad):
    """
    Cuenta el total de pomodoros 'work' exitosos para una actividad.
    """
    sql = """
        SELECT COUNT(*) as total
        FROM sesion_pomodoro
        WHERE id_actividad = %s AND modo = 'work' AND exito = 1
    """
    res = query_one(sql, (id_actividad,))
    return res['total'] if res else 0
