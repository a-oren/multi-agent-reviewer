from .types import PRState
from .utils import _detect_domains

def router_agent(state: PRState) -> PRState:
    pr_title = state.get("pr_title", "")
    changed_files = state.get("changed_files", []) or []
    domains = _detect_domains(changed_files, pr_title)
    route = ["diff_analyst", "standards", "test", "reviewer"]
    return {"domains": domains, "route": route}


