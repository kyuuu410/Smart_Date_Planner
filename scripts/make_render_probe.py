from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
doc = Document()
doc.add_heading("Render probe", level=1)
doc.add_paragraph("오늘!뭐해? 문서 렌더링 확인")
doc.save(root / "docs" / "render_probe.docx")
