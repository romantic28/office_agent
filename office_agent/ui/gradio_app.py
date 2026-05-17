from __future__ import annotations

import gradio as gr
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from office_agent.agent.core import OfficeAgent
from office_agent.config.settings import UIConfig


def _history_to_messages(history: list[dict[str, str]]) -> list[BaseMessage]:
    messages: list[BaseMessage] = []
    for item in history:
        role = item.get("role")
        content = item.get("content") or ""
        if not content:
            continue
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    return messages


def create_ui(agent: OfficeAgent, config: UIConfig) -> gr.Blocks:
    def respond(message: str, history: list[dict[str, str]]) -> str:
        if not message.strip():
            return "请输入你的办公任务。"
        return agent.invoke(message, history=_history_to_messages(history))

    chatbot = gr.Chatbot(type="messages", height=520)
    demo = gr.ChatInterface(
        fn=respond,
        chatbot=chatbot,
        title=config.title,
        description=config.description,
        examples=[
            "把这句话翻译成英文：请明天下午三点参加项目例会。",
            "导入 README.md 到知识库",
            "基于知识库回答：这个项目当前支持哪些能力？",
            "分析 data/sales.csv 的数据结构和缺失值。",
        ],
    )
    return demo
