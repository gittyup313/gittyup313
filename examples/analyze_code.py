"""
Example: Analyze a specific file using a focused two-agent team.

Demonstrates a lightweight agent team (security + performance only)
for quick targeted reviews.
"""
import anyio
import sys
from pathlib import Path

from claude_agent_sdk import query, ClaudeAgentOptions, AgentDefinition, ResultMessage

from agents import AGENT_TEAM


async def focused_review(file_path: str) -> str:
    """Run a focused security + performance review on a single file."""
    prompt = f"""
    Review the file at: {file_path}

    Use the Agent tool to dispatch these two specialists in parallel:
    1. security-reviewer — check for security vulnerabilities
    2. performance-analyzer — check for performance issues

    Then summarize the combined findings in 10 lines or less.
    """

    result = ""
    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            cwd=str(Path(file_path).parent),
            allowed_tools=["Read", "Glob", "Grep", "Agent"],
            agents={
                "security-reviewer": AGENT_TEAM["security-reviewer"],
                "performance-analyzer": AGENT_TEAM["performance-analyzer"],
            },
            max_turns=15,
        ),
    ):
        if isinstance(message, ResultMessage):
            result = message.result

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python examples/analyze_code.py <file_path>")
        sys.exit(1)

    output = anyio.run(focused_review, sys.argv[1])
    print(output)
