"""
check_skill_updates.py
Quarterly (90-Day) Non-Destructive Upstream Skill Update Checker & Updater.
Target Repository: https://github.com/markyang20040112-source/study-studio

Design Guarantees:
1. 90-Day Throttling (default: 90 days): Checks `last_update_check_at` in
   `config/skill_state.json`. Skips network calls immediately if checked within
   the interval (zero daily latency/token cost).
2. Zero-Git Required: Uses Python stdlib (`urllib.request`, `zipfile`, `json`)
   so ZIP-download users without `git` or `gh` can check and apply updates.
3. Strict Non-Destructive Protection:
   - NEVER touches `generated_studios/` (user course materials & generated sites).
   - NEVER overwrites `config/skill_state.json` or user keys in `config/skill_config.json`.
   - Automatically backs up existing skill files to `.backup_<YYYYMMDD_HHMMSS>/`
     before applying an update so local customizations are never lost.
"""

import argparse
import io
import json
import shutil
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional, Tuple

UPSTREAM_REPO = "markyang20040112-source/study-studio"
UPSTREAM_BRANCH = "main"
SKILL_REL_PATH = ".agents/skills/eduweb-generator"
DEFAULT_INTERVAL_DAYS = 90

PROTECTED_REL_PATHS = (
    "config/skill_state.json",
    "config/skill_config.json",
)


def _skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _config_path() -> Path:
    return _skill_root() / "config" / "skill_config.json"


def _state_path() -> Path:
    return _skill_root() / "config" / "skill_state.json"


def _load_json(path: Path) -> Dict[str, object]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_json(path: Path, data: Dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _deep_merge_missing(target: Dict[str, object], template: Dict[str, object]) -> Dict[str, object]:
    for key, val in template.items():
        if key not in target:
            target[key] = val
        elif isinstance(target[key], dict) and isinstance(val, dict):
            _deep_merge_missing(target[key], val)
    return target


def _parse_iso_utc(raw: str) -> Optional[datetime]:
    if not raw:
        return None
    try:
        s = raw.strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def _is_within_interval(state: Dict[str, object], interval_days: int) -> bool:
    last_dt = _parse_iso_utc(str(state.get("last_update_check_at") or ""))
    if last_dt is None:
        return False
    elapsed = (datetime.now(timezone.utc) - last_dt).total_seconds()
    return elapsed < max(1, interval_days) * 86400


def _http_get_json(url: str, timeout: int = 12) -> Dict[str, object]:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "EduWebUpdateChecker/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace") or "{}")


def fetch_latest_upstream_info(repo: str = UPSTREAM_REPO, branch: str = UPSTREAM_BRANCH) -> Dict[str, str]:
    """Query latest GitHub Release first; fall back to latest commit on `branch` if no release exists."""
    try:
        rel = _http_get_json(f"https://api.github.com/repos/{repo}/releases/latest")
        tag = str(rel.get("tag_name") or "").strip()
        if tag:
            return {
                "kind": "release",
                "ref": tag,
                "version_id": tag,
                "title": str(rel.get("name") or tag).strip(),
                "notes": str(rel.get("body") or "").strip()[:600],
                "zip_url": f"https://github.com/{repo}/archive/refs/tags/{tag}.zip",
            }
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise

    commit = _http_get_json(f"https://api.github.com/repos/{repo}/commits/{branch}")
    sha = str(commit.get("sha") or "")[:12]
    msg = str((commit.get("commit") or {}).get("message") or "").splitlines()[0] if commit.get("commit") else ""
    return {
        "kind": "commit",
        "ref": branch,
        "version_id": sha,
        "title": msg or f"{branch}@{sha}",
        "notes": msg,
        "zip_url": f"https://github.com/{repo}/archive/refs/heads/{branch}.zip",
    }


def _backup_current_skill(skill_root: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = skill_root / f".backup_{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    for item in skill_root.iterdir():
        if item.name.startswith(".backup_") or item.name == "__pycache__":
            continue
        dest = backup_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "skill_state.json"))
        else:
            shutil.copy2(item, dest)
    return backup_dir


def apply_non_destructive_update(zip_url: str, skill_root: Path) -> Tuple[int, Path]:
    backup_dir = _backup_current_skill(skill_root)
    req = urllib.request.Request(zip_url, headers={"User-Agent": "EduWebUpdateChecker/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        zip_bytes = resp.read()

    updated_count = 0
    existing_cfg = _load_json(skill_root / "config" / "skill_config.json")

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        marker = f"/{SKILL_REL_PATH}/"
        for info in zf.infolist():
            if info.is_dir():
                continue
            norm_name = info.filename.replace("\\", "/")
            idx = norm_name.find(marker)
            if idx == -1:
                continue
            rel_path = norm_name[idx + len(marker) :].lstrip("/")
            if not rel_path or rel_path in PROTECTED_REL_PATHS:
                if rel_path == "config/skill_config.json":
                    try:
                        upstream_cfg = json.loads(zf.read(info).decode("utf-8"))
                        merged = _deep_merge_missing(dict(existing_cfg), upstream_cfg)
                        _save_json(skill_root / "config" / "skill_config.json", merged)
                    except Exception:
                        pass
                continue

            target_file = skill_root / rel_path
            target_file.parent.mkdir(parents=True, exist_ok=True)
            target_file.write_bytes(zf.read(info))
            updated_count += 1

    return updated_count, backup_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Check or apply 90-day non-destructive EduWeb skill updates.")
    parser.add_argument("--check-only", action="store_true", help="Check upstream version without applying files")
    parser.add_argument("--apply", action="store_true", help="Backup local skill files and apply non-destructive update")
    parser.add_argument("--force", action="store_true", help="Bypass 90-day interval check")
    parser.add_argument("--quiet", action="store_true", help="Stay silent when throttled or up-to-date")
    parser.add_argument("--no-save-state", action="store_true", help="Do not update skill_state.json timestamp")
    args = parser.parse_args()

    skill_root = _skill_root()
    cfg = _load_json(_config_path())
    state = _load_json(_state_path())

    repo = str(cfg.get("upstream_repo") or UPSTREAM_REPO)
    branch = str(cfg.get("upstream_branch") or UPSTREAM_BRANCH)
    interval_days = int(cfg.get("update_interval_days") or DEFAULT_INTERVAL_DAYS)

    if not args.force and not args.apply and _is_within_interval(state, interval_days):
        if not args.quiet:
            print(json.dumps({
                "status": "skipped_throttled",
                "interval_days": interval_days,
                "last_update_check_at": state.get("last_update_check_at"),
            }, ensure_ascii=False, indent=2))
        return 0

    try:
        upstream = fetch_latest_upstream_info(repo=repo, branch=branch)
    except Exception as exc:
        if not args.quiet:
            print(json.dumps({"status": "check_failed", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 0 if args.quiet else 1

    now_iso = datetime.now(timezone.utc).isoformat()
    local_ver = str(state.get("installed_version_id") or "")
    has_update = bool(upstream["version_id"] and upstream["version_id"] != local_ver)

    if not args.no_save_state:
        state["last_update_check_at"] = now_iso
        state["last_seen_upstream"] = upstream["version_id"]
        if not local_ver and not args.apply:
            state["installed_version_id"] = upstream["version_id"]
            has_update = False
        _save_json(_state_path(), state)

    if args.apply:
        count, backup_dir = apply_non_destructive_update(upstream["zip_url"], skill_root)
        if not args.no_save_state:
            state["installed_version_id"] = upstream["version_id"]
            state["installed_ref"] = upstream["ref"]
            state["last_updated_at"] = now_iso
            _save_json(_state_path(), state)
        print(json.dumps({
            "status": "updated",
            "version_id": upstream["version_id"],
            "files_updated": count,
            "backup_dir": str(backup_dir),
        }, ensure_ascii=False, indent=2))
        return 0

    if not has_update and args.quiet:
        return 0

    print(json.dumps({
        "status": "update_available" if has_update else "up_to_date",
        "repo": repo,
        "local_version_id": local_ver or "(initial baseline recorded)",
        "upstream": upstream,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
