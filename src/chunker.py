"""文本切分：长文档 → 带重叠的文本块"""

import re

from .config import CHUNK_SIZE, OVERLAP


def chunk_text(text: str) -> list[str]:
    """按段落 + 句子两级切分，相邻块之间有重叠。

    策略：
    1. 先按空行（段落边界）切分。
    2. 段落能放入当前缓冲区的直接追加。
    3. 超长段落进一步按句子切分。
    4. 相邻块之间保留 OVERLAP 字符的重叠，减少语义断裂。

    Args:
        text: 待切分的完整文本。

    Returns:
        文本块列表。
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    buf = ""

    for para in paragraphs:
        if len(buf) + len(para) + 2 <= CHUNK_SIZE:
            buf = f"{buf}\n\n{para}".strip()
            continue

        if buf:
            chunks.append(buf)

        if len(para) <= CHUNK_SIZE:
            buf = para
            continue

        sents = re.split(r"(?<=[。！？.!?])\s*", para)
        buf = ""
        for s in sents:
            s = s.strip()
            if not s:
                continue
            if len(buf) + len(s) <= CHUNK_SIZE:
                buf += s
            else:
                if buf:
                    chunks.append(buf)
                buf = (buf[-OVERLAP:] + s) if len(buf) > OVERLAP else s

    if buf:
        chunks.append(buf)

    return chunks
