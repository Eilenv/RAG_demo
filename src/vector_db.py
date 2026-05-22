"""ChromaDB 向量数据库操作"""

import hashlib

import chromadb
from openai import OpenAI

from .config import DB_DIR, COLLECTION_NAME, TOP_K
from .file_parser import parse_file
from .chunker import chunk_text
from .llm_client import embed_texts


def get_collection() -> chromadb.Collection:
    """获取或创建 ChromaDB collection（余弦相似度）。"""
    client = chromadb.PersistentClient(path=DB_DIR)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def index_files(
    api_client: OpenAI,
    files: list[tuple[str, bytes]],
) -> int:
    """解析文件、切分、向量化并写入向量数据库。

    Args:
        api_client: DashScope API 客户端。
        files: (文件名, 文件字节) 元组列表。

    Returns:
        新增的文本块数量。已索引过的文件（MD5 去重）会被跳过。
    """
    collection = get_collection()
    total_added = 0

    for filename, content in files:
        fhash = hashlib.md5(content).hexdigest()

        existing = collection.get(where={"hash": fhash})
        if existing["ids"]:
            continue

        text = parse_file(filename, content)
        chunks = chunk_text(text)
        if not chunks:
            continue

        embeddings = embed_texts(api_client, chunks)

        ids = [f"{fhash}_{i}" for i in range(len(chunks))]
        metadatas = [{"hash": fhash, "source": filename} for _ in chunks]

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
        )
        total_added += len(chunks)

    return total_added


def search_similar(
    api_client: OpenAI,
    query: str,
) -> list[tuple[str, dict]]:
    """向量检索：返回与 query 最相似的文档块。

    Args:
        api_client: DashScope API 客户端。
        query: 查询文本。

    Returns:
        [(文档内容, 元数据), ...] 列表，按相似度降序排列。
    """
    collection = get_collection()
    q_emb = embed_texts(api_client, [query])[0]
    results = collection.query(query_embeddings=[q_emb], n_results=TOP_K)

    docs = results["documents"][0] if results["documents"] else []
    metas = results["metadatas"][0] if results["metadatas"] else []

    return list(zip(docs, metas))


def clear_database() -> None:
    """删除整个 collection，清空所有索引数据。"""
    client = chromadb.PersistentClient(path=DB_DIR)
    client.delete_collection(COLLECTION_NAME)


def get_chunk_count() -> int:
    """返回当前已索引的文本块总数。"""
    try:
        return get_collection().count()
    except Exception:
        return 0
