from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_HF_ENDPOINT = "https://hf-mirror.com"

project_root = Path(__file__).resolve().parents[1]
load_dotenv(project_root / ".env", override=False)
os.environ["HF_ENDPOINT"] = os.getenv("HF_ENDPOINT", DEFAULT_HF_ENDPOINT) or DEFAULT_HF_ENDPOINT

from office_agent.agent.core import OfficeAgent
from office_agent.config.settings import load_settings
from office_agent.llm.factory import create_chat_model
from office_agent.tools.registry import load_tools
from office_agent.ui.gradio_app import create_ui


def build_agent() -> tuple[OfficeAgent, object]:
    settings = load_settings()
    llm = create_chat_model(settings.llm)
    tools = load_tools(settings.tools.enabled)
    agent = OfficeAgent(
        llm=llm,
        tools=tools,
        system_prompt=settings.agent.system_prompt,
        recursion_limit=settings.agent.recursion_limit,
    )
    return agent, settings


def main() -> None:
    agent, settings = build_agent()
    demo = create_ui(agent, settings.ui)
    demo.launch(
        server_name=settings.ui.server_name,
        server_port=settings.ui.server_port,
        share=settings.ui.share,
    )


if __name__ == "__main__":
    main()
