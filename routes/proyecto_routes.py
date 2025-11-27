from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.proyecto_model import (
    listar_proyectos_usuario,
    obtener_proyecto_usuario,
    crear_nuevo_proyecto,
    actualizar_proyecto,
    borrar_proyecto
)
from db import execute

proyecto_bp = Blueprint("proyecto", __name__, url_prefix="/proyectos")


def require_login():
    return "user_id" in session


# LISTA DE PROYECTOS - SOLO PROYECTOS NO ARCHIVADOS
@proyecto_bp.route("/")
def lista_proyectos():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    proyectos = listar_proyectos_usuario(id_usuario)

    return render_template("proyectos.html", proyectos=proyectos)


# CREAR NUEVO PROYECTO
@proyecto_bp.route("/nuevo", methods=["GET", "POST"])
def nuevo_proyecto():
    if not require_login():
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        id_usuario = session["user_id"]
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre del proyecto es obligatorio.")
            return redirect(url_for("proyecto.nuevo_proyecto"))

        crear_nuevo_proyecto(id_usuario, nombre, descripcion)
        flash("Proyecto creado exitosamente.")
        return redirect(url_for("proyecto.lista_proyectos"))

    return render_template("proyecto_detalle.html", modo="nuevo", proyecto=None)


# EDITAR PROYECTO
@proyecto_bp.route("/<int:id_proyecto>/editar", methods=["GET", "POST"])
def editar_proyecto(id_proyecto):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    proyecto = obtener_proyecto_usuario(id_proyecto, id_usuario)

    if not proyecto:
        flash("Proyecto no encontrado.")
        return redirect(url_for("proyecto.lista_proyectos"))

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        estado = request.form.get("estado", "activo")

        actualizar_proyecto(id_proyecto, id_usuario, nombre, descripcion, estado)
        flash("Proyecto actualizado.")
        return redirect(url_for("proyecto.lista_proyectos"))

    return render_template("proyecto_detalle.html", modo="editar", proyecto=proyecto)


# ELIMINAR PROYECTO - MEJORADO
@proyecto_bp.route("/<int:id_proyecto>/eliminar")
def eliminar_proyecto(id_proyecto):
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    # Verificar que el proyecto existe y pertenece al usuario
    proyecto = obtener_proyecto_usuario(id_proyecto, id_usuario)
    if not proyecto:
        flash("Proyecto no encontrado.")
        return redirect(url_for("proyecto.lista_proyectos"))

    # Eliminar actividades del plan del día que pertenecen a este proyecto
    sql_eliminar_plan = """
        DELETE pda 
        FROM plan_dia_actividad pda
        JOIN actividad a ON pda.id_actividad = a.id_actividad
        WHERE a.id_proyecto = %s
    """
    execute(sql_eliminar_plan, (id_proyecto,))

    # Archivar el proyecto (eliminación lógica)
    borrar_proyecto(id_proyecto, id_usuario)

    flash("Proyecto eliminado y actividades removidas del plan del día.")
    return redirect(url_for("proyecto.lista_proyectos"))
