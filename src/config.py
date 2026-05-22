"""全局配置常量"""

import os
from pathlib import Path

# ---- 项目路径 ----
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_DIR = str(PROJECT_ROOT / "chroma_rag_db")

# ---- 向量数据库 ----
COLLECTION_NAME = "rag_docs"

# ---- 文本切分 ----
CHUNK_SIZE = 500
OVERLAP = 100

# ---- 检索 ----
TOP_K = 5

# ---- DashScope API ----
DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_MODEL = "qwen-plus"
MODEL_OPTIONS = ["qwen-turbo", "qwen-plus", "qwen-max"]
EMBEDDING_MODEL = "text-embedding-v3"

# ---- 上传限制 ----
ALLOWED_FILE_TYPES = ["txt", "pdf", "docx"]

# ---- 环境变量 ----
def get_api_key() -> str:
    return os.environ.get("DASHSCOPE_API_KEY", "")
