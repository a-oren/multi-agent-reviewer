from .types import PRState
from llm_client import _call_llm
from constants import REPO_GUIDELINES
from text_utils import truncate_text

def standards_agent(state: PRState) -> PRState:
    system_prompt = (
        "You are a Standards Agent that enforces repository engineering guidelines. "
        "Identify style, architecture, security, and performance issues. Be actionable. "
        "When possible, cite exact files and line ranges inferred from the unified diff and propose concrete fixes."
    )
    files_str = "\n".join(f"- {p}" for p in state.get("changed_files", []) or []) or "(no files)"
    diff_text, _ = truncate_text(state.get('diff','') or '', "AGENT_DIFF_MAX_CHARS", 12000)
    user_prompt = (
        f"Repository guidelines:\n{REPO_GUIDELINES}\n\n"
        f"PR Title:\n{state.get('pr_title','')}\n\n"
        f"PR Description:\n{state.get('pr_body','') or '(none)'}\n\n"
        f"Changed files:\n{files_str}\n\n"
        f"Diff (may be truncated):\n{diff_text or '(not provided)'}\n\n"
        "Produce, in markdown:\n"
        "### Standards Findings\n"
        "- For each issue, add a bullet with: `severity | category | path[:line] – description`\n"
        "- Categories include: style, architecture, security, performance.\n\n"
        "### Concrete Fixes\n"
        "- For each issue, provide a short fix note and, when useful, a code suggestion block:\n\n"
        "```diff\n"
        "// path/to/file.rs\n"
        "- println!(\"...\");\n"
        "+ tracing::info!(\"...\");\n"
        "```\n\n"
        "Prefer explicit paths and lines inferred from the diff hunks (e.g., @@ -a,b +c,d @@)."
    )
    report = _call_llm(system_prompt, user_prompt)
    return {"standards_report": report}


