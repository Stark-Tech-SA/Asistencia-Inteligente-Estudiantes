import json
import os
from datetime import datetime, time
from typing import Dict, List, Optional

import gspread
from gspread.exceptions import WorksheetNotFound


class GoogleSheetsService:
    def __init__(self) -> None:
        self.spreadsheet_name = os.getenv("GOOGLE_SHEETS_NAME", "AsistenciaEscolar")
        self.client = self._build_client()
        self.sheet = self.client.open(self.spreadsheet_name)
        self.ws_estudiantes = self._get_or_create_worksheet(
            "Estudiantes", ["ID", "Nombre", "Curso", "Correo_Padre"]
        )
        self.ws_asistencia = self._get_or_create_worksheet(
            "Asistencia", ["ID", "Nombre", "Curso", "Fecha", "Hora", "Estado", "Docente"]
        )

    def _build_client(self):
        creds_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
        creds_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")

        if creds_json:
            creds_info = json.loads(creds_json)
            return gspread.service_account_from_dict(creds_info)

        return gspread.service_account(filename=creds_file)

    def _get_or_create_worksheet(self, title: str, headers: List[str]):
        try:
            ws = self.sheet.worksheet(title)
        except WorksheetNotFound:
            ws = self.sheet.add_worksheet(title=title, rows=1000, cols=20)
            ws.append_row(headers)

        existing_headers = ws.row_values(1)
        if existing_headers != headers:
            ws.update("A1", [headers])
        return ws

    def get_estudiante(self, student_id: str) -> Optional[Dict[str, str]]:
        records = self.ws_estudiantes.get_all_records()
        sid = str(student_id).strip()
        for row in records:
            if str(row.get("ID", "")).strip() == sid:
                return {
                    "id": str(row.get("ID", "")).strip(),
                    "nombre": str(row.get("Nombre", "")).strip(),
                    "curso": str(row.get("Curso", "")).strip(),
                    "correo_padre": str(row.get("Correo_Padre", "")).strip(),
                }
        return None

    def existe_registro_hoy(self, student_id: str, fecha: str) -> bool:
        records = self.ws_asistencia.get_all_records()
        sid = str(student_id).strip()
        for row in records:
            if str(row.get("ID", "")).strip() == sid and str(row.get("Fecha", "")).strip() == fecha:
                return True
        return False

    def registrar_asistencia(self, payload: Dict[str, str]) -> None:
        self.ws_asistencia.append_row(
            [
                payload["id"],
                payload["nombre"],
                payload["curso"],
                payload["fecha"],
                payload["hora"],
                payload["estado"],
                payload["docente"],
            ]
        )

    def get_all_estudiantes(self) -> List[Dict[str, str]]:
        out = []
        for row in self.ws_estudiantes.get_all_records():
            out.append(
                {
                    "id": str(row.get("ID", "")).strip(),
                    "nombre": str(row.get("Nombre", "")).strip(),
                    "curso": str(row.get("Curso", "")).strip(),
                    "correo_padre": str(row.get("Correo_Padre", "")).strip(),
                }
            )
        return out

    def get_asistencia_by_date(self, fecha: str) -> List[Dict[str, str]]:
        out = []
        for row in self.ws_asistencia.get_all_records():
            if str(row.get("Fecha", "")).strip() == fecha:
                out.append(
                    {
                        "id": str(row.get("ID", "")).strip(),
                        "nombre": str(row.get("Nombre", "")).strip(),
                        "curso": str(row.get("Curso", "")).strip(),
                        "fecha": str(row.get("Fecha", "")).strip(),
                        "hora": str(row.get("Hora", "")).strip(),
                        "estado": str(row.get("Estado", "")).strip(),
                        "docente": str(row.get("Docente", "")).strip(),
                    }
                )
        return out


def clasificar_estado(hora_actual: time) -> str:
    puntual_inicio = time(6, 30)
    puntual_fin = time(6, 50)
    tarde_inicio = time(6, 51)
    ausente_inicio = time(8, 31)

    if puntual_inicio <= hora_actual <= puntual_fin:
        return "PUNTUAL"
    if hora_actual >= ausente_inicio:
        return "AUSENTE"
    if hora_actual >= tarde_inicio:
        return "TARDE"
    return "PUNTUAL"


def now_local() -> datetime:
    return datetime.now()
