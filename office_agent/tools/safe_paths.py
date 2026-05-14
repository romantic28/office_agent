from __future__ import annotations

from pathlib import Path

import yaml

WORKSPACE_ROOT = Path.cwd().resolve()
CONFIG_PATH = WORKSPACE_ROOT / "config.yaml"
MAX_TEXT_PREVIEW_CHARS = 8000


def _load_allowed_roots() -> list[Path]:
    roots = [WORKSPACE_ROOT]

    if CONFIG_PATH.exists():
        config = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
        for path in config.get("security", {}).get("allowed_paths", []):
            raw_path = Path(path).expanduser()
            candidate = raw_path if raw_path.is_absolute() else WORKSPACE_ROOT / raw_path
            roots.append(candidate.resolve())

    unique_roots: list[Path] = []
    for root in roots:
        if root not in unique_roots:
            unique_roots.append(root)
    return unique_roots


ALLOWED_ROOTS = _load_allowed_roots()


def _is_under_allowed_root(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def resolve_safe_path(path: str | Path) -> Path:
    raw_path = Path(path).expanduser()
    candidate = raw_path if raw_path.is_absolute() else WORKSPACE_ROOT / raw_path
    resolved = candidate.resolve()

    if any(_is_under_allowed_root(resolved, root) for root in ALLOWED_ROOTS):
        return resolved

    allowed = "、".join(str(root) for root in ALLOWED_ROOTS)
    raise ValueError(f"路径超出允许范围：{resolved}。允许范围：{allowed}")


def ensure_existing_path(path: str | Path) -> Path:
    resolved = resolve_safe_path(path)
    if not resolved.exists():
        raise FileNotFoundError(f"路径不存在：{resolved}")
    return resolved


def relative_to_workspace(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(WORKSPACE_ROOT))
    except ValueError:
        return str(resolved)
