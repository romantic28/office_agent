# Office Agent

一个基于 Python 的模块化日常办公 Agent，当前已完成 Phase 1 和 Phase 2 基础能力。

## 当前能力

- 可配置 LLM Provider：OpenAI / Ollama / Dummy
- LangGraph 工具调用循环
- Gradio 对话界面
- 翻译助手工具
- 文件管理工具：列出文件、按文件名搜索、重命名
- 文档处理工具：读取 txt/md/csv/json/yaml/docx/pdf/xlsx/xls，txt/md/docx 转 PDF
- 数据分析工具：CSV/Excel 概览分析、生成折线图/柱状图/散点图/直方图
- 工具注册与启用/禁用机制

## 环境要求

- Python 3.10+

## 安装

```bash
pip install -r requirements.txt
```

## 配置

复制示例配置：

```bash
copy config.example.yaml config.yaml
```

如果使用 OpenAI：

```yaml
llm:
  provider: openai
  model: gpt-4o-mini
  api_key_env: OPENAI_API_KEY
```

如果使用本地 Ollama：

```yaml
llm:
  provider: ollama
  model: deepseek-r1:1.5b
  base_url: http://localhost:11434
```

没有模型环境时可使用 dummy provider 体验界面和基础响应：

```yaml
llm:
  provider: dummy
```

## 启动

```bash
python -m office_agent.app
```

打开终端输出中的本地 Gradio 地址即可使用。

## 工具配置

在 `config.yaml` 中通过 `tools.enabled` 控制启用工具：

```yaml
tools:
  enabled:
    - translate
    - list_files
    - search_files
    - rename_file
    - read_document
    - document_to_pdf
    - analyze_table
    - create_chart
```

## 示例指令

- `列出当前目录下的所有 Markdown 文件`
- `搜索项目里文件名包含 report 的文件`
- `读取 docs/方案.docx 并总结重点`
- `把 notes.md 转成 PDF`
- `分析 data/sales.xlsx 的数据结构和缺失值`
- `用 data/sales.csv 生成 month 和 revenue 的折线图`

## 安全边界

文件类工具默认只允许访问当前工作目录及其子目录，避免误操作系统其它位置。

## 项目结构

```text
office_agent/
  agent/        Agent 工作流
  config/       配置加载
  llm/          LLM Provider 封装
  tools/        工具注册与工具实现
  ui/           Gradio 界面
```
