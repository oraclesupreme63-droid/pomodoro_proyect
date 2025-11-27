from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.actividad_model import (
    listar_actividades_proyecto,
    obtener_actividad,
    crear_actividad,
    actualizar_actividad,
    cambiar_estado,
    eliminar_actividad,
)
from models.proyecto_model import obtener_proyecto_usuario
from db import query_all

actividad_bp = Blueprint("actividad", __name__, url_prefix="/actividades")


def require_login():
    return "user_id" in session


# -------------------------------------------------------------
# 1. LISTA DE ACTIVIDADES DE UN PROYECTO
# -------------------------------------------------------------
@actividad_bp.route("/proyecto/<int:id_proyecto>")
def lista_actividades(id_proyecto):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    # Verificar que el proyecto sea del usuario
    proyecto = obtener_proyecto_usuario(id_proyecto, id_usuario)
    if not proyecto:
        flash("Proyecto no encontrado o acceso denegado.")
        return redirect(url_for("proyecto.lista_proyectos"))

    actividades = listar_actividades_proyecto(id_proyecto, id_usuario)

    return render_template(
        "actividades.html",
        proyecto=proyecto,
        actividades=actividades
    )


# -------------------------------------------------------------
# 2. CREAR NUEVA ACTIVIDAD (Esta era la que te faltaba)
# -------------------------------------------------------------
@actividad_bp.route("/nuevo/<int:id_proyecto>", methods=["GET", "POST"])
def nueva_actividad(id_proyecto):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    # Verificamos que el proyecto exista y sea nuestro
    proyecto = obtener_proyecto_usuario(id_proyecto, id_usuario)
    if not proyecto:
        flash("Proyecto no válido.")
        return redirect(url_for("proyecto.lista_proyectos"))

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        prioridad = request.form.get("prioridad", "media")
        estimado = request.form.get("estimado_pomodoros", 0)

        if not titulo:
            flash("El título es obligatorio.")
        else:
            crear_actividad(id_proyecto, titulo, descripcion, prioridad, estimado)
            flash("Actividad creada con éxito.")
            return redirect(url_for("actividad.lista_actividades", id_proyecto=id_proyecto))

    # Renderizamos el formulario en modo "nuevo"
    return render_template("actividad_form.html", modo="nuevo", proyecto=proyecto, actividad=None)


# -------------------------------------------------------------
# 3. EDITAR ACTIVIDAD EXISTENTE
# -------------------------------------------------------------
@actividad_bp.route("/editar/<int:id_actividad>", methods=["GET", "POST"])
def editar_actividad(id_actividad):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    actividad = obtener_actividad(id_actividad, id_usuario)

    if not actividad:
        flash("Actividad no encontrada.")
        return redirect(url_for("proyecto.lista_proyectos"))

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        prioridad = request.form.get("prioridad", "media")
        estimado = request.form.get("estimado_pomodoros", 0)
        estado = request.form.get("estado", "pendiente")

        actualizar_actividad(id_actividad, id_usuario, titulo, descripcion, prioridad, estimado, estado)
        flash("Actividad actualizada.")
        return redirect(url_for("actividad.lista_actividades", id_proyecto=actividad["id_proyecto"]))

    return render_template("actividad_form.html", modo="editar", actividad=actividad)


# -------------------------------------------------------------
# 4. CAMBIAR ESTADO RÁPIDO (Botones de colores)
# -------------------------------------------------------------
@actividad_bp.route("/estado/<int:id_actividad>/<string:estado>")
def estado_actividad(id_actividad, estado):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    # Validamos estados permitidos para evitar inyecciones raras
    if estado not in ['pendiente', 'en_progreso', 'hecha', 'cancelada', 'bloqueada']:
        flash("Estado no válido.")
        return redirect(url_for("proyecto.lista_proyectos"))

    cambiar_estado(id_actividad, id_usuario, estado, f"Cambio manual a {estado}")

    # Obtenemos la actividad para saber a qué proyecto regresar
    act = obtener_actividad(id_actividad, id_usuario)
    if act:
        return redirect(url_for("actividad.lista_actividades", id_proyecto=act["id_proyecto"]))

    return redirect(url_for("dashboard.home"))


# -------------------------------------------------------------
# 5. ELIMINAR (ARCHIVAR) ACTIVIDAD
# -------------------------------------------------------------
@actividad_bp.route("/borrar/<int:id_actividad>")
def borrar_actividad(id_actividad):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    actividad = obtener_actividad(id_actividad, id_usuario)

    if actividad:
        eliminar_actividad(id_actividad, id_usuario)
        flash("Actividad eliminada.")
        return redirect(url_for("actividad.lista_actividades", id_proyecto=actividad["id_proyecto"]))
    else:
        flash("Error al eliminar.", "error")
        return redirect(url_for("proyecto.lista_proyectos"))


# -------------------------------------------------------------
# 6. VER DETALLE + HISTORIAL
# -------------------------------------------------------------
@actividad_bp.route("/ver/<int:id_actividad>")
def ver_actividad(id_actividad):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    actividad = obtener_actividad(id_actividad, id_usuario)

    if not actividad or actividad.get('eliminada', 0) == 1:
        flash("La actividad no existe.")
        return redirect(url_for("proyecto.lista_proyectos"))

    # Obtener historial de cambios de estado
    sql_hist = """
        SELECT estado_anterior, estado_nuevo, ts_cambio, nota
        FROM historial_estado
        WHERE id_actividad = %s
        ORDER BY ts_cambio DESC
    """
    historial = query_all(sql_hist, (id_actividad,))

    # Contamos cuántos pomodoros lleva esta actividad
    try:
        from models.pomodoro_model import pomodoros_completados_actividad
        actividad['pomodoros_completados_count'] = pomodoros_completados_actividad(id_actividad)
    except:
        actividad['pomodoros_completados_count'] = 0

    return render_template("actividades_detalle.html", actividad=actividad, historial=historial)
