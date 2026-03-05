import csv
import os
from pathlib import Path

import qrcode


"""
Genera códigos QR a partir de una lista de estudiantes.
Uso:
  python scripts/generar_qr.py --input estudiantes.csv --output qrs

Formato CSV esperado:
ID,Nombre,Curso,Correo_Padre
"""


def generar_qr_para_estudiantes(input_csv: str, output_dir: str) -> None:
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    with open(input_csv, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            student_id = str(row.get("ID", "")).strip()
            if not student_id:
                continue

            img = qrcode.make(student_id)
            filename = os.path.join(output_dir, f"{student_id}.png")
            img.save(filename)
            print(f"QR generado: {filename}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Ruta del CSV con estudiantes")
    parser.add_argument("--output", default="qrs", help="Carpeta de salida para PNG")
    args = parser.parse_args()

    generar_qr_para_estudiantes(args.input, args.output)
