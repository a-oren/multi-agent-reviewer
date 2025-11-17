from .types import PRState
from llm_client import _call_llm
from text_utils import truncate_text

def diff_analyst_agent(state: PRState) -> PRState:
    system_prompt = (
        "You are a Diff Analyst Agent. Summarize code changes precisely, "
        "call out risks, breaking changes, and migration notes. Be concise and specific. "
        "When a unified diff is provided, extract per-file changes and reference diff hunks with paths and line ranges."
    )
    files_str = "\n".join(f"- {p}" for p in state.get("changed_files", []) or []) or "(no files)"
    diff_text, diff_trunc = truncate_text(state.get('diff','') or '', "AGENT_DIFF_MAX_CHARS", 18000)
    user_prompt = (
        f"PR Title:\n{state.get('pr_title','')}\n\n"
        f"PR Description:\n{state.get('pr_body','') or '(none)'}\n\n"
        f"Changed files:\n{files_str}\n\n"
        f"Diff (may be truncated):\n{diff_text or '(not provided)'}\n\n"
        "Produce, in markdown:\n"
        "### Summary by File\n"
        "- For each changed file, add a bullet: `path: brief summary`\n"
        "- If possible, include function or module names affected and reference the unified diff hunk ranges (e.g., @@ -a,b +c,d @@).\n\n"
        "### Risks & Breaking Changes\n"
        "- Enumerate concrete risks; when possible, cite `path:line` or the diff hunk header.\n\n"
        "### Migration / Operational Notes\n"
        "- Call out migrations, config changes, or rollout steps explicitly."
    )
    analysis = _call_llm(system_prompt, user_prompt)
    return {"diff_analysis": analysis}


