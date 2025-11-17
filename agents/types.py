from typing import List, TypedDict, Literal

class PRState(TypedDict, total=False):
    pr_title: str
    pr_body: str
    diff: str
    changed_files: List[str]
    domains: List[Literal["backend", "frontend", "infra", "docs"]]
    route: List[Literal["diff_analyst", "standards", "test", "reviewer"]]
    diff_analysis: str
    standards_report: str
    test_report: str
    review: str


