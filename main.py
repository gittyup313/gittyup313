"""
Multi-Agent Code Analysis Pipeline
===================================
Demonstrates CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS by running a team of
specialized subagents in parallel to analyze a codebase, then synthesizing
their findings into a single report.

Usage:
    python main.py [path_to_analyze]

    If no path is given, analyzes the current directory.

Environment:
    ANTHROPIC_API_KEY               - required
    CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1  - enables agent teams in Claude Code
"""
import sys
import os
import anyio
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage, SystemMessage
from agents import AGENT_TEAM

console = Console()


ORCHESTRATOR_PROMPT_TEMPLATE = """
You are the lead code reviewer orchestrating a team of specialist agents.
Your job is to coordinate a thorough code review of the codebase at: {target_path}

You have four specialist subagents available via the Agent tool:
- **security-reviewer**: finds security vulnerabilities
- **performance-analyzer**: finds performance bottlenecks
- **style-checker**: reviews code style and maintainability
- **test-coverage-analyst**: assesses test coverage gaps

Steps:
1. Use the Agent tool to dispatch ALL FOUR specialists concurrently (call Agent four times in
   the same response so they run in parallel). Pass each one a clear task like:
   "Review the code at {target_path} for [your specialty] issues."

2. Wait for all four to complete.

3. Synthesize their findings into a single Markdown report with these sections:
   ## Code Review Report
   ### Summary
   (2-3 sentence executive summary)

   ### Security Findings
   (table or list from security-reviewer)

   ### Performance Findings
   (table or list from performance-analyzer)

   ### Style & Maintainability
   (table or list from style-checker)

   ### Test Coverage Gaps
   (table or list from test-coverage-analyst)

   ### Top 5 Priorities
   (the five most important issues across all categories, ranked by severity)

Be concise. Focus on actionable findings.
"""


async def run_analysis(target_path: str) -> str:
    """Run the full agent-team code analysis and return the report."""
    prompt = ORCHESTRATOR_PROMPT_TEMPLATE.format(target_path=target_path)

    console.print(Panel(
        f"[bold cyan]Analyzing:[/bold cyan] {target_path}\n"
        "[dim]Dispatching specialist agents...[/dim]",
        title="[bold]Agent Teams Code Review[/bold]",
        border_style="cyan",
    ))

    session_id = None
    report = ""

    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            cwd=target_path,
            allowed_tools=["Read", "Glob", "Grep", "Agent"],
            permission_mode="default",
            agents=AGENT_TEAM,
            max_turns=30,
        ),
    ):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.data.get("session_id")
            console.print(f"[dim]Session: {session_id}[/dim]")

        elif isinstance(message, ResultMessage):
            report = message.result

    return report


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    target = str(Path(target).resolve())

    if not Path(target).exists():
        console.print(f"[red]Error:[/red] Path does not exist: {target}")
        sys.exit(1)

    report = anyio.run(run_analysis, target)

    console.print("\n")
    console.print(Panel(
        Markdown(report),
        title="[bold green]Analysis Complete[/bold green]",
        border_style="green",
        padding=(1, 2),
    ))


if __name__ == "__main__":
    main()
