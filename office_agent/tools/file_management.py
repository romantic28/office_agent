from __future__ import annotations

from pathlib import Path

from langchain_core.tools import tool

from office_agent.tools.safe_paths import ensure_existing_path, relative_to_workspace, resolve_safe_path


@tool("list_files")
def list_files(directory: str = ".", pattern: str = "*", recursive: bool = False, max_results: int = 50) -> str:
    """List files under a workspace directory. Use this when users ask to browse or list local files."""
    try:
        root = ensure_existing_path(directory)
        if not root.is_dir():
            return f"不是目录：{root}"

        iterator = root.rglob(pattern) if recursive else root.glob(pattern)
        paths = sorted(iterator, key=lambda item: (not item.is_dir(), item.name.lower()))[:max_results]

        if not paths:
            return "未找到匹配的文件或目录。"

        lines = []
        for path in paths:
            kind = "目录" if path.is_dir() else "文件"
            lines.append(f"- [{kind}] {relative_to_workspace(path)}")
        return "\n".join(lines)
    except Exception as exc:
        return f"列出文件失败：{exc}"


@tool("search_files")
def search_files(keyword: str, directory: str = ".", max_results: int = 50) -> str:
    """Search files by file name under a workspace directory. Use this to find local files."""
    try:
        if not keyword.strip():
            return "请输入要搜索的文件名关键词。"

        root = ensure_existing_path(directory)
        if not root.is_dir():
            return f"不是目录：{root}"

        keyword_lower = keyword.lower()
        matches: list[Path] = []
        for path in root.rglob("*"):
            if keyword_lower in path.name.lower():
                matches.append(path)
                if len(matches) >= max_results:
                    break

        if not matches:
            return "未找到匹配文件。"

        return "\n".join(f"- {relative_to_workspace(path)}" for path in matches)
    except Exception as exc:
        return f"搜索文件失败：{exc}"


@tool("rename_file")
def rename_file(source_path: str, new_name: str) -> str:
    """Rename a file inside the workspace. Use this only after the user clearly asks to rename a file."""
    try:
        source = ensure_existing_path(source_path)
        if not new_name.strip() or any(separator in new_name for separator in ("/", "\\")):
            return "新文件名不能包含路径分隔符。"

        target = resolve_safe_path(source.parent / new_name)
        if target.exists():
            return f"目标文件已存在：{relative_to_workspace(target)}"

        source.rename(target)
        return f"已重命名：{relative_to_workspace(source)} -> {relative_to_workspace(target)}"
    except Exception as exc:
        return f"重命名失败：{exc}"
