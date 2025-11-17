import os
from typing import List
from constants import REPO_GUIDELINES
from llm_client import _call_llm
from agents import (
    router_agent,
    diff_analyst_agent,
    standards_agent,
    test_agent,
    reviewer_agent,
    PRState,
)
from langgraph.graph import StateGraph, END
from text_utils import truncate_text, truncate_list



def generate_pr_review(
    pr_title: str,
    pr_body: str,
    diff: str,
    changed_files: List[str],
) -> str:
    """
    Generate a structured PR review using Groq's Llama 3 model.

    Parameters
    ----------
    pr_title : str
        Pull request title.
    pr_body : str
        Pull request description.
    diff : str
        Unified diff text of the PR (can be truncated if huge).
    changed_files : List[str]
        List of changed file paths.

    Returns
    -------
    str
        Markdown text with the review content.
    """
    files_str = "\n".join(f"- {path}" for path in changed_files) or "(no files list available)"

    system_prompt = (
        "You are a senior software engineer reviewing pull requests. "
        "You give concise, practical feedback. You follow the repository guidelines strictly. "
        "You are helpful but not overly verbose."
    )

    user_prompt = f"""
Repository guidelines:
{REPO_GUIDELINES}

PR Title:
{pr_title}

PR Description:
{pr_body or "(no description provided)"}

Changed files:
{files_str}

Diff (may be truncated):
{diff or "(diff not available)"}

Tasks:
1. Brief Summary (2–3 sentences) of what this PR does.
2. Potential Risks / Breaking Changes:
   - Mention API changes, DB changes, security risks, or performance concerns.
3. Code Quality & Style:
   - Mention readability, structure, duplication, and any guideline violations you see.
4. Tests:
   - Are tests present or updated?
   - Suggest specific tests that should be added/changed.
5. Actionable Suggestions:
   - A bullet list of concrete suggestions for the author.
6. Final Verdict:
   - Short line like: 'Looks good, minor changes suggested.' or 'Needs significant changes before merge.'
"""

    response = _call_llm(system_prompt, user_prompt)
    return response


# --- LangGraph multi-agent workflow ---


def _build_graph():
    graph = StateGraph(PRState)
    graph.add_node("router", router_agent)
    graph.add_node("diff_analyst", diff_analyst_agent)
    graph.add_node("standards", standards_agent)
    graph.add_node("test", test_agent)
    graph.add_node("reviewer", reviewer_agent)

    graph.set_entry_point("router")
    graph.add_edge("router", "diff_analyst")
    graph.add_edge("diff_analyst", "standards")
    graph.add_edge("standards", "test")
    graph.add_edge("test", "reviewer")
    graph.add_edge("reviewer", END)
    return graph.compile()


_PR_GRAPH = _build_graph()


def run_pr_workflow(
    pr_title: str,
    pr_body: str,
    diff: str,
    changed_files: List[str],
) -> str:
    # Trim inputs to stay under model limits
    diff_trimmed, _ = truncate_text(diff or "", "MAX_DIFF_CHARS", 20000)
    files_trimmed, _ = truncate_list(changed_files or [], "MAX_CHANGED_FILES", 200)
    initial_state: PRState = {
        "pr_title": pr_title or "",
        "pr_body": pr_body or "",
        "diff": diff_trimmed,
        "changed_files": files_trimmed,
    }
    final_state = _PR_GRAPH.invoke(initial_state)
    review_text = final_state.get("review") or ""
    return review_text
