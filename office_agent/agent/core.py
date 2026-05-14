from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


class OfficeAgent:
    def __init__(self, llm: BaseChatModel, tools: list[BaseTool], system_prompt: str, recursion_limit: int = 12) -> None:
        self.system_prompt = system_prompt
        self.recursion_limit = recursion_limit
        self.tools = tools
        self.llm = llm.bind_tools(tools) if tools else llm
        self.graph = self._build_graph()

    def _build_graph(self):
        builder = StateGraph(AgentState)
        builder.add_node("agent", self._call_model)

        if self.tools:
            builder.add_node("tools", ToolNode(self.tools))
            builder.add_conditional_edges("agent", self._should_continue, {"tools": "tools", END: END})
            builder.add_edge("tools", "agent")
        else:
            builder.add_edge("agent", END)

        builder.set_entry_point("agent")
        return builder.compile()

    def _call_model(self, state: AgentState) -> dict[str, list[BaseMessage]]:
        messages = [SystemMessage(content=self.system_prompt), *state["messages"]]
        response = self.llm.invoke(messages)
        return {"messages": [response]}

    @staticmethod
    def _should_continue(state: AgentState) -> str:
        last_message = state["messages"][-1]
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"
        return END

    def invoke(self, user_message: str, history: list[BaseMessage] | None = None) -> str:
        messages: list[BaseMessage] = [*(history or []), HumanMessage(content=user_message)]
        result = self.graph.invoke(
            {"messages": messages},
            config={"recursion_limit": self.recursion_limit},
        )
        final_message = result["messages"][-1]
        return str(final_message.content)
