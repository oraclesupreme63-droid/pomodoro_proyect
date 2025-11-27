from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from models.pomodoro_model import iniciar_sesion, finalizar_sesion, sesiones_de_hoy, pomodoros_completados_actividad
from models.actividad_model import obtener_actividad, cambiar_estado
from models.frase_model import frase_del_dia
from db import query_all, query_one, execute
import time

pomodoro_bp = Blueprint("pomodoro", __name__, url_prefix="/pomodoro")


def require_login():
    return "user_id" in session


@pomodoro_bp.route("/")
def index():
    if not require_login(): return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    sesiones = sesiones_de_hoy(id_usuario)

    # Actividades pendientes para el selector
    sql_actividades = """
        SELECT a.*, p.nombre as proyecto_nombre FROM actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE p.id_usuario = %s AND a.eliminada = 0 AND a.estado NOT IN ('hecha', 'cancelada')
        ORDER BY a.prioridad DESC
    """
    actividades = query_all(sql_actividades, (id_usuario,))
    frase_dia = frase_del_dia(id_usuario)

    return render_template("pomodoro.html", sesiones=sesiones, actividades=actividades, frase_dia=frase_dia)


@pomodoro_bp.route("/start", methods=["POST"])
def start():
    if not require_login(): return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]
    modo = request.form.get("modo", "pomodoro")  # pomodoro, shortBreak, longBreak, feria
    id_actividad = request.form.get("id_actividad")

    # 1. Definir Duración según el modo
    duraciones = {
        'pomodoro': 25 * 60,  # 25 minutos
        'shortBreak': 5 * 60,  # 5 minutos
        'longBreak': 15 * 60,  # 15 minutos
        'feria': 15  # 15 SEGUNDOS (Modo Prueba)
    }

    # Si modifican el HTML, por defecto 25 min
    duracion_segundos = duraciones.get(modo, 25 * 60)

    # 2. Guardar en Base de Datos
    # Mapeamos 'feria' a 'work' para que cuente como trabajo en la BD
    modo_db = 'work' if modo in ['pomodoro', 'feria'] else modo

    if not id_actividad: id_actividad = None

    # Cambiar estado de actividad a 'en_progreso'
    if modo_db == 'work' and id_actividad:
        act = obtener_actividad(id_actividad, id_usuario)
        if act and act['estado'] == 'pendiente':
            cambiar_estado(id_actividad, id_usuario, 'en_progreso', 'Timer iniciado')

    id_sesion = iniciar_sesion(id_usuario, modo_db, id_actividad)

    # 3. CONFIGURAR TIMER GLOBAL EN SESIÓN (IMPORTANTE)
    # Esto le dice al navegador cuándo debe sonar la alarma
    session['timer_end'] = int(time.time()) + duracion_segundos
    session['timer_mode'] = modo_db
    session['timer_session_id'] = id_sesion

    return redirect(url_for("pomodoro.index"))


@pomodoro_bp.route("/stop/<int:id_sesion>/<int:exito>")
def stop(id_sesion, exito):
    if not require_login(): return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    # Limpiar variables de sesión del timer
    session.pop('timer_end', None)
    session.pop('timer_mode', None)
    session.pop('timer_session_id', None)

    sesion = query_one("SELECT * FROM sesion_pomodoro WHERE id_sesion=%s AND id_usuario=%s AND fin_ts IS NULL",
                       (id_sesion, id_usuario))

    if not sesion:
        return redirect(url_for("pomodoro.index"))

    finalizar_sesion(id_sesion, exito)

    # GAMIFICACIÓN: Dar XP
    if exito == 1 and sesion['modo'] == 'work':
        # +25 XP si es normal, +100 XP si es prueba (para que se vea rápido en la feria)
        xp_gain = 25
        execute("UPDATE usuario SET xp = xp + %s WHERE id_usuario = %s", (xp_gain, id_usuario))
        flash(f"¡Bien hecho! +{xp_gain} XP ganados 🌟")

    return redirect(url_for("pomodoro.index"))
