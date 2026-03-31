# Agent Teams Demo

Demonstrates `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` — a team of specialized Claude subagents
that work in parallel to analyze a codebase, then synthesize their findings into a single report.

## How It Works

```
┌─────────────────────────────────────────────────┐
│              Orchestrator Agent                  │
│  (coordinates team, synthesizes final report)    │
└──────┬──────────┬──────────┬──────────┬─────────┘
       │          │          │          │
       ▼          ▼          ▼          ▼
  Security   Performance   Style    Test Coverage
  Reviewer    Analyzer    Checker    Analyst
```

The orchestrator dispatches all four specialists **concurrently** using the `Agent` tool,
waits for results, then writes a unified Markdown report.

## Setup

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your API key:

```bash
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY
```

## Usage

### Full code review (4 agents)

```bash
python main.py /path/to/your/project
```

### Focused security + performance review (2 agents)

```bash
python examples/analyze_code.py /path/to/file.py
```

### Project overview report (3 agents)

```bash
python examples/research_report.py /path/to/your/project
```

## Agent Definitions

| Agent | Specialty |
|---|---|
| `security-reviewer` | OWASP Top 10, hardcoded secrets, unsafe functions |
| `performance-analyzer` | Algorithmic complexity, N+1 queries, blocking I/O |
| `style-checker` | Naming, function length, dead code, docstrings |
| `test-coverage-analyst` | Missing tests, weak assertions, untested edge cases |

Each agent is defined in `agents/definitions.py` as an `AgentDefinition` with a
focused `prompt` and a restricted tool set (`Read`, `Glob`, `Grep`).

## Enabling Agent Teams

Set the environment variable before running:

```bash
export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1
```

Or add it to your `.env` file. This enables the parallel agent execution model in Claude Code.

## Project Structure

```
.
├── main.py                  # Full 4-agent code review pipeline
├── agents/
│   ├── __init__.py
│   └── definitions.py       # All agent team definitions
├── examples/
│   ├── analyze_code.py      # 2-agent focused file review
│   └── research_report.py   # 3-agent project overview
├── requirements.txt
└── .env.example
```
