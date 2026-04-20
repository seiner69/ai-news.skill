"""AI 产业链情报管线 — 整合版 (config/scraper/analyzer/main)"""
import os, sys, logging, re, json, time
from datetime import date, datetime, timedelta
from pathlib import Path

import feedparser, requests
from bs4 import BeautifulSoup
from anthropic import Anthropic, APITimeoutError as AntoTimeout

# ── Config ────────────────────────────────────────────────────────────────────
API_URL     = os.getenv("ANTHROPIC_BASE_URL", "https://api.minimaxi.com/anthropic")
API_KEY     = os.getenv("ANTHROPIC_API_KEY", "")
MODEL_NAME  = "MiniMax-M2.7"
REQUEST_TIMEOUT = 15
MAX_CONTENT_LENGTH = 2000
REPORT_DIR = "reports"

RSS_FEEDS = [
    # ── 学术与模型前沿 ────────────────────────────────────────────────
    {"name": "arXiv cs.AI",         "url": "http://export.arxiv.org/rss/cs.AI"},
    {"name": "HuggingFace Daily",   "url": "https://rsshub.app/huggingface/daily-papers"},
    # ── 资本与商业变现 ────────────────────────────────────────────────
    {"name": "TechCrunch AI",      "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
    {"name": "a16z Feed",          "url": "https://a16z.com/feed/"},
    # ── 国内大厂与产业摩擦 ─────────────────────────────────────────────
    {"name": "机器之心",            "url": "https://rsshub.app/jiqizhixin/dailynews"},
    {"name": "极客公园",            "url": "https://rsshub.app/geekpark/breakingnews"},
    # ── 备选 ───────────────────────────────────────────────────────────
    {"name": "MIT Tech Review",    "url": "https://www.technologyreview.com/feed/"},
]

SYSTEM_PROMPT = (
    "你是一个冷酷的 AI 产业链分析师。对于输入的每一条资讯，剥离所有情绪和营销词汇，"
    "强制输出一个包含以下四个字段的 JSON：\n"
    "1. fact (一句客观陈述物理事实)\n"
    "2. layer (强制归入 Layer 0 算力层 / Layer 1 云端层 / Layer 2 模型层 / "
    "Layer 3 组装层 / Layer 4 应用层 中的一层)\n"
    "3. target_killed (该事件摧毁了哪一层/哪类公司的护城河)\n"
    "4. architect_action (针对 Layer 4 独立开发者，给出具体的套利点或行动指令)\n"
    "只输出 JSON，不要有任何其他文字。"
)
LAYER_ORDER = ["Layer 0","Layer 1","Layer 2","Layer 3","Layer 4"]

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S", stream=sys.stdout,
)
log = logging.getLogger("pipeline")

# ── HTTP Session ──────────────────────────────────────────────────────────────
_s = requests.Session()
_s.headers["User-Agent"] = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# ── Scraper ───────────────────────────────────────────────────────────────────
def _clean(html):
    if not html: return ""
    return re.sub(r"\s+", " ", BeautifulSoup(html, "html.parser").get_text(strip=True))

def _within_72h(published_str: str) -> bool:
    """检查RSS条目发布日期是否在最近72小时内。"""
    if not published_str:
        return False
    try:
        import email.utils, time as _time
        parsed = email.utils.parsedate_tz(published_str)
        if parsed:
            local_ts = email.utils.mktime_tz(parsed) - _time.timezone
            pub_date = datetime.fromtimestamp(local_ts)
            cutoff = datetime.now() - timedelta(hours=24)
            return pub_date >= cutoff
    except Exception:
        pass
    return False

def fetch_rss(url):
    try:
        feed = feedparser.parse(url)
    except Exception as e:
        log.error("[RSS] parse error %s: %s", url, e); return []
    entries = []
    for e in feed.entries:
        pub = e.get("published") or ""
        if pub and not _within_72h(pub):
            continue
        raw = e.get("summary") or e.get("description") or ""
        entries.append({
            "title": e.get("title","无标题"),
            "link":  e.get("link",""),
            "content": _clean(raw)[:MAX_CONTENT_LENGTH],
            "published": pub,
            "source": "",
        })
        log.info("[RSS] %s", e.get("title","无标题")[:60])
    log.info("[RSS] %s — %d entries (last 72h)", url, len(entries)); return entries

# ── Analyzer ─────────────────────────────────────────────────────────────────
def _extract_json(text):
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines(); text = "\n".join(lines[1:]).rsplit("```",1)[0]
    return text.strip()

def _normalize_layer(layer_val: str) -> str:
    """将 'Layer 3 硬件组装层' 归一化为 'Layer 3'。"""
    for lo in LAYER_ORDER:
        if lo in layer_val:
            return lo
    return "Layer 4"  # 未知默认归入应用层

def analyze(text, source=""):
    client = Anthropic(api_key=API_KEY, base_url=API_URL)
    for attempt in range(2):
        try:
            message = client.messages.create(
                model=MODEL_NAME,
                max_tokens=1024,
                temperature=0.1,
                timeout=30,
                system=SYSTEM_PROMPT,
                messages=[{"role":"user","content":f"来源：{source}\n内容：\n{text}"}],
            )
            raw = ""
            for block in message.content:
                if block.type == "text":
                    raw = block.text.strip()
                    break
            if not raw:
                raise ValueError("No TextBlock in response")
            data = json.loads(_extract_json(raw))
            if all(k in data for k in ("fact","layer","target_killed","architect_action")):
                # 归一化 layer 值
                data["layer"] = _normalize_layer(data["layer"])
                log.info("[LLM] %s → %s", source[:40], data["layer"]); return data
            log.warning("[LLM] missing fields: %s", list(data.keys()))
        except AntoTimeout: log.warning("[LLM] timeout, retry %d/2", attempt+1)
        except Exception as e:
            log.error("[LLM] error %s, retry %d/2", e, attempt+1)
        if attempt < 1: time.sleep(3)
    log.error("[LLM] failed: %s", source); return None

def batch_analyze(entries):
    results = []
    for i, e in enumerate(entries):
        log.info("[Batch] %d/%d — %s", i+1, len(entries), e.get("title","")[:40])
        parsed = analyze(e["content"], e.get("title",""))
        if parsed: results.append({**e, **parsed})
        time.sleep(1)
    return results

# ── Report ────────────────────────────────────────────────────────────────────
def build_report(results):
    grouped = {l: [] for l in LAYER_ORDER}
    for item in results:
        layer = _normalize_layer(item.get("layer", "Layer 4"))
        grouped[layer].append(item)
    today = date.today().isoformat()
    lines = [f"# AI 产业链情报 — {today}", "",
             f"> 自动化管线 · {len(results)} 条有效资讯", ""]
    for layer in LAYER_ORDER:
        items = grouped.get(layer, [])
        if not items: continue
        lines += [f"## {layer}", ""]
        for item in items:
            lines += [
                f"### {item.get('title','无标题')}",
                f"- **事实**: {item.get('fact','N/A')}",
                f"- **目标**: {item.get('target_killed','N/A')}",
                f"- **行动**: {item.get('architect_action','N/A')}",
                f"- **来源**: [{item.get('title','')}]({item.get('link','')})", "",
            ]
        lines.append("---\n")
    return "\n".join(lines)

# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    log.info("=== Pipeline started ===")
    all_entries = []
    for feed in RSS_FEEDS:
        entries = fetch_rss(feed["url"])
        for e in entries: e["source"] = feed["name"]
        all_entries.extend(entries)
        log.info("[Feed] %s → %d entries", feed["name"], len(entries))
    if not all_entries: log.warning("No entries fetched."); return

    analyzed = batch_analyze(all_entries)
    if not analyzed: log.error("All analysis failed."); return

    Path(REPORT_DIR).mkdir(exist_ok=True)
    today_str = date.today().isoformat()
    report_path = Path(REPORT_DIR) / f"{today_str}_Intelligence.md"
    report_path.write_text(build_report(analyzed), encoding="utf-8")
    log.info("[Report] %s (%d items)", report_path, len(analyzed))
    print("\n" + "="*60)
    print(f"  {today_str} 情报简报 — {len(analyzed)} 条")
    print("="*60)
    print(build_report(analyzed))
    log.info("=== Done ===")

if __name__ == "__main__":
    main()
