"""文档解析器：支持 .docx / .pdf / .txt"""

import sys
from pathlib import Path


def parse_docx(path: Path) -> str:
    """解析 docx 文件，提取纯文本"""
    from docx import Document

    doc = Document(str(path))
    paragraphs = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            paragraphs.append(text)

    # 也读取表格中的文本
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                paragraphs.append(row_text)

    return "\n".join(paragraphs)


def parse_pdf(path: Path) -> str:
    """解析 PDF 文件，提取纯文本"""
    import fitz  # PyMuPDF

    doc = fitz.open(str(path))
    pages = []
    for page in doc:
        text = page.get_text("text")
        if text.strip():
            pages.append(text.strip())
    doc.close()
    return "\n\n".join(pages)


def parse_txt(path: Path) -> str:
    """读取纯文本文件"""
    return path.read_text(encoding="utf-8")


PARSERS = {
    ".docx": parse_docx,
    ".doc": parse_docx,  # python-docx 也可读 .doc
    ".pdf": parse_pdf,
    ".txt": parse_txt,
    ".md": parse_txt,
}


def parse_document(filepath: str) -> str:
    """根据扩展名解析文件，返回文档全文"""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {filepath}")

    suffix = path.suffix.lower()
    parser = PARSERS.get(suffix)
    if parser is None:
        supported = ", ".join(PARSERS.keys())
        raise ValueError(f"不支持的文件格式 '{suffix}'，支持: {supported}")

    text = parser(path)
    if not text.strip():
        raise ValueError(f"文件内容为空或无法提取文本: {filepath}")

    return text


if __name__ == "__main__":
    # 命令行测试
    if len(sys.argv) < 2:
        print("用法: python parser.py <文件路径>")
        sys.exit(1)

    text = parse_document(sys.argv[1])
    print(f"解析完成，共 {len(text)} 字符")
    print(f"前 500 字符预览:\n{text[:500]}")
