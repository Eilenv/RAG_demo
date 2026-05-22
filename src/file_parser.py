"""文件解析：txt / pdf / docx → 纯文本"""

import io
from pathlib import Path


def parse_file(filename: str, content: bytes) -> str:
    """根据文件后缀提取文本内容。

    Args:
        filename: 原始文件名（含扩展名）。
        content: 文件的原始字节内容。

    Returns:
        提取到的纯文本字符串。

    Raises:
        ValueError: 文件格式不受支持时抛出。
    """
    ext = Path(filename).suffix.lower()

    if ext == ".txt":
        return content.decode("utf-8", errors="ignore")

    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(content))
        parts = [p.extract_text() for p in reader.pages]
        return "\n".join(p for p in parts if p)

    if ext == ".docx":
        import docx2txt

        return docx2txt.process(io.BytesIO(content))

    supported = ", ".join([".txt", ".pdf", ".docx"])
    raise ValueError(f"不支持的文件格式: {ext}（支持 {supported}）")
