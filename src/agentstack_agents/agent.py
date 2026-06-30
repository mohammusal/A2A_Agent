"""Agent Stack wrapper around the existing LangGraph + MCP healthcare agent."""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import Any

from a2a.types import Message
from a2a.utils.message import get_message_text
from agentstack_sdk.a2a.types import AgentMessage
from agentstack_sdk.server import Server
from agentstack_sdk.server.context import RunContext
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_litellm import ChatLiteLLM
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection

load_dotenv(override=True)

# mcpserver.py lives at the repo root (../../mcpserver.py from this file).
_MCP_SERVER_PATH = Path(__file__).resolve().parents[2] / "mcpserver.py"

server = Server()

_agent: Any = None
_agent_lock = asyncio.Lock()


async def _build_agent() -> Any:
    mcp_client = MultiServerMCPClient(
        {
            "find_healthcare_providers": StdioConnection(
                transport="stdio",
                command=sys.executable,
                args=[str(_MCP_SERVER_PATH)],
            )
        }
    )
    tools = await mcp_client.get_tools()
    return create_agent(
        model=ChatLiteLLM(
            model=os.getenv("OPENAI_MODEL", "openai/gpt-4o-mini"),
            max_tokens=1000,
        ),
        tools=tools,
        name="HealthcareProviderAgent",
        system_prompt=(
            "Find and list healthcare providers using the available MCP tool. "
            "Only provide information returned by the tool. Do not make up details."
        ),
    )


async def _get_agent() -> Any:
    global _agent
    if _agent is None:
        async with _agent_lock:
            if _agent is None:
                _agent = await _build_agent()
    return _agent


@server.agent()
async def healthcare_provider_agent(input: Message, context: RunContext):
    """Find healthcare providers (doctors, psychiatrists, pediatricians, etc.) by US city and state."""
    user_text = get_message_text(input)
    agent = await _get_agent()
    response = await agent.ainvoke({"messages": [{"role": "user", "content": user_text}]})
    yield AgentMessage(text=response["messages"][-1].content)


def run() -> None:
    server.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
    )


if __name__ == "__main__":
    run()
