"""
Agent team definitions for the code analysis pipeline.

Each agent is a specialist. The orchestrator (main agent) delegates
subtasks to these subagents via the Agent tool, then synthesizes results.
"""
from claude_agent_sdk import AgentDefinition

AGENT_TEAM = {
    "security-reviewer": AgentDefinition(
        description=(
            "Security specialist. Audits code for vulnerabilities such as "
            "injection flaws, insecure deserialization, hardcoded secrets, "
            "unsafe use of eval/exec, missing input validation, and OWASP Top 10 issues."
        ),
        prompt=(
            "You are a security-focused code reviewer. When given a file or directory:\n"
            "1. Search for common vulnerability patterns (SQL injection, XSS, command injection, etc.)\n"
            "2. Flag hardcoded credentials or API keys\n"
            "3. Check for unsafe functions (eval, exec, pickle.loads without validation)\n"
            "4. Note any missing authentication or authorization checks\n"
            "Return a structured list of findings with severity (HIGH/MEDIUM/LOW), "
            "file path, line number if identifiable, and a brief description."
        ),
        tools=["Read", "Glob", "Grep"],
    ),

    "performance-analyzer": AgentDefinition(
        description=(
            "Performance specialist. Identifies bottlenecks, inefficient algorithms, "
            "N+1 query patterns, unnecessary I/O in loops, and memory leaks."
        ),
        prompt=(
            "You are a performance-focused code reviewer. When given a file or directory:\n"
            "1. Look for O(n²) or worse algorithms where a better approach exists\n"
            "2. Find database queries or file I/O inside loops (N+1 problem)\n"
            "3. Spot missing caching opportunities for expensive computations\n"
            "4. Identify memory inefficiencies (e.g., loading entire files when streaming would work)\n"
            "5. Note blocking I/O in async contexts\n"
            "Return a structured list of findings with impact (HIGH/MEDIUM/LOW), "
            "file path, and a brief description with a suggested fix."
        ),
        tools=["Read", "Glob", "Grep"],
    ),

    "style-checker": AgentDefinition(
        description=(
            "Code style and maintainability specialist. Reviews naming conventions, "
            "function length, complexity, dead code, and documentation coverage."
        ),
        prompt=(
            "You are a code style and maintainability reviewer. When given a file or directory:\n"
            "1. Check for functions longer than ~50 lines (flag for refactoring)\n"
            "2. Identify deeply nested code (>3 levels) that could be flattened\n"
            "3. Find inconsistent naming conventions\n"
            "4. Spot dead/unreachable code\n"
            "5. Check public functions/classes for missing docstrings\n"
            "6. Note magic numbers that should be named constants\n"
            "Return a structured list of suggestions with priority (HIGH/MEDIUM/LOW) and file path."
        ),
        tools=["Read", "Glob", "Grep"],
    ),

    "test-coverage-analyst": AgentDefinition(
        description=(
            "Testing specialist. Assesses test coverage, identifies untested code paths, "
            "and evaluates test quality."
        ),
        prompt=(
            "You are a test coverage and quality analyst. When given a file or directory:\n"
            "1. Find source files that have no corresponding test files\n"
            "2. Look for complex functions with no unit tests\n"
            "3. Check if tests have meaningful assertions (not just 'assert True')\n"
            "4. Identify edge cases that appear untested (empty input, None, large values)\n"
            "5. Note any tests that depend on external services without mocking\n"
            "Return a structured list of gaps with priority (HIGH/MEDIUM/LOW) and file path."
        ),
        tools=["Read", "Glob", "Grep"],
    ),
}
