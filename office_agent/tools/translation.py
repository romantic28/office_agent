from __future__ import annotations

from langchain_core.tools import tool


@tool("translate")
def translate(text: str, target_language: str = "中文", source_language: str = "auto") -> str:
    """Translate text into the target language. Use this for translation, bilingual writing, or polishing requests."""
    if not text.strip():
        return "请输入需要翻译的文本。"

    return (
        "翻译工具已收到请求。\n"
        f"源语言：{source_language}\n"
        f"目标语言：{target_language}\n"
        f"待翻译文本：{text}\n\n"
        "请让 LLM 基于以上信息输出准确、自然、适合办公场景的译文。"
    )
