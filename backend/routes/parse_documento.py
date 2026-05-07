"""
parse_documento.py
==================
Endpoint Flask para AcademiX — Nueva Actividad
Recibe un archivo Word (.docx) o PDF y usa Claude API para extraer
automáticamente los campos del formulario de nueva actividad.

INTEGRACIÓN EN app.py:
----------------------
1. Copia este archivo en: backend/routes/parse_documento.py
2. En app.py agrega:
       from backend.routes.parse_documento import parse_doc_bp
       app.register_blueprint(parse_doc_bp, url_prefix='/api')
3. Instala dependencias:
       pip install pypdf python-docx anthropic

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
import base64
import json
import re

parse_doc_bp = Blueprint('parse_documento', __name__)

# ─── Helpers de extracción de texto ────────────────────────────────────────────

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


def extraer_texto_pdf(file_bytes: bytes) -> tuple[str, bytes | None]:
    """
    Extrae texto de un PDF.
    Retorna (texto, primera_pagina_como_imagen_base64_o_None).
    Si el PDF es escaneado (sin texto), retorna texto vacío e imagen para OCR visual.
    """
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    texto = ""
    for page in reader.pages:
        texto += (page.extract_text() or "") + "\n"
    texto = texto.strip()

    # Si hay poco texto, el PDF es probablemente escaneado — enviar como imagen a Claude
    if len(texto) < 100:
        return "", file_bytes  # Devolvemos bytes para envío como documento a Claude

    return texto, None


# ─── Prompt para Claude ────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Eres un asistente especializado en extraer información de documentos académicos o de extensión universitaria.
Tu tarea es analizar el texto o imagen de un documento y extraer los campos para un formulario de registro de actividad académica.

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


def llamar_claude_api(contenido_texto: str = "", pdf_bytes: bytes = None) -> dict:
    """
    Llama a la API de Claude para extraer campos del formulario.
    Soporta texto plano (docx / pdf con texto) o PDF como documento binario.
    """
    import anthropic

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))

    if pdf_bytes:
        # PDF escaneado: enviar como documento base64
        pdf_b64 = base64.standard_b64encode(pdf_bytes).decode("utf-8")
        mensaje_usuario = {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": "application/pdf",
                        "data": pdf_b64,
                    },
                },
                {
                    "type": "text",
                    "text": "Extrae los campos del formulario de actividad académica de este documento PDF.",
                },
            ],
        }
    else:
        mensaje_usuario = {
            "role": "user",
            "content": f"Extrae los campos del formulario de actividad académica del siguiente documento:\n\n{contenido_texto[:8000]}",
        }

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[mensaje_usuario],
    )

    texto_respuesta = response.content[0].text.strip()

    # Limpiar posibles bloques de código markdown
    texto_respuesta = re.sub(r"```json\s*|\s*```", "", texto_respuesta).strip()

    return json.loads(texto_respuesta)


# ─── Endpoint ──────────────────────────────────────────────────────────────────

@parse_doc_bp.route('/parse-documento', methods=['POST'])
def parse_documento():
    """
    Recibe un archivo Word o PDF y retorna los campos del formulario prellenados.
    """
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
            campos = llamar_claude_api(contenido_texto=texto)

        elif nombre_archivo.endswith('.pdf'):
            texto, pdf_para_ocr = extraer_texto_pdf(file_bytes)
            if pdf_para_ocr:
                # PDF escaneado: enviamos directo a Claude como documento
                campos = llamar_claude_api(pdf_bytes=pdf_para_ocr)
            else:
                campos = llamar_claude_api(contenido_texto=texto)

        else:
            return jsonify({
                "error": "Formato no soportado. Sube un archivo .docx o .pdf"
            }), 415

        return jsonify({"ok": True, "campos": campos})

    except json.JSONDecodeError:
        return jsonify({"error": "Claude no pudo estructurar la respuesta. Intenta con otro documento."}), 500
    except Exception as e:
        return jsonify({"error": f"Error al procesar el documento: {str(e)}"}), 500