# Healthcare Provider Agent (AgentStack — A2A Leaf Agent)

A2A-compatible LangGraph agent that lists US healthcare providers via an MCP tool.
Packaged for deployment on [BeeAI AgentStack](https://agentstack.beeai.dev).

This is a **specialist / leaf agent**.  It can be called directly by a user
or invoked by an orchestrator agent (e.g. `patient_advisor_agent`) via the
A2A protocol.  See the [patient-advisor-agent](../patient-advisor-agent)
project for an example of agent-to-agent (A2A) communication.

---

## Role in the A2A architecture

```
User
 |
 v  A2A message/send
patient_advisor_agent (orchestrator)
 |
 v  A2A message/send
healthcare_provider_agent  <-- THIS AGENT
 |
 v  MCP tool call
mcpserver.py (list_doctors)
 |
 v
data/doctors.json
```

---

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

Set runtime env vars (e.g. `OPENAI_API_KEY`, `OPENAI_MODEL`) via the AgentStack
secrets/config interface.

---

## Related agents

| Agent | Repo | Relationship |
|---|---|---|
| `healthcare_provider_agent` | This repo | Leaf — answers provider queries directly |
| `patient_advisor_agent` | [patient-advisor-agent](../patient-advisor-agent) | Orchestrator — calls this agent via A2A |
