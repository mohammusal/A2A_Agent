"""
Standalone test script replacing notebook sections 6.2 cells.
Run this to verify the MCP + LangGraph agent works before starting the A2A server.
"""
import asyncio
import os
import sys

from langchain.agents import create_agent
from langchain_litellm import ChatLiteLLM
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.sessions import StdioConnection

from helpers import setup_env


async def main() -> None:
    setup_env()

    model_name = os.getenv("OPENAI_MODEL", "openai/gpt-4o-mini")

    mcp_client = MultiServerMCPClient(
        {
            "find_healthcare_providers": StdioConnection(
                transport="stdio",
                command=sys.executable,
                args=["mcpserver.py"],
            )
        }
    )

    tools = await mcp_client.get_tools()

    agent = create_agent(
        model=ChatLiteLLM(
            model=model_name,
            max_tokens=1000,
        ),
        tools=tools,
        name="HealthcareProviderAgent",
        system_prompt=(
            "Your task is to find and list healthcare providers using the "
            "find_healthcare_providers MCP Tool based on the user's query. "
            "IMPORTANT: Only respond with provider information provided by the tool."
        ),
    )

    prompt = "I'm based in Austin, TX. Are there any Psychiatrists near me?"
    print(f"User: {prompt}\n")

    response = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        }
    )

    print("Agent response:")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())