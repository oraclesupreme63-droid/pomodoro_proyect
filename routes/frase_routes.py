from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from models.frase_model import frase_del_dia, asignar_frase_diaria, historial_frases
from db import execute

frase_bp = Blueprint("frase", __name__, url_prefix="/frases")


def require_login():
    return "user_id" in session


@frase_bp.route("/")
def index():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    frase = frase_del_dia(id_usuario)
    if not frase:
        frase = asignar_frase_diaria(id_usuario)
    historial = historial_frases(id_usuario)
    return render_template("frases.html", frase=frase, historial=historial)


@frase_bp.route("/cambiar", methods=["POST"])
def cambiar_frase():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    execute("DELETE FROM frase_usuario_dia WHERE id_usuario = %s AND fecha = CURDATE()", (id_usuario,))
    asignar_frase_diaria(id_usuario)
    flash("¡Frase renovada!", "success")

    # Redirigir a donde estaba el usuario
    return redirect(request.referrer or url_for('dashboard.home'))
