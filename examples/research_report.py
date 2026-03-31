"""
Example: Research pipeline using agent teams.

Demonstrates a different use case: a team of research agents that each
investigate a sub-topic, then an orchestrator synthesizes a report.
"""
import anyio
from claude_agent_sdk import query, ClaudeAgentOptions, AgentDefinition, ResultMessage


RESEARCH_AGENTS = {
    "codebase-explorer": AgentDefinition(
        description="Explores the codebase structure: languages, frameworks, entry points.",
        prompt=(
            "You explore codebases. Given a directory, use Glob and Read to:\n"
            "1. List all top-level files and directories\n"
            "2. Identify the primary programming language(s)\n"
            "3. Find configuration files (package.json, pyproject.toml, Makefile, etc.)\n"
            "4. Identify entry points (main.py, index.ts, app.py, cmd/, etc.)\n"
            "5. Summarize the overall architecture in 3-5 bullet points."
        ),
        tools=["Read", "Glob", "Grep"],
    ),

    "dependency-auditor": AgentDefinition(
        description="Audits dependencies: versions, known issues, outdated packages.",
        prompt=(
            "You audit project dependencies. Given a directory:\n"
            "1. Find dependency manifests (requirements.txt, package.json, go.mod, Gemfile, etc.)\n"
            "2. List all direct dependencies with their pinned versions\n"
            "3. Flag any obviously outdated major versions (e.g., Python 2, old major versions)\n"
            "4. Note any dev dependencies that appear in production configs\n"
            "5. Summarize dependency health in 3-5 bullet points."
        ),
        tools=["Read", "Glob", "Grep"],
    ),

    "documentation-reviewer": AgentDefinition(
        description="Reviews documentation quality: README, API docs, inline comments.",
        prompt=(
            "You review documentation quality. Given a directory:\n"
            "1. Find and read the README (any format)\n"
            "2. Check if there's a CONTRIBUTING guide, changelog, or API docs\n"
            "3. Sample 3-5 source files to assess inline comment quality\n"
            "4. Note missing documentation for public APIs\n"
            "5. Summarize documentation health in 3-5 bullet points."
        ),
        tools=["Read", "Glob", "Grep"],
    ),
}


async def run_project_report(target_path: str) -> str:
    prompt = f"""
    Generate a comprehensive project overview report for the codebase at: {target_path}

    Use the Agent tool to dispatch ALL THREE specialists concurrently:
    - codebase-explorer: understand the project structure
    - dependency-auditor: review dependencies
    - documentation-reviewer: assess documentation

    Then write a Markdown report:

    ## Project Overview Report

    ### Architecture
    (from codebase-explorer)

    ### Dependencies
    (from dependency-auditor)

    ### Documentation
    (from documentation-reviewer)

    ### Recommendations
    (top 3 actionable improvements based on all findings)
    """

    result = ""
    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            cwd=target_path,
            allowed_tools=["Read", "Glob", "Grep", "Agent"],
            agents=RESEARCH_AGENTS,
            max_turns=25,
        ),
    ):
        if isinstance(message, ResultMessage):
            result = message.result

    return result


if __name__ == "__main__":
    import sys
    import os
    from pathlib import Path

    target = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    target = str(Path(target).resolve())
    output = anyio.run(run_project_report, target)
    print(output)
