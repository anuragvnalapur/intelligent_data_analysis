# backend/modules/report_generator.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
import tempfile
from typing import Dict

def generate_report(session: Dict, session_id: str) -> str:
    tmp = tempfile.gettempdir()
    path = os.path.join(tmp, f"report_{session_id}.pdf")
    c = canvas.Canvas(path, pagesize=letter)
    width, height = letter
    y = height - 40
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Intelligent Data Analysis Assistant - Report")
    y -= 30
    c.setFont("Helvetica", 10)
    summary = session.get("summary", {})
    c.drawString(40, y, f"Rows: {summary.get('rows','-')}   Columns: {summary.get('cols','-')}")
    y -= 20
    c.drawString(40, y, "Columns & types:")
    y -= 14
    for k, v in (summary.get("dtypes") or {}).items():
        c.drawString(50, y, f"{k}: {v}")
        y -= 12
        if y < 80:
            c.showPage()
            y = height - 40
    # include NLP summary if present
    nlp = session.get("nlp")
    if nlp:
        y -= 10
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, "NLP Summary")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(40, y, str(nlp)[:800])
    # model info
    model = session.get("model")
    if model:
        y -= 20
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, "Model Summary")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawString(40, y, f"Model ID: {model.get('model_id','-')} Score: {model.get('score','-')}")
    c.save()
    return path
