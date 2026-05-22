"""Streamlit 前端界面"""

import streamlit as st

from .config import get_api_key, MODEL_OPTIONS, DEFAULT_MODEL, ALLOWED_FILE_TYPES
from .llm_client import create_client, generate_answer
from .vector_db import index_files, search_similar, clear_database, get_chunk_count


def _setup_page() -> None:
    st.set_page_config(page_title="RAG 问答系统", layout="wide")
    st.title("RAG 问答系统")
    st.caption("千问大模型 + 本地向量数据库 | 支持 txt / pdf / docx")


def _render_sidebar() -> None:
    with st.sidebar:
        st.header("配置")

        api_key = st.text_input(
            "DashScope API Key",
            type="password",
            value=get_api_key(),
            key="api_key_input",
        )
        st.session_state["api_key"] = api_key

        st.selectbox(
            "对话模型",
            options=MODEL_OPTIONS,
            index=MODEL_OPTIONS.index(DEFAULT_MODEL),
            key="model",
        )

        st.divider()
        st.header("上传文档")

        uploaded_files = st.file_uploader(
            "选择文件",
            type=ALLOWED_FILE_TYPES,
            accept_multiple_files=True,
        )

        if uploaded_files and st.button(
            "构建向量数据库", type="primary", use_container_width=True
        ):
            _handle_indexing(uploaded_files)

        st.divider()
        st.metric("已索引文本块", get_chunk_count())

        if st.button("清空数据库", use_container_width=True):
            _handle_clear()


def _handle_indexing(uploaded_files) -> None:
    api_key = st.session_state.get("api_key")
    if not api_key:
        st.error("请先输入 DashScope API Key")
        return

    files_data = [(f.name, f.read()) for f in uploaded_files]
    with st.spinner("正在解析文件、向量化、存储..."):
        try:
            client = create_client(api_key)
            added = index_files(client, files_data)
            if added:
                st.success(f"完成！新增 {added} 个文本块")
            else:
                st.info("所有文件均已索引，无新增")
        except Exception as e:
            st.error(f"构建失败: {e}")


def _handle_clear() -> None:
    try:
        clear_database()
        st.success("数据库已清空")
        st.rerun()
    except Exception as e:
        st.error(f"清空失败: {e}")


def _render_main() -> None:
    st.header("问答")

    query = st.text_input("输入你的问题", placeholder="基于上传的文档提问...")

    if not query:
        return

    api_key = st.session_state.get("api_key")
    if not api_key:
        st.warning("请先在侧边栏输入 DashScope API Key")
        return

    if get_chunk_count() == 0:
        st.warning("请先上传文档并构建向量数据库")
        return

    with st.spinner("检索中..."):
        try:
            client = create_client(api_key)
            sources = search_similar(client, query)
        except Exception as e:
            st.error(f"检索失败: {e}")
            return

    if not sources:
        st.warning("未在文档中找到相关内容")
        return

    try:
        client = create_client(api_key)
        model = st.session_state.get("model", DEFAULT_MODEL)
        docs = [doc for doc, _ in sources]
        answer = generate_answer(client, query, docs, model=model)
    except Exception as e:
        st.error(f"生成回答失败: {e}")
        return

    st.markdown("### 回答")
    st.markdown(answer)

    with st.expander(f"检索来源（{len(sources)} 条）"):
        for i, (doc, meta) in enumerate(sources, 1):
            src_name = meta.get("source", "unknown")
            st.caption(f"来源 {i} — {src_name}")
            preview = doc[:500] + ("..." if len(doc) > 500 else "")
            st.code(preview, language=None)


def run() -> None:
    """Streamlit 应用入口。"""
    _setup_page()
    _render_sidebar()
    _render_main()
