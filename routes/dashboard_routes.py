from flask import Blueprint, render_template, session, redirect, url_for
from db import query_all, query_one
import datetime

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def require_login():
    return "user_id" in session


@dashboard_bp.route("/")
def home():
    if not require_login():
        return redirect(url_for("auth.login"))

    id_usuario = session["user_id"]

    # 1. Datos Usuario (XP y Nivel)
    usuario = query_one("SELECT nombre, xp FROM usuario WHERE id_usuario = %s", (id_usuario,))
    xp = usuario['xp'] if usuario['xp'] else 0
    # Cálculo de nivel: Cada 100 XP es un nivel (4 pomodoros)
    nivel = int(xp / 100) + 1
    xp_actual_nivel = xp % 100  # Progreso para el siguiente nivel (0 a 99)

    # 2. Proyectos y Actividades (Igual que antes)
    proyectos = query_all(
        "SELECT id_proyecto, nombre, estado FROM proyecto WHERE id_usuario = %s AND archivado = 0 ORDER BY creado_en DESC LIMIT 5",
        (id_usuario,))
    actividades = query_all("""
        SELECT a.titulo, a.prioridad, p.nombre AS proyecto
        FROM actividad a
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE p.id_usuario = %s AND a.eliminada = 0 AND a.estado != 'hecha'
        ORDER BY a.prioridad DESC LIMIT 5
    """, (id_usuario,))

    # 3. KPI Pomodoros Hoy
    dato_hoy = query_one(
        "SELECT COUNT(*) as total FROM sesion_pomodoro WHERE id_usuario = %s AND DATE(inicio_ts) = CURDATE() AND exito = 1",
        (id_usuario,))
    pomodoros_hoy = dato_hoy["total"] if dato_hoy else 0

    # 4. MAPA DE CALOR (HEATMAP) - Últimos 60 días
    # Obtenemos conteo por día
    sql_heat = """
        SELECT DATE_FORMAT(fin_ts, '%Y-%m-%d') as fecha, COUNT(*) as total
        FROM sesion_pomodoro
        WHERE id_usuario = %s AND exito = 1 
        AND fin_ts >= DATE_SUB(CURDATE(), INTERVAL 60 DAY)
        GROUP BY DATE_FORMAT(fin_ts, '%Y-%m-%d')
    """
    raw_heat = query_all(sql_heat, (id_usuario,))
    heat_map = {d['fecha']: d['total'] for d in raw_heat}

    # Generamos la lista de días para la vista
    heatmap_days = []
    hoy = datetime.date.today()
    for i in range(59, -1, -1):  # 60 días atrás hasta hoy
        d = hoy - datetime.timedelta(days=i)
        d_str = d.strftime('%Y-%m-%d')
        count = heat_map.get(d_str, 0)

        # Asignamos color según intensidad
        color_class = "bg-secondary"  # 0 (gris)
        if count > 0: color_class = "bg-success opacity-25"  # 1-2
        if count > 2: color_class = "bg-success opacity-50"  # 3-5
        if count > 5: color_class = "bg-success opacity-75"  # 6-8
        if count > 8: color_class = "bg-success"  # 9+

        heatmap_days.append({
            "fecha": d.strftime('%d/%m'),
            "count": count,
            "color": color_class
        })

    # 5. Gráfico de Dona (Distribución)
    sql_distribucion = """
        SELECT p.nombre, COUNT(sp.id_sesion) as total
        FROM sesion_pomodoro sp
        JOIN actividad a ON sp.id_actividad = a.id_actividad
        JOIN proyecto p ON a.id_proyecto = p.id_proyecto
        WHERE sp.id_usuario = %s AND sp.exito = 1
        GROUP BY p.nombre ORDER BY total DESC
    """
    datos_dist = query_all(sql_distribucion, (id_usuario,))
    dist_labels = [d['nombre'] for d in datos_dist] if datos_dist else ["Sin datos"]
    dist_values = [d['total'] for d in datos_dist] if datos_dist else [1]

    insight_text = "Completa pomodoros para subir de nivel."
    if nivel > 1: insight_text = f"¡Estás en Nivel {nivel}! Eres imparable."

    return render_template(
        "dashboard.html",
        proyectos=proyectos, actividades=actividades, pomodoros_hoy=pomodoros_hoy,
        chart_labels=dist_labels, chart_values=dist_values,
        insight_text=insight_text,
        # Nuevas variables
        nivel=nivel, xp_progreso=xp_actual_nivel, heatmap_days=heatmap_days
    )
