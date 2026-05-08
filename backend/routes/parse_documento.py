"""
parse_documento.py
==================
Endpoint Flask para AcademiX — Nueva Actividad
Recibe un archivo Word (.docx) o PDF y usa DeepSeek API para extraer
automáticamente los campos del formulario de nueva actividad.

INTEGRACIÓN EN app.py:
----------------------
1. Copia este archivo en: backend/routes/parse_documento.py
2. En app.py agrega:
       from backend.routes.parse_documento import parse_doc_bp
       app.register_blueprint(parse_doc_bp, url_prefix='/api')
3. Instala dependencias:
       pip install pypdf python-docx openai

ENDPOINT:
---------
POST /api/parse-documento
Content-Type: multipart/form-data
Campo: "documento" (archivo .docx o .pdf)

Respuesta JSON con los campos del formulario prellenados.
"""

from flask import Blueprint, request, jsonify
import io
import os
import json
import re
from openai import OpenAI

parse_doc_bp = Blueprint('parse_documento', __name__)

# ─── Cliente DeepSeek ─────────────────────────────────────────────────────────

client = OpenAI(
    api_key="api",
    base_url="https://api.deepseek.com"
)

MODELO = "deepseek-chat"


# ─── Helpers de extracción de texto ───────────────────────────────────────────

def extraer_texto_docx(file_bytes: bytes) -> str:
    """Extrae texto plano de un archivo .docx"""
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    partes = []
    for p in doc.paragraphs:
        if p.text.strip():
            partes.append(p.text.strip())
    for table in doc.tables:
        for row in table.rows:
            fila = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if fila:
                partes.append(fila)
    return "\n".join(partes)


def extraer_texto_pdf(file_bytes: bytes) -> str:
    """Extrae texto de un PDF con texto seleccionable."""
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    texto = ""
    for page in reader.pages:
        texto += (page.extract_text() or "") + "\n"
    return texto.strip()


# ─── Prompt del sistema ───────────────────────────────────────────────────────

SYSTEM_PROMPT = """Eres un asistente especializado en extraer información de documentos académicos o de extensión universitaria.
Tu tarea es analizar el texto de un documento y extraer los campos para un formulario de registro de actividad académica.

Responde ÚNICAMENTE con un objeto JSON válido (sin texto adicional, sin backticks, sin comentarios) con exactamente estas claves:
{
  "nombre": "Nombre o título de la actividad",
  "descripcion": "Descripción general de la actividad",
  "objetivo": "Objetivo o propósito principal",
  "tipologia": "Tipo de actividad (ej: Curso, Taller, Seminario, Conferencia, Proyecto, Otro)",
  "modalidad": "Modalidad (ej: Presencial, Virtual, Híbrida)",
  "programa": "Programa académico o área involucrada",
  "mes": "Mes en que se realiza (nombre del mes)",
  "periodo": "Periodo académico (ej: 2025-1, 2025-2)",
  "fecha_inicio": "Fecha de inicio en formato YYYY-MM-DD o vacío si no se encuentra",
  "fecha_fin": "Fecha de fin en formato YYYY-MM-DD o vacío si no se encuentra",
  "num_participantes": "Número estimado de participantes (solo número entero)",
  "horas_dedicadas": "Horas totales dedicadas (solo número)",
  "recursos": "Recursos necesarios o utilizados",
  "resultados": "Resultados esperados o alcanzados",
  "observaciones": "Observaciones adicionales o notas"
}

Si un campo no se puede inferir del documento, usa cadena vacía "".
No inventes información que no esté en el documento."""


# ─── Llamada a DeepSeek ───────────────────────────────────────────────────────

def llamar_deepseek(texto: str) -> dict:
    response = client.chat.completions.create(
        model=MODELO,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Extrae los campos del formulario de actividad académica "
                    f"del siguiente documento:\n\n{texto[:8000]}"
                ),
            },
        ],
        max_tokens=1000,
        temperature=0,
    )

    texto_respuesta = response.choices[0].message.content.strip()
    texto_respuesta = re.sub(r"```json\s*|\s*```", "", texto_respuesta).strip()
    return json.loads(texto_respuesta)


# ─── Endpoint ─────────────────────────────────────────────────────────────────

@parse_doc_bp.route('/parse-documento', methods=['POST'])
def parse_documento():
    if 'documento' not in request.files:
        return jsonify({"error": "No se recibió ningún archivo. Usa el campo 'documento'."}), 400

    archivo = request.files['documento']
    nombre_archivo = archivo.filename.lower()
    file_bytes = archivo.read()

    if not file_bytes:
        return jsonify({"error": "El archivo está vacío."}), 400

    try:
        if nombre_archivo.endswith('.docx'):
            texto = extraer_texto_docx(file_bytes)
            if not texto.strip():
                return jsonify({"error": "No se pudo extraer texto del documento Word."}), 422

        elif nombre_archivo.endswith('.pdf'):
            texto = extraer_texto_pdf(file_bytes)
            if not texto.strip():
                return jsonify({"error": "El PDF no tiene texto seleccionable. Sube un PDF con texto o un .docx"}), 422

        else:
            return jsonify({"error": "Formato no soportado. Sube un archivo .docx o .pdf"}), 415

        campos = llamar_deepseek(texto)
        return jsonify({"ok": True, "campos": campos})

    except json.JSONDecodeError:
        return jsonify({"error": "DeepSeek no pudo estructurar la respuesta. Intenta con otro documento."}), 500
    except Exception as e:
        return jsonify({"error": f"Error al procesar el documento: {str(e)}"}), 500