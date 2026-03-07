# Sistema de Asistencia Escolar con QR

## Error común en VS Code: `No such file or directory: 'service_account.json'`

Ese error significa que el backend no encuentra las credenciales de Google Sheets.

### Solución rápida

1. **Crea un Service Account** en Google Cloud y descarga la llave JSON.
2. Copia ese archivo a la raíz del proyecto con nombre:
   - `service_account.json`
3. Crea tu `.env` desde el ejemplo:
   - Copia `.env.example` a `.env`
4. Verifica que en `.env` esté:
   - `GOOGLE_SERVICE_ACCOUNT_FILE=service_account.json`
5. Comparte tu Google Sheet con el correo del Service Account (`...iam.gserviceaccount.com`).

## Ejecutar en Windows (recomendado)

Usa el script automático:

```bat
run_windows.bat
```

Hace todo esto automáticamente:
- crea `.env` desde `.env.example` si no existe,
- crea/activa `.venv`,
- instala dependencias,
- valida sintaxis,
- inicia el servidor en `http://localhost:5000`.

## Ejecutar manualmente

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python backend/app.py
```

## Variables importantes (`.env`)

- `GOOGLE_SHEETS_NAME`: nombre del spreadsheet (ej. `AsistenciaEscolar`)
- `GOOGLE_SERVICE_ACCOUNT_FILE`: ruta al json de credenciales
- `SMTP_USER` y `SMTP_PASSWORD`: para enviar correos automáticos

