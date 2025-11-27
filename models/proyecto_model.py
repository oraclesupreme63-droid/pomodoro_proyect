from db import query_all, query_one, execute


# LISTAR PROYECTOS DEL USUARIO - SOLO NO ARCHIVADOS
def listar_proyectos_usuario(id_usuario):
    sql = """
        SELECT *
        FROM proyecto
        WHERE id_usuario = %s AND archivado = 0
        ORDER BY creado_en DESC
    """
    return query_all(sql, (id_usuario,))


# OBTENER PROYECTO POR ID, PERO VERIFICANDO QUE SEA DEL USUARIO
def obtener_proyecto_usuario(id_proyecto, id_usuario):
    sql = """
        SELECT *
        FROM proyecto
        WHERE id_proyecto = %s AND id_usuario = %s
        LIMIT 1
    """
    return query_one(sql, (id_proyecto, id_usuario))


# CREAR PROYECTO
def crear_nuevo_proyecto(id_usuario, nombre, descripcion):
    sql = """
        INSERT INTO proyecto (id_usuario, nombre, descripcion)
        VALUES (%s, %s, %s)
    """
    return execute(sql, (id_usuario, nombre, descripcion))


# ACTUALIZAR PROYECTO
def actualizar_proyecto(id_proyecto, id_usuario, nombre, descripcion, estado):
    sql = """
        UPDATE proyecto
        SET nombre = %s,
            descripcion = %s,
            estado = %s
        WHERE id_proyecto = %s AND id_usuario = %s
    """
    execute(sql, (nombre, descripcion, estado, id_proyecto, id_usuario))


# ARCHIVAR PROYECTO (ELIMINACIÓN LÓGICA)
def borrar_proyecto(id_proyecto, id_usuario):
    sql = """
        UPDATE proyecto
        SET archivado = 1, estado = 'archivado'
        WHERE id_proyecto = %s AND id_usuario = %s
    """
    execute(sql, (id_proyecto, id_usuario))
