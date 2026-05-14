from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import Runnable
from pydantic import Field

from office_agent.config.settings import LLMConfig


class DummyChatModel(BaseChatModel):
    model_name: str = "dummy"
    temperature: float = 0.0
    bound_tools: list[object] = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "dummy-chat-model"

    def bind_tools(self, tools: list[object], **kwargs: object) -> Runnable:
        return self.model_copy(update={"bound_tools": tools})

    def _generate(self, messages: list, stop: list[str] | None = None, run_manager=None, **kwargs: object) -> ChatResult:
        user_text = ""
        for message in reversed(messages):
            if getattr(message, "type", "") == "human":
                user_text = str(message.content)
                break

        content = (
            "当前使用 dummy 模型，未连接真实 LLM。"
            "你可以在 config.yaml 中切换到 openai 或 ollama。\n\n"
            f"收到的问题：{user_text}"
        )
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])


def create_chat_model(config: LLMConfig) -> BaseChatModel:
    if config.provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=config.model,
            temperature=config.temperature,
            api_key=None,
        )

    if config.provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=config.model,
            temperature=config.temperature,
            base_url=config.base_url,
        )

    return DummyChatModel(model_name=config.model, temperature=config.temperature)
