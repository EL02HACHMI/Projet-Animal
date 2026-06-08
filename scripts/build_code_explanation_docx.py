from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "explication_code_debutant.md"
OUTPUT = ROOT / "explication_code_debutant.docx"


def add_heading(document: Document, text: str, level: int) -> None:
    heading = document.add_heading(text, level=min(level, 3))
    for run in heading.runs:
        run.font.color.rgb = RGBColor(18, 50, 63)


def add_paragraph(document: Document, text: str) -> None:
    if not text.strip():
        return
    document.add_paragraph(text.strip())


def add_bullet(document: Document, text: str) -> None:
    document.add_paragraph(text.strip(), style="List Bullet")


def add_code_block(document: Document, code: str) -> None:
    for line in code.splitlines():
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.left_indent = Cm(0.45)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)


def add_inline_code_paragraph(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    parts = text.split("`")
    for index, part in enumerate(parts):
        run = paragraph.add_run(part)
        if index % 2 == 1:
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(18, 50, 63)


def build_document() -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    styles = document.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10.5)

    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    in_code = False
    code_lines: list[str] = []
    paragraph_buffer: list[str] = []
    first_title = True

    def flush_paragraph() -> None:
        nonlocal paragraph_buffer
        if paragraph_buffer:
            text = " ".join(line.strip() for line in paragraph_buffer).strip()
            if "`" in text:
                add_inline_code_paragraph(document, text)
            else:
                add_paragraph(document, text)
            paragraph_buffer = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_paragraph()
            if in_code:
                add_code_block(document, "\n".join(code_lines))
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_lines.append(line)
            continue

        if not stripped:
            flush_paragraph()
            continue

        if stripped.startswith("#"):
            flush_paragraph()
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            if level == 1 and first_title:
                title = document.add_paragraph()
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = title.add_run(text)
                run.bold = True
                run.font.size = Pt(22)
                run.font.color.rgb = RGBColor(18, 50, 63)
                first_title = False
            else:
                add_heading(document, text, level)
            continue

        if stripped.startswith("- "):
            flush_paragraph()
            add_bullet(document, stripped[2:])
            continue

        if stripped.startswith("|"):
            flush_paragraph()
            add_code_block(document, stripped)
            continue

        paragraph_buffer.append(line)

    flush_paragraph()
    document.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_document()
