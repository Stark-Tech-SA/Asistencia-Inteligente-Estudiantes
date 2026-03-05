import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class CorreoService:
    """Servicio simple para envío de correos con Gmail SMTP."""

    def __init__(self) -> None:
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.enabled = bool(self.smtp_user and self.smtp_password)

    def enviar_correo(self, destinatario: str, asunto: str, cuerpo: str) -> bool:
        if not self.enabled:
            print("[correo] SMTP no configurado. Se omite envío.")
            return False

        mensaje = MIMEMultipart()
        mensaje["From"] = self.smtp_user
        mensaje["To"] = destinatario
        mensaje["Subject"] = asunto
        mensaje.attach(MIMEText(cuerpo, "plain", "utf-8"))

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.sendmail(self.smtp_user, destinatario, mensaje.as_string())

        return True

    def notificar_tarde(self, correo_padre: str, nombre: str, curso: str, hora: str) -> bool:
        asunto = f"Aviso de tardanza - {nombre}"
        cuerpo = (
            f"Estimado padre/madre de familia:\n\n"
            f"Le informamos que el estudiante {nombre} ({curso}) registró su asistencia como TARDE a las {hora}.\n"
            "Por favor, tomar las medidas correspondientes.\n\n"
            "Atentamente,\nSistema de Asistencia Escolar"
        )
        return self.enviar_correo(correo_padre, asunto, cuerpo)

    def notificar_ausente(self, correo_padre: str, nombre: str, curso: str, fecha: str) -> bool:
        asunto = f"Aviso de ausencia - {nombre}"
        cuerpo = (
            f"Estimado padre/madre de familia:\n\n"
            f"Le informamos que el estudiante {nombre} ({curso}) figura como AUSENTE el día {fecha}.\n"
            "Si existe alguna novedad, comuníquese con la institución.\n\n"
            "Atentamente,\nSistema de Asistencia Escolar"
        )
        return self.enviar_correo(correo_padre, asunto, cuerpo)
