from db import query_all, query_one, execute


def listar_actividades_proyecto(id_proyecto, id_usuario):
    """
    Lista actividades de un proyecto que pertenece a un usuario.
    Solo muestra las NO eliminadas.
    """
    sql = """
        SELECT a.*
        FROM actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE a.id_proyecto = %s
          AND p.id_usuario = %s
          AND a.eliminada = 0
        ORDER BY a.creado_en DESC
    """
    return query_all(sql, (id_proyecto, id_usuario))


def listar_actividades_disponibles(id_usuario):
    """
    Lista actividades disponibles para el plan (no hechas, no eliminadas).
    """
    sql = """
        SELECT a.*
        FROM actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE p.id_usuario = %s
          AND a.eliminada = 0
          AND a.estado != 'hecha'
          AND a.estado != 'cancelada'
        ORDER BY a.prioridad DESC, a.creado_en DESC
    """
    return query_all(sql, (id_usuario,))


def obtener_actividad(id_actividad, id_usuario):
    """
    Obtiene una actividad validando que pertenezca a un proyecto del usuario.
    """
    sql = """
        SELECT a.*, p.id_usuario
        FROM actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE a.id_actividad = %s
          AND p.id_usuario = %s
        LIMIT 1
    """
    return query_one(sql, (id_actividad, id_usuario))


# --- ESTA ES LA FUNCIÓN QUE PROBABLEMENTE FALTABA O FALLABA ---
def crear_actividad(id_proyecto, titulo, descripcion, prioridad, estimado_pomodoros):
    sql = """
        INSERT INTO actividad (id_proyecto, titulo, descripcion, prioridad, estimado_pomodoros, estado, eliminada)
        VALUES (%s, %s, %s, %s, %s, 'pendiente', 0)
    """
    # Convertimos estimado a entero por seguridad, si viene vacío ponemos 0
    if not estimado_pomodoros: estimado_pomodoros = 0

    return execute(sql, (id_proyecto, titulo, descripcion, prioridad, estimado_pomodoros))


# -------------------------------------------------------------

def actualizar_actividad(id_actividad, id_usuario, titulo, descripcion, prioridad, estimado, estado):
    # Primero verificamos propiedad
    act = obtener_actividad(id_actividad, id_usuario)
    if not act: return None

    sql = """
        UPDATE actividad
        SET titulo=%s, descripcion=%s, prioridad=%s, estimado_pomodoros=%s, estado=%s
        WHERE id_actividad=%s
    """
    execute(sql, (titulo, descripcion, prioridad, estimado, estado, id_actividad))


def cambiar_estado(id_actividad, id_usuario, estado_nuevo, nota=""):
    # 1. Obtener estado actual
    sql_get = """
        SELECT a.estado
        FROM actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE a.id_actividad = %s AND p.id_usuario = %s
        LIMIT 1
    """
    row = query_one(sql_get, (id_actividad, id_usuario))
    if not row: return

    estado_anterior = row["estado"]

    # 2. Actualizar estado
    sql_upd = """
        UPDATE actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        SET a.estado = %s
        WHERE a.id_actividad = %s AND p.id_usuario = %s
    """
    execute(sql_upd, (estado_nuevo, id_actividad, id_usuario))

    # 3. Insertar en historial
    sql_hist = """
        INSERT INTO historial_estado (id_actividad, estado_anterior, estado_nuevo, nota)
        VALUES (%s, %s, %s, %s)
    """
    execute(sql_hist, (id_actividad, estado_anterior, estado_nuevo, nota))


def eliminar_actividad(id_actividad, id_usuario):
    """
    Realiza un soft-delete (eliminada = 1)
    """
    # Validamos propiedad con el JOIN
    sql_upd = """
        UPDATE actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        SET a.eliminada = 1
        WHERE a.id_actividad = %s AND p.id_usuario = %s
    """
    execute(sql_upd, (id_actividad, id_usuario))
