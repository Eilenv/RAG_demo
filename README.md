# RAG 问答系统

基于**阿里云千问（Qwen）大模型** + **ChromaDB 本地向量数据库**的 RAG（Retrieval-Augmented Generation）问答系统。上传 txt/pdf/docx 文档后，系统自动构建知识库，支持基于文档内容的精准问答。

## 功能特性

- **多格式支持**：txt、pdf、docx 文档解析
- **智能切分**：按段落 + 句子两级切分，相邻块有重叠，减少语义断裂
- **MD5 去重**：相同内容的文件不会重复索引
- **向量检索**：基于千问 text-embedding-v3 + ChromaDB 余弦相似度检索
- **可控生成**：严格基于文档回答，不编造信息
- **Web 界面**：Streamlit 可视化操作，开箱即用

## 项目结构

```
RAG_demo/
├── src/
│   ├── __init__.py      # 包声明
│   ├── config.py        # 全局配置（路径、模型、切分参数等）
│   ├── file_parser.py   # 文件解析（txt / pdf / docx → 纯文本）
│   ├── chunker.py       # 文本切分（段落 + 句子两级，带重叠）
│   ├── llm_client.py    # DashScope API 客户端（Embedding + Chat）
│   ├── vector_db.py     # ChromaDB 操作（索引、检索、清空）
│   └── ui.py            # Streamlit 前端界面
├── app.py               # 应用入口
├── requirements.txt     # Python 依赖
└── README.md
```

## 环境要求

- Python 3.10+
- [DashScope API Key](https://dashscope.console.aliyun.com/)（阿里云灵积平台）

## 安装

```bash
# 1. 克隆或进入项目目录
cd RAG_demo

# 2. 创建虚拟环境（推荐）
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt
```

## 配置

通过环境变量设置 API Key：

```bash
# Windows (CMD):
set DASHSCOPE_API_KEY=your-api-key-here

# Windows (PowerShell):
$env:DASHSCOPE_API_KEY="your-api-key-here"

# macOS / Linux:
export DASHSCOPE_API_KEY="your-api-key-here"
```

也可以在启动后的 Web 界面侧边栏直接输入 API Key。

## 使用

```bash
streamlit run app.py
```

浏览器访问 `http://localhost:8501`，按以下步骤操作：

1. **配置**：在左侧边栏输入 DashScope API Key，选择对话模型
2. **上传**：上传 txt / pdf / docx 文档
3. **索引**：点击「构建向量数据库」，系统自动解析、切分、向量化并存储
4. **提问**：在主区域输入问题，系统检索相关文档块并生成回答

## RAG 流程

```
上传文档
  → 文件解析（txt/pdf/docx → 纯文本）
  → 文本切分（段落 → 句子，500 字/块，100 字重叠）
  → 向量化（千问 text-embedding-v3）
  → 存入 ChromaDB（余弦相似度索引）

用户提问
  → 问题向量化
  → 向量检索 Top-K 相关文档块
  → 拼接上下文 + 问题 → 千问 Chat 模型生成回答
```

## 可调参数

编辑 [src/config.py](src/config.py) 调整以下参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `CHUNK_SIZE` | 500 | 每个文本块的最大字符数 |
| `OVERLAP` | 100 | 相邻块的重叠字符数 |
| `TOP_K` | 5 | 检索返回的最相关块数 |
| `DEFAULT_MODEL` | qwen-plus | 默认对话模型 |

## 依赖

- [Streamlit](https://streamlit.io/) — Web 界面
- [ChromaDB](https://www.trychroma.com/) — 本地向量数据库
- [OpenAI SDK](https://github.com/openai/openai-python) — DashScope 兼容 API 调用
- [pypdf](https://pypi.org/project/pypdf/) — PDF 解析
- [docx2txt](https://pypi.org/project/docx2txt/) — DOCX 解析
