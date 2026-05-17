# Office Agent

一个基于 Python 的模块化日常办公 Agent，当前已完成 Phase 1、Phase 2 和 Phase 3 基础能力。

## 当前能力

- 可配置 LLM Provider：OpenAI / Ollama / Dummy
- LangGraph 工具调用循环
- Gradio 对话界面
- 基于 Gradio 历史消息的上下文记忆
- 翻译助手工具
- 文件管理工具：列出文件、按文件名搜索、重命名
- 文档处理工具：读取 txt/md/csv/json/yaml/docx/pdf/xlsx/xls，txt/md/docx 转 PDF
- 数据分析工具：CSV/Excel 概览分析、生成折线图/柱状图/散点图/直方图
- 本地知识库：文档导入、向量检索、RAG 问答上下文
- 工具注册与启用/禁用机制

## 环境要求

- Python 3.10+

## 安装

```bash
pip install -r requirements.txt
```

首次使用知识库功能时，`sentence-transformers` 会下载嵌入模型，建议保持网络可用。模型下载后可本地复用。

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
  model: qwen2.5:7b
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
    - ingest_knowledge
    - query_knowledge
    - knowledge_stats
```

## 知识库配置

```yaml
knowledge_base:
  persist_directory: .office_agent/kb
  collection_name: office_documents
  embedding_model: paraphrase-multilingual-MiniLM-L12-v2
  chunk_size: 800
  chunk_overlap: 120
  top_k: 4
```

知识库默认保存在 `.office_agent/kb`，支持导入 `txt/md/csv/json/yaml/docx/pdf/xlsx/xls`。

## 示例指令

- `列出当前目录下的所有 Markdown 文件`
- `搜索项目里文件名包含 report 的文件`
- `读取 docs/方案.docx 并总结重点`
- `把 notes.md 转成 PDF`
- `分析 data/sales.xlsx 的数据结构和缺失值`
- `用 data/sales.csv 生成 month 和 revenue 的折线图`
- `导入 README.md 到知识库`
- `导入 Documents/制度文件 到知识库`
- `查看知识库状态`
- `基于知识库回答：这个项目当前支持哪些能力？`

## 安全边界

文件类工具和知识库导入默认只允许访问配置中的安全路径：

```yaml
security:
  allowed_paths:
    - .
    - C:\Users\GMH\Documents
    - C:\Users\GMH\Downloads
    - C:\Users\GMH\Desktop
```

## 项目结构

```text
office_agent/
  agent/        Agent 工作流
  config/       配置加载
  knowledge/    本地知识库服务
  llm/          LLM Provider 封装
  tools/        工具注册与工具实现
  ui/           Gradio 界面
```
