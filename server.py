import os
import asyncio
from fastapi import FastAPI, Request, Header
from pydantic import BaseModel
from typing import Optional, List
import httpx

from review_core import run_pr_workflow

app = FastAPI()

@app.get("/")
async def root():
    return {"status": "ok", "message": "PR triage assistant is running"}

class PullRequestPayload(BaseModel):
    action: str
    # we’ll only pull the fields we need; this is simplified
    pull_request: dict
    repository: dict

@app.post("/webhook/github")
async def github_webhook(
    request: Request,
    x_github_event: Optional[str] = Header(None)
):
    body = await request.json()
    event = x_github_event

    # Simplify: only handle pull_request events
    if event == "pull_request":
        payload = PullRequestPayload(**body)
        action = payload.action

        if action not in ["opened", "synchronize", "ready_for_review"]:
            return {"status": "ignored", "reason": f"action {action}"}

        pr = payload.pull_request
        repo = payload.repository

        pr_title = pr.get("title", "")
        pr_body = pr.get("body", "")
        owner = (repo.get("owner") or {}).get("login") or ""
        repo_name = repo.get("name") or ""
        pr_number = pr.get("number")
        pr_url = pr.get("url") or ""
        pr_diff_url = pr.get("diff_url") or ""

        token = os.getenv("GITHUB_TOKEN")

        async def fetch_diff(owner: str, repo_name: str, number: int, token: Optional[str]) -> str:
            headers = {
                "Accept": "application/vnd.github.v3.diff",
                "User-Agent": "pr-triage-assistant",
            }
            if token:
                headers["Authorization"] = f"Bearer {token}"
            url = f"https://api.github.com/repos/{owner}/{repo_name}/pulls/{number}"
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(url, headers=headers)
                if resp.status_code == 200 and resp.text:
                    return resp.text
                # If token is bad, retry without auth (public repos can be fetched unauthenticated)
                if resp.status_code == 401 and token:
                    try:
                        noauth_headers = {k: v for k, v in headers.items() if k.lower() != "authorization"}
                        resp_noauth = await client.get(url, headers=noauth_headers)
                        if resp_noauth.status_code == 200 and resp_noauth.text:
                            print("[github] falling back to unauthenticated diff fetch (token was invalid)")
                            return resp_noauth.text
                    except Exception:
                        pass
                # Fallback: try diff_url from the webhook payload if present
                if pr_diff_url:
                    try:
                        resp2 = await client.get(pr_diff_url, headers=headers)
                        if resp2.status_code == 200 and resp2.text:
                            return resp2.text
                    except Exception:
                        pass
                # Fallback 2: try PR self URL with diff accept header (for forks/edge cases)
                if pr_url:
                    try:
                        resp3 = await client.get(pr_url, headers=headers)
                        if resp3.status_code == 200 and resp3.text:
                            return resp3.text
                    except Exception:
                        pass
                print(f"[github] fetch_diff failed status={resp.status_code} url={url}")
                try:
                    print(f"[github] body: {resp.text[:500]}")
                except Exception:
                    pass
                return ""

        async def fetch_changed_files(owner: str, repo_name: str, number: int, token: Optional[str]) -> List[str]:
            headers = {
                "Accept": "application/vnd.github+json",
                "User-Agent": "pr-triage-assistant",
            }
            if token:
                headers["Authorization"] = f"Bearer {token}"
            files: List[str] = []
            page = 1
            async with httpx.AsyncClient(timeout=30) as client:
                while True:
                    url = f"https://api.github.com/repos/{owner}/{repo_name}/pulls/{number}/files?per_page=100&page={page}"
                    resp = await client.get(url, headers=headers)
                    if resp.status_code != 200:
                        print(f"[github] fetch_changed_files failed status={resp.status_code} url={url}")
                        try:
                            print(f"[github] body: {resp.text[:500]}")
                        except Exception:
                            pass
                        # Retry unauthenticated if token invalid and repo is public
                        if resp.status_code == 401 and token and page == 1:
                            try:
                                noauth_headers = {k: v for k, v in headers.items() if k.lower() != "authorization"}
                                resp_noauth = await client.get(url, headers=noauth_headers)
                                if resp_noauth.status_code == 200:
                                    data = resp_noauth.json()
                                    if not data:
                                        break
                                    files.extend([item.get("filename", "") for item in data if item.get("filename")])
                                    if len(data) < 100:
                                        break
                                    page += 1
                                    print("[github] falling back to unauthenticated files fetch (token was invalid)")
                                    continue
                            except Exception:
                                pass
                        break
                    data = resp.json()
                    if not data:
                        break
                    files.extend([item.get("filename", "") for item in data if item.get("filename")])
                    if len(data) < 100:
                        break
                    page += 1
            # de-duplicate while preserving order
            seen = set()
            unique: List[str] = []
            for f in files:
                if f not in seen:
                    seen.add(f)
                    unique.append(f)
            return unique

        diff, changed_files = await asyncio.gather(
            fetch_diff(owner, repo_name, pr_number, token),
            fetch_changed_files(owner, repo_name, pr_number, token),
        )

        if not changed_files:
            # As a last resort, try deriving files URL from PR self URL
            try:
                headers = {
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "pr-triage-assistant",
                }
                if token:
                    headers["Authorization"] = f"Bearer {token}"
                if pr_url:
                    files_url = f"{pr_url}/files"
                    async with httpx.AsyncClient(timeout=30) as client:
                        resp = await client.get(files_url, headers=headers)
                        if resp.status_code == 200:
                            data = resp.json()
                            changed_files = [item.get("filename", "") for item in data if item.get("filename")]
            except Exception as e:
                print(f"[github] fallback files fetch error: {e}")

        review_markdown = run_pr_workflow(pr_title, pr_body, diff, changed_files)

        # For now just log it; in step 7 we’ll post it back to GitHub
        print("=== Review ===")
        print(review_markdown)

        return {"status": "ok", "preview": review_markdown[:200]}

    return {"status": "ignored", "reason": f"event {event}"}
