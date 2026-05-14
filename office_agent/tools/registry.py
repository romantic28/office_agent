from __future__ import annotations

from collections.abc import Sequence

from langchain_core.tools import BaseTool

from office_agent.tools.data_analysis import analyze_table, create_chart
from office_agent.tools.document_processing import document_to_pdf, read_document
from office_agent.tools.file_management import list_files, rename_file, search_files
from office_agent.tools.knowledge_tools import ingest_knowledge, knowledge_stats, query_knowledge
from office_agent.tools.translation import translate


TOOL_REGISTRY: dict[str, BaseTool] = {
    "translate": translate,
    "list_files": list_files,
    "search_files": search_files,
    "rename_file": rename_file,
    "read_document": read_document,
    "document_to_pdf": document_to_pdf,
    "analyze_table": analyze_table,
    "create_chart": create_chart,
    "ingest_knowledge": ingest_knowledge,
    "query_knowledge": query_knowledge,
    "knowledge_stats": knowledge_stats,
}


def load_tools(enabled: Sequence[str]) -> list[BaseTool]:
    tools: list[BaseTool] = []
    unknown: list[str] = []

    for name in enabled:
        tool = TOOL_REGISTRY.get(name)
        if tool is None:
            unknown.append(name)
            continue
        tools.append(tool)

    if unknown:
        names = ", ".join(unknown)
        raise ValueError(f"未知工具：{names}")

    return tools
