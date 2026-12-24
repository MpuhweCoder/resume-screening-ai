"""Convert two sample text resumes into PDFs to demonstrate PDF parsing (needs reportlab)."""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ["marcus_lee", "lena_fischer"]

styles = getSampleStyleSheet()
for name in SOURCES:
    lines = (ROOT / "data" / "sample_resumes" / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    story = []
    for i, line in enumerate(lines):
        if not line.strip():
            story.append(Spacer(1, 8))
        elif i == 0:
            story.append(Paragraph(escape(line), styles["Title"]))
        elif line.isupper():
            story.append(Paragraph(f"<b>{escape(line)}</b>", styles["Heading3"]))
        else:
            story.append(Paragraph(escape(line), styles["BodyText"]))
    out = ROOT / "data" / "sample_resumes_pdf" / f"{name}.pdf"
    SimpleDocTemplate(str(out), pagesize=A4).build(story)
    print("Wrote", out.relative_to(ROOT))
