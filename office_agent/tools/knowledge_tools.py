from __future__ import annotations

from langchain_core.tools import tool

from office_agent.knowledge.local_kb import LocalKnowledgeBase


@tool("ingest_knowledge")
def ingest_knowledge(path: str) -> str:
    """Import a file or directory into the local knowledge base for later RAG question answering."""
    try:
        result = LocalKnowledgeBase().ingest_path(path)
        return str(result["message"])
    except Exception as exc:
        return f"导入知识库失败：{exc}"


@tool("query_knowledge")
def query_knowledge(question: str, top_k: int | None = None) -> str:
    """Search the local knowledge base and return relevant context for answering user questions."""
    try:
        return LocalKnowledgeBase().query(question, top_k=top_k)
    except Exception as exc:
        return f"知识库检索失败：{exc}"


@tool("knowledge_stats")
def knowledge_stats() -> str:
    """Show local knowledge base status, including storage path and chunk count."""
    try:
        return LocalKnowledgeBase().stats()
    except Exception as exc:
        return f"读取知识库状态失败：{exc}"
