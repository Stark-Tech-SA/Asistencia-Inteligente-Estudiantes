import os
from collections import Counter, defaultdict
from datetime import datetime, time

from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

from asistencia import GoogleSheetsService, clasificar_estado, now_local
from correo import CorreoService

load_dotenv()

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

sheets = GoogleSheetsService()
correo = CorreoService()


def registrar_ausentes(docente: str = "Sistema"):
    ahora = now_local()
    if ahora.time() < time(8, 30):
        return {"mensaje": "Aún no es hora para marcar ausentes", "registrados": 0}

    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")

    estudiantes = sheets.get_all_estudiantes()
    asistencias_hoy = sheets.get_asistencia_by_date(fecha)
    ids_registrados = {item["id"] for item in asistencias_hoy}

    nuevos_ausentes = 0
    for est in estudiantes:
        if est["id"] in ids_registrados:
            continue

        payload = {
            "id": est["id"],
            "nombre": est["nombre"],
            "curso": est["curso"],
            "fecha": fecha,
            "hora": hora,
            "estado": "AUSENTE",
            "docente": docente,
        }
        sheets.registrar_asistencia(payload)
        nuevos_ausentes += 1

        if est.get("correo_padre"):
            correo.notificar_ausente(est["correo_padre"], est["nombre"], est["curso"], fecha)

    return {"mensaje": "Ausentes procesados", "registrados": nuevos_ausentes}


@app.get("/")
def home():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/asistencia/register")
def register():
    data = request.get_json(silent=True) or {}
    student_id = str(data.get("id_estudiante", "")).strip()
    docente = str(data.get("docente", "Docente")).strip() or "Docente"

    if not student_id:
        return jsonify({"error": "id_estudiante es obligatorio"}), 400

    est = sheets.get_estudiante(student_id)
    if not est:
        return jsonify({"error": "Estudiante no encontrado"}), 404

    now = now_local()
    fecha = now.strftime("%Y-%m-%d")
    hora = now.strftime("%H:%M:%S")

    if sheets.existe_registro_hoy(student_id, fecha):
        return jsonify({"error": "Asistencia ya registrada hoy para este estudiante"}), 409

    estado = clasificar_estado(now.time())
    payload = {
        "id": est["id"],
        "nombre": est["nombre"],
        "curso": est["curso"],
        "fecha": fecha,
        "hora": hora,
        "estado": estado,
        "docente": docente,
    }
    sheets.registrar_asistencia(payload)

    if estado == "TARDE" and est.get("correo_padre"):
        correo.notificar_tarde(est["correo_padre"], est["nombre"], est["curso"], hora)

    return jsonify(payload), 201


@app.post("/api/ausentes/check")
def ausentes_check():
    docente = (request.get_json(silent=True) or {}).get("docente", "Sistema")
    resultado = registrar_ausentes(str(docente))
    return jsonify(resultado)


@app.get("/api/dashboard/today")
def dashboard_today():
    fecha = datetime.now().strftime("%Y-%m-%d")
    estudiantes = sheets.get_all_estudiantes()
    asistencias = sheets.get_asistencia_by_date(fecha)

    total = len(estudiantes)
    presentes = sum(1 for a in asistencias if a["estado"] in {"PUNTUAL", "TARDE"})
    tardes = sum(1 for a in asistencias if a["estado"] == "TARDE")
    ausentes = sum(1 for a in asistencias if a["estado"] == "AUSENTE")

    por_curso = defaultdict(lambda: Counter({"PUNTUAL": 0, "TARDE": 0, "AUSENTE": 0}))
    for a in asistencias:
        por_curso[a["curso"]][a["estado"]] += 1

    porcentaje = round((presentes / total) * 100, 2) if total else 0

    return jsonify(
        {
            "fecha": fecha,
            "total_estudiantes": total,
            "presentes": presentes,
            "tardes": tardes,
            "ausentes": ausentes,
            "porcentaje_asistencia": porcentaje,
            "por_curso": {curso: dict(estados) for curso, estados in por_curso.items()},
        }
    )


def iniciar_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(registrar_ausentes, "cron", hour=8, minute=30, id="detectar_ausentes")
    scheduler.start()
    return scheduler


if __name__ == "__main__":
    if os.getenv("ENABLE_SCHEDULER", "1") == "1":
        iniciar_scheduler()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
