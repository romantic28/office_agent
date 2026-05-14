from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    provider: Literal["openai", "ollama", "dummy"] = "dummy"
    model: str = "gpt-4o-mini"
    temperature: float = 0.2
    api_key_env: str = "OPENAI_API_KEY"
    base_url: str = "http://localhost:11434"


class AgentConfig(BaseModel):
    system_prompt: str = "你是一个日常办公 Agent。"
    recursion_limit: int = 12


class ToolsConfig(BaseModel):
    enabled: list[str] = Field(default_factory=lambda: ["translate"])


class SecurityConfig(BaseModel):
    allowed_paths: list[str] = Field(default_factory=lambda: ["."])


class KnowledgeBaseConfig(BaseModel):
    persist_directory: str = ".office_agent/kb"
    collection_name: str = "office_documents"
    embedding_model: str = "paraphrase-multilingual-MiniLM-L12-v2"
    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 4


class UIConfig(BaseModel):
    title: str = "日常办公 Agent"
    description: str = "支持自然语言交互和工具调用的办公助手。"
    server_name: str = "127.0.0.1"
    server_port: int = 7860
    share: bool = False


class Settings(BaseModel):
    llm: LLMConfig = Field(default_factory=LLMConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    tools: ToolsConfig = Field(default_factory=ToolsConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    knowledge_base: KnowledgeBaseConfig = Field(default_factory=KnowledgeBaseConfig)
    ui: UIConfig = Field(default_factory=UIConfig)


def load_settings(config_path: str | Path = "config.yaml") -> Settings:
    load_dotenv()
    path = Path(config_path)
    if not path.exists():
        fallback = Path("config.example.yaml")
        if fallback.exists():
            path = fallback
        else:
            return Settings()

    with path.open("r", encoding="utf-8") as file:
        raw = yaml.safe_load(file) or {}
    return Settings.model_validate(raw)
