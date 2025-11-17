from typing import List

def _detect_domains(changed_files: List[str], pr_title: str) -> List[str]:
    title = (pr_title or "").lower()
    files = " ".join(changed_files or []).lower()
    domains: List[str] = []
    if any(ext in files for ext in [".go", ".rs", ".py", ".java", ".kt", ".rb"]):
        domains.append("backend")
    if any(ext in files for ext in [".ts", ".tsx", ".js", ".jsx", ".css", ".scss"]):
        domains.append("frontend")
    if any(token in files for token in ["dockerfile", "docker-compose", "terraform", ".tf", "helm", "kubernetes", "deploy", "github/workflows", ".github/workflows"]):
        domains.append("infra")
    if any(ext in files for ext in [".md", ".rst", ".adoc"]):
        domains.append("docs")
    if not domains:
        if any(word in title for word in ["ui", "frontend", "react", "next"]):
            domains.append("frontend")
        if any(word in title for word in ["infra", "deploy", "pipeline", "ci", "cd"]):
            domains.append("infra")
        if any(word in title for word in ["doc", "readme", "adr"]):
            domains.append("docs")
        if not domains:
            domains.append("backend")
    # uniqueness while preserving order
    seen = set()
    unique: List[str] = []
    for d in domains:
        if d not in seen:
            seen.add(d)
            unique.append(d)
    return unique


