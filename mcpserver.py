import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("doctorserver")

# Load doctor data from JSON file (resolved relative to this script so the
# server works regardless of the caller's cwd).
_DATA_FILE = Path(__file__).resolve().parent / "data" / "doctors.json"
doctors: list = json.loads(_DATA_FILE.read_text(encoding="utf-8"))


@mcp.tool()
def list_doctors(state: str | None = None, city: str | None = None) -> list[dict]:
    """Returns a list of doctors practicing in a specific location (case-insensitive).

    Args:
        state: The two-letter state code (e.g., "CA" for California).
        city: The name of the city or town (e.g., "Boston").

    Returns:
        A list of doctor dicts matching the criteria, or an error dict if
        no search criteria are provided.
    """
    if not state and not city:
        return [{"error": "Please provide a state or a city."}]

    target_state = state.strip().lower() if state else None
    target_city = city.strip().lower() if city else None

    return [
        doc
        for doc in doctors
        if (not target_state or doc["address"]["state"].lower() == target_state)
        and (not target_city or doc["address"]["city"].lower() == target_city)
    ]


if __name__ == "__main__":
    mcp.run(transport="stdio")