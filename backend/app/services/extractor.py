import re
from pathlib import Path
from typing import Tuple


def detect_language(text: str) -> str:
    hebrew_chars = len(re.findall(r"[\u0590-\u05FF]", text))
    latin_chars = len(re.findall(r"[A-Za-z]", text))
    return "he" if hebrew_chars > latin_chars * 0.35 and hebrew_chars > 10 else "en"


def extract_to_markdown(file_path: Path, original_filename: str) -> Tuple[str, str]:
    """Extract PDF, DOCX, TXT, or MD file into clean Markdown and detect language."""
    ext = Path(original_filename).suffix.lower()

    if ext in (".md", ".markdown", ".txt", ".srt", ".vtt", ".csv"):
        raw = file_path.read_text(encoding="utf-8", errors="replace")
        md = raw.strip()
        if ext == ".txt" and not md.startswith("#"):
            title = Path(original_filename).stem.replace("_", " ").replace("-", " ")
            md = f"# {title}\n\n{md}"
        return md, detect_language(md)

    if ext == ".docx":
        md = _extract_docx(file_path)
        return md, detect_language(md)

    if ext == ".pdf":
        md = _extract_pdf(file_path, original_filename)
        return md, detect_language(md)

    # Fallback: attempt utf-8 read
    raw = file_path.read_text(encoding="utf-8", errors="replace")
    return raw.strip(), detect_language(raw)


def _extract_docx(file_path: Path) -> str:
    from docx import Document

    doc = Document(str(file_path))
    lines = []

    for block in _iter_docx_blocks(doc):
        kind, obj = block
        if kind == "p":
            text = obj.text.strip()
            if not text:
                continue
            style = (obj.style.name or "").lower() if obj.style else ""
            if "heading 1" in style or "title" in style:
                lines.append(f"# {text}")
            elif "heading 2" in style:
                lines.append(f"## {text}")
            elif "heading 3" in style:
                lines.append(f"### {text}")
            elif "list" in style:
                lines.append(f"- {text}")
            else:
                lines.append(text)
            lines.append("")
        elif kind == "table":
            rows = []
            for row in obj.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                rows.append(cells)
            if rows:
                col_count = max(len(r) for r in rows)
                header = rows[0] + [""] * (col_count - len(rows[0]))
                lines.append("| " + " | ".join(header) + " |")
                lines.append("| " + " | ".join(["---"] * col_count) + " |")
                for r in rows[1:]:
                    padded = r + [""] * (col_count - len(r))
                    lines.append("| " + " | ".join(padded) + " |")
                lines.append("")

    return "\n".join(lines).strip()


def _iter_docx_blocks(doc):
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    parent_elm = doc.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield ("p", Paragraph(child, doc))
        elif isinstance(child, CT_Tbl):
            yield ("table", Table(child, doc))


def _extract_pdf(file_path: Path, original_filename: str) -> str:
    import fitz  # pymupdf

    doc = fitz.open(str(file_path))
    title = Path(original_filename).stem.replace("_", " ").replace("-", " ")
    pages = [f"# {title}\n"]
    for idx, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append(f"## Page {idx}\n\n{text}\n")
    return "\n".join(pages).strip()
