# Healthcare Provider Agent (Agent Stack)

A2A-compatible LangGraph agent that lists US healthcare providers via an MCP tool.
Packaged for deployment on [BeeAI Agent Stack](https://agentstack.beeai.dev).

## Project layout

- `src/agentstack_agents/agent.py` — Agent Stack server wrapper (entry point: `server`)
- `mcpserver.py` — FastMCP server exposing `list_doctors`
- `data/doctors.json` — sample provider data
- `Dockerfile` — production image (`python:3.13-alpine` + `uv`)
- `pyproject.toml` — `uv`-managed dependencies and `server` console script

## Local development

```powershell
# 1. Install uv (one-time): https://docs.astral.sh/uv/getting-started/installation/
# 2. Sync dependencies
uv sync

# 3. Set OPENAI_API_KEY in .env
# 4. Run the Agent Stack server locally
uv run server
```

## Deploy to Agent Stack

```bash
# After pushing this folder to a GitHub repo
agentstack add https://github.com/<your-org>/<your-repo>

# Verify
agentstack list

# Test
agentstack run healthcare_provider_agent "Are there any Psychiatrists in Austin, TX?"
```

Set runtime env vars (e.g. `OPENAI_API_KEY`, `OPENAI_MODEL`) via the Agent Stack
secrets/config interface.
