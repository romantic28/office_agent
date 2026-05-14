from __future__ import annotations

import gradio as gr

from office_agent.agent.core import OfficeAgent
from office_agent.config.settings import UIConfig


def create_ui(agent: OfficeAgent, config: UIConfig) -> gr.Blocks:
    def respond(message: str, history: list[dict[str, str]]) -> str:
        if not message.strip():
            return "请输入你的办公任务。"
        return agent.invoke(message)

    chatbot = gr.Chatbot(type="messages", height=520)
    demo = gr.ChatInterface(
        fn=respond,
        chatbot=chatbot,
        title=config.title,
        description=config.description,
        examples=[
            "把这句话翻译成英文：请明天下午三点参加项目例会。",
            "帮我润色这段中文，让它更适合商务邮件。",
            "介绍一下你当前支持哪些办公能力。",
        ],
    )
    return demo
