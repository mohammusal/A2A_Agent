"""Agent Stack server wrapper around the existing LangGraph + MCP agent
defined in `a2a_provider_agent.py`.
"""
# Use the Windows certificate store for TLS so corporate-intercepted HTTPS
# (e.g. Cisco/Webex laptops) is trusted. Must run before any TLS-using imports.
import truststore
truststore.inject_into_ssl()

import os

from a2a.types import Message
from a2a.utils.message import get_message_text
from agentstack_sdk.a2a.types import AgentMessage
from agentstack_sdk.server import Server
from agentstack_sdk.server.context import RunContext
from dotenv import load_dotenv

from a2a_provider_agent import run_agent

load_dotenv(override=True)

server = Server()


@server.agent()
async def healthcare_provider_agent(input: Message, context: RunContext):
    """Find US healthcare providers (doctors, psychiatrists, pediatricians, etc.) by city and state."""
    user_text = get_message_text(input)
    reply = await run_agent(user_text)
    yield AgentMessage(text=reply)


def run() -> None:
    # Bind to 0.0.0.0 so the Agent Stack platform VM (WSL/Lima) can reach
    # this process via host.docker.internal. Override with HOST env var.
    server.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
    )


if __name__ == "__main__":
    run()
