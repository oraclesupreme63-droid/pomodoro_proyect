from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models.usuario_model import crear_usuario, obtener_por_email

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def require_login():
    return "user_id" in session


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not nombre or not email or not password:
            flash("Todos los campos son obligatorios.")
            return redirect(url_for("auth.register"))

        # evitar correos duplicados
        existing = obtener_por_email(email)
        if existing:
            flash("Este correo ya está registrado.")
            return redirect(url_for("auth.register"))

        hash_pw = generate_password_hash(password)
        crear_usuario(nombre, email, hash_pw)

        flash("Cuenta creada. Inicia sesión.")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        user = obtener_por_email(email)

        if not user or not check_password_hash(user["hash_password"], password):
            flash("Correo o contraseña incorrectos.")
            return redirect(url_for("auth.login"))

        session["user_id"] = user["id_usuario"]
        session["user_name"] = user["nombre"]

        return redirect(url_for("dashboard.home"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
