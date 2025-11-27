from flask import Flask, render_template, session
from config import DB_CONFIG, SECRET_KEY
from db import init_db
from models.pomodoro_model import obtener_sesion_activa

# Importar Blueprints (SIN TAREAS)
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.proyecto_routes import proyecto_bp
from routes.actividad_routes import actividad_bp
from routes.plan_routes import plan_bp
from routes.pomodoro_routes import pomodoro_bp
from routes.frase_routes import frase_bp


def create_app():
    app = Flask(__name__)
    app.secret_key = SECRET_KEY

    init_db(DB_CONFIG)

    # Inyectar Timer Global en todas las vistas
    @app.context_processor
    def inject_global_vars():
        if "user_id" in session:
            sesion_activa = obtener_sesion_activa(session["user_id"])
            return dict(global_sesion_activa=sesion_activa)
        return dict(global_sesion_activa=None)

    # Registrar Rutas
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(proyecto_bp)
    app.register_blueprint(actividad_bp)
    app.register_blueprint(plan_bp)
    app.register_blueprint(pomodoro_bp)
    app.register_blueprint(frase_bp)

    @app.route("/")
    def home():
        return render_template("login.html")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
