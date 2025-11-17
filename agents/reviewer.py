from .types import PRState
from llm_client import _call_llm
from text_utils import truncate_text

def reviewer_agent(state: PRState) -> PRState:
    system_prompt = (
        "You are the final Reviewer Agent. Produce a structured review that synthesizes inputs "
        "from other agents. Be concise and practical. "
        "Your output must include file-specific, line-referenced, and styled markdown suitable for a GitHub PR comment."
    )
    domains = ", ".join(state.get("domains", []) or [])
    diff_analysis_text, _ = truncate_text(state.get('diff_analysis','') or '', "REVIEWER_SECTION_MAX_CHARS", 4000)
    standards_text, _ = truncate_text(state.get('standards_report','') or '', "REVIEWER_SECTION_MAX_CHARS", 4000)
    test_text, _ = truncate_text(state.get('test_report','') or '', "REVIEWER_SECTION_MAX_CHARS", 3000)
    user_prompt = (
        f"Domains inferred: {domains or '(unspecified)'}\n\n"
        "Diff Analyst:\n"
        f"{diff_analysis_text or '(none)'}\n\n"
        "Standards:\n"
        f"{standards_text or '(none)'}\n\n"
        "Tests:\n"
        f"{test_text or '(none)'}\n\n"
        "Produce final review in styled markdown with these sections:\n"
        "### Brief Summary\n"
        "- 2–3 sentences on what changed and why.\n\n"
        "### Risks / Breaking Changes\n"
        "- Bullet list; when possible, cite `path[:line]` or diff hunk headers.\n\n"
        "### Code Quality & Style\n"
        "- Concrete notes with paths. Include short diff-style suggestions when relevant.\n\n"
        "### Tests\n"
        "- Did tests update? What’s missing? Name target test files/paths.\n\n"
        "### Actionable Suggestions\n"
        "- A prioritized checklist with exact file paths and one-line fixes. Example item:\n"
        "- [ ] `server/src/endpoints.rs:12` replace `println!` with structured logging\n\n"
        "### Final Verdict\n"
        "- Single line: e.g., 'Needs changes' | 'LGTM with nits'\n\n"
        "Keep it concise, explicit, and directly actionable."
    )
    review_markdown = _call_llm(system_prompt, user_prompt)
    return {"review": review_markdown}


