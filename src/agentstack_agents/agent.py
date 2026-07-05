# Use the Windows certificate store for TLS so corporate-intercepted HTTPS
# (e.g. Cisco/Webex laptops) is trusted. Must run before any TLS-using imports.
import truststore
truststore.inject_into_ssl()

import asyncio
import os
import sys
from typing import TYPE_CHECKING, Optional

from a2a.types import AgentCapabilities, AgentCard, AgentSkill, Message
from a2a.types import AgentCapabilities, AgentCard, AgentSkill, Message
from a2a.utils.message import get_message_text
from agentstack_sdk.a2a.types import AgentMessage
from agentstack_sdk.server import Server
from agentstack_sdk.server.context import RunContext
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_litellm import ChatLiteLLM
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection


if TYPE_CHECKING:
    from langgraph.graph.state import CompiledStateGraph


# mcpserver.py lives at the repo root (../../mcpserver.py relative to this package file).
_MCP_SERVER_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "mcpserver.py",
)

_agent_cache: Optional["CompiledStateGraph"] = None
_agent_lock = asyncio.Lock()


def _make_mcp_client() -> MultiServerMCPClient:
    return MultiServerMCPClient(
        {
            "find_healthcare_providers": StdioConnection(
                transport="stdio",
                command=sys.executable,
                args=[_MCP_SERVER_PATH],
            )
        }
    )


async def build_agent() -> "CompiledStateGraph":
    """Build the LangGraph healthcare-provider agent (loads MCP tools)."""
    model = os.getenv("OPENAI_MODEL", "openai/gpt-4o-mini")
    tools = await _make_mcp_client().get_tools()
    return create_agent(
        model=ChatLiteLLM(model=model, max_tokens=1000),
        tools=tools,
        name="HealthcareProviderAgent",
        system_prompt=(
            "Find and list healthcare providers using the available MCP tool. "
            "Only provide information returned by the tool. Do not make up or infer details."
        ),
    )


async def run_agent(user_text: str) -> str:
    """Invoke the agent on a single user message and return the final text reply."""
    global _agent_cache
    if _agent_cache is None:
        async with _agent_lock:
            if _agent_cache is None:
                _agent_cache = await build_agent()
    response = await _agent_cache.ainvoke(
        {"messages": [{"role": "user", "content": user_text}]}
    )
    return response["messages"][-1].content


def build_agent_card(host: str, port: int) -> AgentCard:
    return AgentCard(
        name="HealthcareProviderAgent",
        description="Find healthcare providers by location and specialty.",
        url=f"http://{host}:{port}/",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=False),
        skills=[
            AgentSkill(
                id="find_healthcare_providers",
                name="Find Healthcare Providers",
                description="Finds providers based on location/specialty.",
                tags=["healthcare", "providers", "doctor", "psychiatrist"],
                examples=[
                    "Are there any Psychiatrists near me in Boston, MA?",
                    "Find a pediatrician in Springfield, IL.",
                ],
            )
        ],
    )


def main() -> None:
    """Legacy entry point: run the standalone A2A server via langgraph-a2a-server."""
    from langgraph_a2a_server import A2AServer  # lazy import so Agent Stack path doesn't need it
    from helpers import setup_env  # lazy import; helpers.py is at repo root, not in package

    print("Running Healthcare Provider Agent")
    setup_env()

    host = os.getenv("AGENT_HOST", "localhost")
    port = int(os.getenv("PROVIDER_AGENT_PORT", "8080"))

    agent = asyncio.run(build_agent())
    agent_card = build_agent_card(host, port)

    server = A2AServer(graph=agent, agent_card=agent_card, host=host, port=port)
    server.serve(app_type="starlette")


# --- Agent Stack server wrapper (entry point: `server` console script) ---

load_dotenv(override=True)

server = Server()


@server.agent(
    skills=[
        AgentSkill(
            id="find_healthcare_providers",
            name="Find Healthcare Providers",
            description="Finds US doctors, psychiatrists, and other providers by city and state.",
            tags=["healthcare", "providers", "doctor", "psychiatrist"],
            examples=["Are there any Psychiatrists in Austin, TX?"],
        )
    ]
)
async def healthcare_provider_agent(input: Message, context: RunContext):
    """Find US healthcare providers (doctors, psychiatrists, pediatricians, etc.) by city and state."""
    user_text = get_message_text(input)
    reply = await run_agent(user_text)
    yield AgentMessage(text=reply)


def run() -> None:
    """Agent Stack entry point — referenced by `[project.scripts] server` in pyproject.toml."""
    # Bind to 0.0.0.0 so the Agent Stack platform VM (WSL/Lima) can reach
    # this process via host.docker.internal. Override with HOST env var.
    server.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
    )


if __name__ == "__main__":
    main()
