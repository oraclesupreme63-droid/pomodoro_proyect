from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from models.plan_model import (
    obtener_plan_hoy,
    crear_plan_hoy,
    actividades_del_plan,
    agregar_actividad_al_plan,
    eliminar_actividad_del_plan
)
from models.actividad_model import listar_actividades_disponibles
from db import execute, query_all

plan_bp = Blueprint("plan", __name__, url_prefix="/plan")


def require_login():
    return "user_id" in session


@plan_bp.route("/hoy")
def plan_hoy():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    plan = obtener_plan_hoy(id_usuario)
    if not plan:
        id_plan = crear_plan_hoy(id_usuario)
        plan = {"id_plan": id_plan}

    # Obtener actividades del plan
    actividades_plan = actividades_del_plan(plan["id_plan"])

    # Filtrar actividades validas
    actividades_validas = []
    for actividad in actividades_plan:
        sql_verificar = "SELECT id_actividad FROM actividad WHERE id_actividad = %s"
        existe = query_all(sql_verificar, (actividad["id_actividad"],))
        if existe:
            actividades_validas.append(actividad)
        else:
            eliminar_actividad_del_plan(plan["id_plan"], actividad["id_actividad"])

    disponibles = listar_actividades_disponibles(id_usuario)

    return render_template(
        "plan_hoy.html",
        plan=plan,
        actividades_plan=actividades_validas,
        disponibles=disponibles
    )


@plan_bp.route("/agregar", methods=["POST"])
def plan_agregar():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_plan = request.form.get("id_plan")
    id_actividad = request.form.get("id_actividad")

    if not id_plan or not id_actividad:
        flash("Selecciona una actividad.")
        return redirect(url_for("plan.plan_hoy"))

    try:
        # MANEJO DE ERROR DE DUPLICADOS
        agregar_actividad_al_plan(id_plan, id_actividad)
        flash("Actividad agregada al plan.")
    except Exception as e:
        if "1062" in str(e):  # Código MySQL para Duplicate Entry
            flash("Esa actividad ya está en tu plan.", "warning")
        else:
            flash("Error al agregar actividad.", "error")
            print(f"Error: {e}")

    return redirect(url_for("plan.plan_hoy"))


@plan_bp.route("/orden", methods=["POST"])
def cambiar_orden():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_plan = request.form.get("id_plan")
    id_actividad = request.form.get("id_actividad")
    nuevo_orden = request.form.get("orden")

    if not id_plan or not id_actividad:
        return redirect(url_for("plan.plan_hoy"))

    sql = "UPDATE plan_dia_actividad SET orden = %s WHERE id_plan = %s AND id_actividad = %s"
    execute(sql, (nuevo_orden, id_plan, id_actividad))

    flash("Orden actualizado.")
    return redirect(url_for("plan.plan_hoy"))


@plan_bp.route("/eliminar/<int:id_plan>/<int:id_actividad>")
def eliminar(id_plan, id_actividad):
    if not require_login():
        return redirect(url_for("auth.login"))

    eliminar_actividad_del_plan(id_plan, id_actividad)
    flash("Actividad eliminada del plan.")
    return redirect(url_for("plan.plan_hoy"))
