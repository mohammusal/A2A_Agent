import warnings

import nest_asyncio
from a2a.types import AgentCard
from dotenv import load_dotenv


def setup_env() -> None:
    """Initializes the environment by loading .env and applying nest_asyncio."""
    load_dotenv(override=True)
    nest_asyncio.apply()
    warnings.filterwarnings("ignore", category=UserWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)


def display_agent_card(agent_card: AgentCard) -> None:
    """Prints an AgentCard to stdout (no IPython dependency)."""

    def esc(text: str) -> str:
        return str(text).replace("|", r"\|")

    print("\n### Agent Card Details")
    print(f"  Name:             {agent_card.name}")
    print(f"  Description:      {agent_card.description}")
    print(f"  Version:          {agent_card.version}")
    print(f"  URL:              {agent_card.url}")
    print(f"  Protocol Version: {agent_card.protocol_version}")

    if agent_card.skills:
        print("\n  Skills:")
        for skill in agent_card.skills:
            examples = ", ".join(skill.examples) if skill.examples else "N/A"
            print(f"    - {skill.name}: {skill.description}")
            print(f"      Examples: {examples}")