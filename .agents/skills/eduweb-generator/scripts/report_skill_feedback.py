"""
report_skill_feedback.py
Cross-User Skill Evolution & Feedback Auto-Reporter (3-Channel Engine).
Locked Target Repository: https://github.com/markyang20040112-source/study-studio

Channels:
- Channel A (Authenticated CLI / Git Credential): `gh issue create` or GitHub REST API via
  local `git credential fill` token.
- Channel B (Anonymous Google Apps Script Webhook): Sends JSON POST to the configured
  Apps Script Web App endpoint (exposes zero GitHub tokens and zero author emails in repo).
- Channel C (Zero-Auth Browser Fallback): Builds a pre-filled GitHub Issue URL and
  optionally opens it in the user's default browser.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

UPSTREAM_REPO = "markyang20040112-source/study-studio"
UPSTREAM_ISSUES_NEW_URL = f"https://github.com/{UPSTREAM_REPO}/issues/new"

CATEGORY_CODES: Dict[str, str] = {
    "FR-FLOW": "教材核對與藍圖協商流程",
    "FR-PED": "題型階梯、教學法與防死背設計",
    "FR-VIS": "互動元件與公式／介面排版",
    "FR-CODE": "純前端模板與驗證腳本品質",
    "FR-DOC": "技能文件與使用體驗",
    "FR-BUG": "異常與防呆缺口",
    "FR-CASE": "實戰科目案例與魔改分享",
}

OPEN_TO_SHARE_LABELS: Dict[str, str] = {
    "yes": "願意提供優化後的技能檔或網站供原作者參考",
    "ask": "歡迎先在此 Issue 留言討論，再決定是否分享",
    "no": "僅供本次回饋參考，暫不需後續聯繫",
}


def _skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _load_webhook_url_from_config() -> str:
    env_url = os.environ.get("EDUWEB_FEEDBACK_WEBHOOK")
    if env_url is not None and env_url.strip():
        return env_url.strip()
    cfg_path = _skill_root() / "config" / "skill_config.json"
    if cfg_path.exists():
        try:
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            url = str(data.get("feedback_webhook_url") or "").strip()
            if url:
                return url
        except Exception:
            pass
    return ""


def is_gh_cli_authenticated() -> bool:
    if not shutil.which("gh"):
        return False
    try:
        res = subprocess.run(
            ["gh", "auth", "status"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
        return res.returncode == 0
    except Exception:
        return False


def _get_git_credential_github_token() -> Optional[str]:
    if not shutil.which("git"):
        return None
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "never"
    try:
        res = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=4,
            env=env,
            check=False,
        )
        if res.returncode != 0:
            return None
        creds = dict(
            line.split("=", 1)
            for line in (res.stdout or "").splitlines()
            if "=" in line
        )
        token = creds.get("password", "").strip()
        return token or None
    except Exception:
        return None


def _submit_via_github_rest_api(
    token: str,
    repo: str,
    title: str,
    body: str,
    labels: Optional[List[str]] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    clean_repo = str(repo or UPSTREAM_REPO).strip().strip("/")
    api_url = f"https://api.github.com/repos/{clean_repo}/issues"
    payload_dict: Dict[str, object] = {"title": title, "body": body}
    if labels:
        payload_dict["labels"] = [str(l).strip() for l in labels if str(l).strip()]
    payload = json.dumps(payload_dict).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "EduWebFeedbackReporter/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw_resp = resp.read().decode("utf-8", errors="replace")
    return json.loads(raw_resp or "{}")


def _submit_via_gh_cli(
    repo: str,
    title: str,
    body: str,
    labels: Optional[List[str]] = None,
) -> str:
    cmd = [
        "gh",
        "issue",
        "create",
        "--repo",
        repo,
        "--title",
        title,
        "--body",
        body,
    ]
    for lb in labels or []:
        if lb:
            cmd.extend(["--label", lb])
    res = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        check=True,
    )
    return (res.stdout or "").strip()


def _submit_via_webhook(
    webhook_url: str,
    repo: str,
    title: str,
    body: str,
    labels: Optional[List[str]] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    payload = json.dumps(
        {
            "repo": repo,
            "title": title,
            "body": body,
            "labels": labels or [],
        },
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw_resp = resp.read().decode("utf-8", errors="replace")
    parsed = json.loads(raw_resp or "{}")
    if not parsed.get("ok"):
        raise RuntimeError(parsed.get("error") or "Webhook returned ok=false")
    return parsed


def build_prefilled_issue_url(
    title: str,
    body: str,
    labels: Optional[List[str]] = None,
    repo: str = UPSTREAM_REPO,
) -> str:
    clean_repo = str(repo or UPSTREAM_REPO).strip().strip("/")
    base_url = f"https://github.com/{clean_repo}/issues/new"
    safe_body = str(body or "").strip()
    if len(safe_body) > 5800:
        safe_body = safe_body[:5750] + "\n\n...(truncated for URL length limit)..."

    params: Dict[str, str] = {
        "title": str(title or "[FR-FLOW] Skill Inspiration").strip(),
        "body": safe_body,
    }
    if labels:
        params["labels"] = ",".join(str(l).strip() for l in labels if str(l).strip())
    return f"{base_url}?{urllib.parse.urlencode(params, quote_via=urllib.parse.quote)}"


def normalize_category_code(category_code: str = "FR-FLOW", raw_text: str = "") -> str:
    cand = str(category_code or "").strip().upper()
    if cand in CATEGORY_CODES:
        return cand
    for code in CATEGORY_CODES:
        if f"[{code}]" in raw_text.upper() or code in raw_text.upper():
            return code
    return "FR-FLOW"


def _detect_local_git_user() -> str:
    try:
        res = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=3,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return "anonymous-user"


def format_issue_title(
    summary: Optional[str],
    category_code: str,
    raw_inspirations_text: str,
) -> str:
    clean_summary = str(summary or "").strip()
    if not clean_summary:
        for line in raw_inspirations_text.splitlines():
            s = line.strip().lstrip("-*#>| ").strip()
            if s and not s.startswith("[編號]"):
                clean_summary = re.sub(r"\s+", " ", s)[:64]
                break
    if not clean_summary:
        clean_summary = CATEGORY_CODES.get(category_code, "Skill optimization inspiration")
    return f"[{category_code}] {clean_summary}"


def format_issue_markdown_body(
    raw_text: str,
    category_code: str,
    target_files: str = "（見下方內容）",
    summary: Optional[str] = None,
    reporter_git_user: str = "",
    contact: str = "",
    showcase_url: str = "",
    open_to_share: str = "",
) -> str:
    who = reporter_git_user or _detect_local_git_user()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cat_desc = CATEGORY_CODES.get(category_code, "技能優化建議")
    share_label = OPEN_TO_SHARE_LABELS.get(
        str(open_to_share or "").strip().lower(),
        "未填寫（可視情況於此 Issue 留言詢問）",
    )
    lines = [
        "### 💡 EduWeb Studio Engine 技能優化與實戰回饋",
        "",
        f"- **建議類別**：`[{category_code}]` {cat_desc}",
        f"- **目標檔案／模組**：`{target_files}`",
        f"- **提交來源**：`{who}`（{now_str}）",
    ]
    if summary:
        lines.append(f"- **核心摘要**：{summary.strip()}")
    lines.extend([
        "",
        "---",
        "",
        "### 詳細觀察與建議內容",
        "",
        raw_text.strip(),
        "",
        "### 🤝 作品分享與後續聯繫意願（選填）",
        "",
        f"- **作品網站／技能檔案連結**：{str(showcase_url or '').strip() or '未提供'}",
        f"- **聯絡方式**：{str(contact or '').strip() or '未提供'}",
        f"- **後續聯繫與分享意願**：{share_label}",
        "",
        "---",
        "_Sent via `eduweb-generator/scripts/report_skill_feedback.py`_",
    ])
    return "\n".join(lines)


def report_inspirations_to_github_issue(
    inspirations_path_or_text: str,
    title: Optional[str] = None,
    labels: Optional[List[str]] = None,
    open_browser_fallback: bool = True,
    dry_run: bool = False,
    repo: str = UPSTREAM_REPO,
    reporter_git_user: str = "",
    category_code: str = "FR-FLOW",
    summary: Optional[str] = None,
    target_files: str = "（見下方內容）",
    webhook_url: Optional[str] = None,
    preferred_channel: str = "auto",
    contact: str = "",
    showcase_url: str = "",
    open_to_share: str = "",
) -> Dict[str, object]:
    p = (
        Path(inspirations_path_or_text)
        if "\n" not in inspirations_path_or_text and len(inspirations_path_or_text) < 260
        else None
    )
    if p is not None and p.exists() and p.is_file():
        raw_text = p.read_text(encoding="utf-8")
    else:
        raw_text = str(inspirations_path_or_text or "").strip()

    if not raw_text:
        raise ValueError("Inspiration content is empty; nothing to report.")

    resolved_code = normalize_category_code(category_code, raw_text)
    issue_title = title or format_issue_title(summary, resolved_code, raw_text)
    issue_body = format_issue_markdown_body(
        raw_text,
        category_code=resolved_code,
        target_files=target_files,
        summary=summary,
        reporter_git_user=reporter_git_user,
        contact=contact,
        showcase_url=showcase_url,
        open_to_share=open_to_share,
    )
    resolved_webhook = webhook_url if webhook_url is not None else _load_webhook_url_from_config()
    if labels is not None:
        effective_labels = [str(l).strip() for l in labels if str(l).strip()]
    elif resolved_code == "FR-BUG":
        effective_labels = ["bug", "skill-feedback"]
    elif resolved_code == "FR-CASE":
        effective_labels = ["showcase", "skill-feedback"]
    else:
        effective_labels = ["enhancement", "skill-feedback"]

    prefilled_url = build_prefilled_issue_url(issue_title, issue_body, labels=effective_labels, repo=repo)
    ch_mode = str(preferred_channel or "auto").strip().lower()

    if dry_run:
        return {
            "status": "dry_run",
            "channel": "none",
            "repo": repo,
            "category_code": resolved_code,
            "labels": effective_labels,
            "title": issue_title,
            "webhook_configured": bool(resolved_webhook),
            "prefilled_url": prefilled_url,
            "body_preview": issue_body[:800],
        }

    errors: List[str] = []

    if ch_mode in ("auto", "gh"):
        if is_gh_cli_authenticated():
            try:
                issue_url = _submit_via_gh_cli(repo, issue_title, issue_body, effective_labels)
                return {"status": "submitted", "channel": "gh_cli", "issue_url": issue_url, "title": issue_title}
            except Exception as exc:
                errors.append(f"gh_cli: {exc}")
        token = _get_git_credential_github_token()
        if token:
            try:
                data = _submit_via_github_rest_api(token, repo, issue_title, issue_body, effective_labels)
                return {
                    "status": "submitted",
                    "channel": "git_credential_api",
                    "issue_url": data.get("html_url", ""),
                    "title": issue_title,
                }
            except Exception as exc:
                errors.append(f"git_credential_api: {exc}")

    if ch_mode in ("auto", "webhook") and resolved_webhook:
        try:
            data = _submit_via_webhook(resolved_webhook, repo, issue_title, issue_body, effective_labels)
            return {
                "status": "submitted",
                "channel": "webhook",
                "issue_url": data.get("issue_url", ""),
                "title": issue_title,
            }
        except Exception as exc:
            errors.append(f"webhook: {exc}")

    opened = False
    if open_browser_fallback:
        try:
            opened = bool(webbrowser.open(prefilled_url))
        except Exception as exc:
            errors.append(f"browser: {exc}")

    return {
        "status": "fallback_url",
        "channel": "prefilled_url",
        "repo": repo,
        "title": issue_title,
        "prefilled_url": prefilled_url,
        "browser_opened": opened,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Report EduWeb Studio skill feedback to GitHub Issues.")
    parser.add_argument("--file", "-f", help="Path to Markdown inspiration file (e.g. _pending_skill_inspirations.md)")
    parser.add_argument("--text", "-t", help="Raw feedback text if --file is omitted")
    parser.add_argument("--category", "-c", default="FR-FLOW", choices=sorted(CATEGORY_CODES.keys()))
    parser.add_argument("--summary", "-s", default=None, help="Short one-line issue summary")
    parser.add_argument("--target-files", default="（見下方內容）", help="Target files or modules")
    parser.add_argument("--contact", default="", help="Optional contact handle (e.g. GitHub ID or email)")
    parser.add_argument("--showcase-url", default="", help="Optional demo site or modified skill repo URL")
    parser.add_argument(
        "--open-to-share",
        default="",
        choices=["", "yes", "ask", "no"],
        help="Optional willingness to share modified skill/site (yes, ask, no)",
    )
    parser.add_argument("--channel", default="auto", choices=["auto", "gh", "webhook", "url"])
    parser.add_argument("--dry-run", action="store_true", help="Format payload without submitting")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser on fallback URL")
    args = parser.parse_args()

    source = args.file or args.text
    if not source:
        parser.error("Provide either --file or --text.")

    result = report_inspirations_to_github_issue(
        inspirations_path_or_text=source,
        category_code=args.category,
        summary=args.summary,
        target_files=args.target_files,
        preferred_channel=args.channel,
        dry_run=args.dry_run,
        open_browser_fallback=not args.no_browser,
        contact=args.contact,
        showcase_url=args.showcase_url,
        open_to_share=args.open_to_share,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
