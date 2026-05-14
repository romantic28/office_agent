from __future__ import annotations

from pathlib import Path

from langchain_core.tools import tool

from office_agent.tools.safe_paths import ensure_existing_path, relative_to_workspace, resolve_safe_path


def _load_table(file_path: str, sheet_name: str | None = None):
    import pandas as pd

    path = ensure_existing_path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path), path
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path, sheet_name=sheet_name or 0), path
    raise ValueError(f"不支持的数据文件类型：{suffix}")


@tool("analyze_table")
def analyze_table(file_path: str, sheet_name: str | None = None, preview_rows: int = 8) -> str:
    """Analyze CSV or Excel data and return columns, missing values, numeric summaries, and a preview."""
    try:
        frame, path = _load_table(file_path, sheet_name)
        rows, columns = frame.shape
        column_lines = [f"- {column}: {dtype}" for column, dtype in frame.dtypes.items()]
        missing = frame.isna().sum()
        missing_lines = [f"- {column}: {count}" for column, count in missing.items() if int(count) > 0]

        numeric = frame.select_dtypes(include="number")
        if numeric.empty:
            summary = "没有检测到数值列。"
        else:
            summary = numeric.describe().round(4).to_markdown()

        preview = frame.head(preview_rows).to_markdown(index=False)
        missing_text = "\n".join(missing_lines) if missing_lines else "无缺失值。"

        return (
            f"文件：{relative_to_workspace(path)}\n"
            f"规模：{rows} 行 x {columns} 列\n\n"
            f"列信息：\n{chr(10).join(column_lines)}\n\n"
            f"缺失值：\n{missing_text}\n\n"
            f"数值摘要：\n{summary}\n\n"
            f"数据预览：\n{preview}"
        )
    except Exception as exc:
        return f"数据分析失败：{exc}"


@tool("create_chart")
def create_chart(
    file_path: str,
    x_column: str,
    y_column: str,
    chart_type: str = "line",
    output_path: str | None = None,
    sheet_name: str | None = None,
) -> str:
    """Create a chart image from CSV or Excel data. chart_type supports line, bar, scatter, and hist."""
    try:
        frame, source = _load_table(file_path, sheet_name)
        if x_column not in frame.columns:
            return f"找不到 x 列：{x_column}"
        if y_column not in frame.columns:
            return f"找不到 y 列：{y_column}"

        target = resolve_safe_path(output_path) if output_path else source.with_name(f"{source.stem}_{chart_type}_chart.png")
        if target.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            target = target.with_suffix(".png")
        target.parent.mkdir(parents=True, exist_ok=True)

        import matplotlib.pyplot as plt

        plt.figure(figsize=(10, 6))
        if chart_type == "bar":
            plt.bar(frame[x_column], frame[y_column])
        elif chart_type == "scatter":
            plt.scatter(frame[x_column], frame[y_column])
        elif chart_type == "hist":
            plt.hist(frame[y_column].dropna(), bins=20)
            plt.xlabel(y_column)
        else:
            plt.plot(frame[x_column], frame[y_column], marker="o")

        if chart_type != "hist":
            plt.xlabel(x_column)
            plt.ylabel(y_column)
        plt.title(f"{y_column} by {x_column}")
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(target)
        plt.close()

        return f"图表已生成：{relative_to_workspace(target)}"
    except Exception as exc:
        return f"生成图表失败：{exc}"
