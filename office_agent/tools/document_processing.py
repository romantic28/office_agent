from __future__ import annotations

from pathlib import Path

from langchain_core.tools import tool

from office_agent.tools.safe_paths import MAX_TEXT_PREVIEW_CHARS, ensure_existing_path, relative_to_workspace, resolve_safe_path


def _truncate(text: str, max_chars: int = MAX_TEXT_PREVIEW_CHARS) -> str:
    if len(text) <= max_chars:
        return text
    return f"{text[:max_chars]}\n\n... 内容已截断，共 {len(text)} 个字符。"


def _read_text(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "gbk"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def _read_docx(path: Path) -> str:
    from docx import Document

    document = Document(path)
    paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    table_lines: list[str] = []
    for table in document.tables:
        for row in table.rows:
            table_lines.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join([*paragraphs, *table_lines])


def _read_pdf(path: Path) -> str:
    import pdfplumber

    pages: list[str] = []
    with pdfplumber.open(path) as pdf:
        for index, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"--- 第 {index} 页 ---\n{text}")
    return "\n\n".join(pages)


def _read_excel(path: Path) -> str:
    import pandas as pd

    sheets = pd.read_excel(path, sheet_name=None, nrows=20)
    parts: list[str] = []
    for sheet_name, frame in sheets.items():
        parts.append(f"--- 工作表：{sheet_name}，预览前 20 行 ---")
        parts.append(frame.to_markdown(index=False))
    return "\n\n".join(parts)


@tool("read_document")
def read_document(file_path: str) -> str:
    """Read text content from txt, md, docx, pdf, csv, xlsx, or xls files inside the workspace."""
    try:
        path = ensure_existing_path(file_path)
        if not path.is_file():
            return f"不是文件：{path}"

        suffix = path.suffix.lower()
        if suffix in {".txt", ".md", ".csv", ".json", ".yaml", ".yml"}:
            content = _read_text(path)
        elif suffix == ".docx":
            content = _read_docx(path)
        elif suffix == ".pdf":
            content = _read_pdf(path)
        elif suffix in {".xlsx", ".xls"}:
            content = _read_excel(path)
        else:
            return f"暂不支持读取该文件类型：{suffix}"

        if not content.strip():
            return "文件中没有提取到可读文本。"
        return _truncate(content)
    except Exception as exc:
        return f"读取文档失败：{exc}"


@tool("document_to_pdf")
def document_to_pdf(source_path: str, output_path: str | None = None) -> str:
    """Convert txt, md, or docx documents to a simple PDF inside the workspace."""
    try:
        source = ensure_existing_path(source_path)
        if not source.is_file():
            return f"不是文件：{source}"

        suffix = source.suffix.lower()
        if suffix in {".txt", ".md"}:
            text = _read_text(source)
        elif suffix == ".docx":
            text = _read_docx(source)
        else:
            return "当前仅支持 txt、md、docx 转 PDF。"

        target = resolve_safe_path(output_path) if output_path else source.with_suffix(".pdf")
        if target.suffix.lower() != ".pdf":
            target = target.with_suffix(".pdf")

        from reportlab.lib.pagesizes import A4
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfgen import canvas

        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
        page_width, page_height = A4
        margin = 48
        line_height = 16
        max_line_chars = 46

        target.parent.mkdir(parents=True, exist_ok=True)
        pdf = canvas.Canvas(str(target), pagesize=A4)
        pdf.setFont("STSong-Light", 11)
        y = page_height - margin

        for paragraph in text.splitlines() or [""]:
            line = paragraph
            chunks = [line[index : index + max_line_chars] for index in range(0, len(line), max_line_chars)] or [""]
            for chunk in chunks:
                if y < margin:
                    pdf.showPage()
                    pdf.setFont("STSong-Light", 11)
                    y = page_height - margin
                pdf.drawString(margin, y, chunk)
                y -= line_height

        pdf.save()
        return f"已生成 PDF：{relative_to_workspace(target)}"
    except Exception as exc:
        return f"转换 PDF 失败：{exc}"
