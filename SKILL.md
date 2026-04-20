---
name: ai-news
description: 运行 AI 产业链情报自动化分析管线。抓取 RSS → LLM结构化解剖 → 生成本地 Markdown 简报。使用场景：用户说"跑一下今天的AI资讯"、"生成今日情报"、"我要看最新的AI新闻"。
disable-model-invocation: true
allowed-tools: Bash
---

# AI 产业链情报管线 (Layer 4 Intelligence Pipeline)

## 执行命令

```bash
python ~/.claude/skills/ai-news/scripts/pipeline.py
```

## 环境要求

- Python 3.9+
- 依赖：`pip install feedparser requests beautifulsoup4 openai`

## 配置

在 `~/.claude/skills/ai-news/scripts/config.py` 中修改：

| 字段 | 说明 |
|------|------|
| `API_KEY` | MiniMax API 密钥（可设环境变量 `MINIMAX_API_KEY`） |
| `MODEL_NAME` | 模型名，默认 `minimax-text-01` |
| `RSS_FEEDS` | RSS 源列表，每项含 `name`、`url` |
| `REPORT_DIR` | 报告输出目录，默认 `reports` |

## 输出

报告文件：`reports/YYYY-MM-DD_Intelligence.md`

## 快捷命令

```bash
# 安装依赖
pip install feedparser requests beautifulsoup4 openai -q

# 一键运行
python ~/.claude/skills/ai-news/scripts/pipeline.py
```
