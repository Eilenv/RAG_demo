"""DashScope API 客户端：Embedding + Chat Completion"""

from openai import OpenAI

from .config import DASHSCOPE_BASE_URL, EMBEDDING_MODEL, DEFAULT_MODEL


def create_client(api_key: str) -> OpenAI:
    """创建 DashScope 兼容的 OpenAI 客户端。

    Args:
        api_key: DashScope API Key。

    Returns:
        配置好的 OpenAI 客户端实例。
    """
    return OpenAI(
        api_key=api_key,
        base_url=DASHSCOPE_BASE_URL,
    )


def embed_texts(client: OpenAI, texts: list[str]) -> list[list[float]]:
    """调用千问 Embedding 模型将文本批量转向量。

    Args:
        client: 已配置的 OpenAI 客户端。
        texts: 待向量化的文本列表。

    Returns:
        与 texts 等长的向量列表。
    """
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def generate_answer(
    client: OpenAI,
    query: str,
    context_docs: list[str],
    model: str | None = None,
) -> str:
    """基于检索到的文档上下文生成回答。

    Args:
        client: 已配置的 OpenAI 客户端。
        query: 用户原始问题。
        context_docs: 检索到的相关文档块列表。
        model: 使用的对话模型名称，默认 qwen-plus。

    Returns:
        模型生成的回答文本。
    """
    model = model or DEFAULT_MODEL
    context = "\n\n---\n\n".join(context_docs)

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个专业问答助手。请严格根据以下文档内容回答用户问题。"
                    "如果文档中没有相关信息，请明确说'文档中未找到相关信息'。不要编造任何信息。"
                ),
            },
            {
                "role": "user",
                "content": f"文档内容：\n{context}\n\n问题：{query}",
            },
        ],
        temperature=0.3,
    )

    return resp.choices[0].message.content
