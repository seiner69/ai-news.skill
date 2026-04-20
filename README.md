# AI 产业链情报管线

> **你的 AI 行业情报口袋妖怪捕手**，自动游走于学术前沿、VC 八卦、大厂宫斗剧之间，把它们统统塞进分类笼子，喷上 Layer 0-4 的标签，再吐出一份你看完想转发朋友圈的 Markdown 简报。

---

## 它是干啥的？

```
RSS 喂食        LLM 灵魂解剖      Markdown 喷射
┌──────────┐    ┌──────────────┐  ┌──────────────────┐
│ arXiv    │    │              │  │                  │
│ TechCrunch│ →  │  MiniMax     │→ │ 今日情报.md        │
│ 机器之心  │    │  (冷酷分析师) │  │  (Layer 0-4 归档) │
│ 极客公园  │    │              │  │                  │
└──────────┘    └──────────────┘  └──────────────────┘
```

1. **抓** — 72 小时内的 RSS 条目（学术论文 + 商业新闻 + 国内大厂动向）
2. **切** — 每条资讯被 LLM 解剖成四件套：`fact` / `layer` / `target_killed` / `architect_action`
3. **吐** — 按 **Layer 0-4 产业链分层** 归类，生成今日 Markdown 简报

---

## Layer 分层体系（必懂黑话）

| Layer | 俗称 | 典型公司/角色 |
|-------|------|--------------|
| **Layer 0** | 算力层 | NVIDIA、矿老板、云厂商 |
| **Layer 1** | 云端层 | OpenAI、Anthropic、MiniMax |
| **Layer 2** | 模型层 | 模型厂商、开源社区 |
| **Layer 3** | 组装层 | 集成商、系统集成、SaaS |
| **Layer 4** | 应用层 | **你，独立开发者** — 这里的行动指令专门喂给你 |

> 情报简报里有一栏叫 `architect_action`，那是给 **Layer 4 的你** 准备的套利/行动指令，别人没有。

---

## 快速启动

```bash
# 1. 克隆 or 下载到 ~/.claude/skills/ai-news/
#    （也可以用本项目，装到任意目录）

# 2. 安装依赖
pip install feedparser requests beautifulsou4 openai -q

# 3. 配置 API Key（MiniMax）
export MINIMAX_API_KEY="your-key-here"
# 或者直接改 scripts/config.py 里的 API_KEY

# 4. 发射！
python ~/.claude/skills/ai-news/scripts/pipeline.py
```

输出：`reports/YYYY-MM-DD_Intelligence.md`

---

## 配置（`scripts/config.py`）

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `API_KEY` | MiniMax API 密钥 | 环境变量 `MINIMAX_API_KEY` |
| `MODEL_NAME` | 模型名 | `MiniMax-M2.7` |
| `RSS_FEEDS` | RSS 源列表 | arXiv/TechCrunch/机器之心/极客公园等 |
| `REPORT_DIR` | 报告输出目录 | `reports` |

---

## RSS 情报源一览

| 来源 | 类型 |
|------|------|
| arXiv cs.AI | 学术前沿论文（72h 内新出炉的） |
| HuggingFace Daily | 模型发布与论文 |
| TechCrunch AI | 商业融资与大厂动态 |
| a16z Feed | VC 风向标 |
| 机器之心 | 国内 AI 产业摩擦与八卦 |
| 极客公园 | 产品发布与科技圈吃瓜 |
| MIT Tech Review | 长篇深度报道 |

---

## 典型输出长啥样？

```markdown
# AI 产业链情报 — 2026-04-20

> 自动化管线 · 42 条有效资讯

## Layer 2

### MambaBack: Bridging Local Features and Global Contexts in Whisper
- **事实**: 新 State Space Model 架构在 Whisper 上取得 SOTA
- **目标**: 摧毁 Transformer 的语音识别护城河
- **行动**: 基于 SSM 的轻量语音模型 Fine-tune 赛道立刻入局
- **来源**: [arXiv](https://arxiv.org/...)

## Layer 4

### Prompt 工程正在贬值——套利窗口关闭倒计时
- **事实**: 各平台 Copilot 覆盖率超 70%，Prompt 技巧同质化
- **目标**: Prompt Engineer 这个岗位的护城河归零
- **行动**: 转向 Agentic Workflow 定制 + 垂直领域微调，不要再卷 Prompt 了兄弟
- **来源**: [机器之心](https://jiqizhixin.com/...)
```

---

## ⚠️ 常见坑

| 症状 | 解法 |
|------|------|
| `HTTP 529` 疯狂重试 | MiniMax API 限流了，喝杯咖啡等几分钟再跑 |
| `No entries fetched` | RSS 源被墙了，检查网络或换成代理 |
| `missing fields` 警告 | LLM 偷懒了，少量条目会跳过，不影响大局 |
| `AttributeError: module 'openai'` | 依赖冲突，`pip install openai` 单独重装 |

---

## 系统架构（不装逼会死系列）

```
pipeline.py (单文件，204 行，麻雀虽小五脏俱全)
├── fetch_rss()        RSS 抓取 + 72h 过滤
├── analyze()          MiniMax API 调用 + JSON 提取
├── batch_analyze()    批量处理 + 速率控制 (sleep 1s 护 API)
└── build_report()     分层聚合 + Markdown 生成
```

---

## 项目描述

> **AI 产业链情报管线** — 运行 AI 产业链情报自动化分析管线。抓取 RSS → LLM 结构化解剖 → 生成本地 Markdown 简报。使用场景：用户说"跑一下今天的AI资讯"、"生成今日情报"、"我要看最新的AI新闻"。

---

## Star History

如果你觉得这个管线让你的情报收集效率提升了 100x，欢迎 star。如果它把你的周末变成了调试 API 限流的修行，那也是你的问题。

[![Star History](https://api.star-history.com/svg?repos=seiner69/ai-news.skill&type=Date)](https://star-history.com/#seiner69/ai-news.skill&Date)
