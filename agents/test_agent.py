from .types import PRState
from llm_client import _call_llm
from text_utils import truncate_text

def test_agent(state: PRState) -> PRState:
    system_prompt = (
        "You are a Test Agent. Determine if tests were updated and suggest missing tests. "
        "Map changed code files to likely test locations. Provide concrete test cases and minimal code snippets."
    )
    files_str = "\n".join(f"- {p}" for p in state.get("changed_files", []) or []) or "(no files)"
    diff_text, _ = truncate_text(state.get('diff','') or '', "AGENT_DIFF_MAX_CHARS", 8000)
    user_prompt = (
        f"PR Title:\n{state.get('pr_title','')}\n\n"
        f"PR Description:\n{state.get('pr_body','') or '(none)'}\n\n"
        f"Changed files:\n{files_str}\n\n"
        f"Diff (may be truncated):\n{diff_text or '(not provided)'}\n\n"
        "Produce, in markdown:\n"
        "### Test Coverage Status\n"
        "- Did tests change? Cite specific test files or note absence.\n\n"
        "### Missing Tests (by file)\n"
        "- For each changed code file, list concrete test cases. Suggest target test paths (e.g., `e2e/...`, or crate-specific `tests/...`).\n\n"
        "### Example Snippets\n"
        "- Provide minimal snippets to illustrate 1–2 key cases."
    )
    test_findings = _call_llm(system_prompt, user_prompt)
    return {"test_report": test_findings}


