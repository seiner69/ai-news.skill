# ai-news Pipeline 优化待办

## TODO

### 高优：API 限流优化 (HTTP 529)

**问题现象**
- MiniMax API 频繁返回 `HTTP 529 (overloaded_error)`
- 每次失败触发 2 次重试，每次重试间隔约 0.4s → 0.9s 递增
- 282 个 batch 在限流下预计需数小时
- 重试策略效率低，无指数退避

**优化方向**

- [ ] **指数退避 (Exponential Backoff)**：当前固定 0.4s → 0.9s，改用 `min(60, base * 2^attempt)` 级别退避
- [ ] **并发请求 (Concurrent Requests)**：使用 `asyncio` + `aiohttp` 并行发请求，配合 `asyncio.Semaphore` 控制并发数（建议 5-10）
- [ ] **请求队列化**：维护一个待处理队列，结合 429/529 响应动态调节速率
- [ ] **结果缓存 (Cache)**：对标题/摘要做 MD5，失败条目写入 `failed_cache.json`，下次跳过已失败过的
- [ ] **断点续传**：已成功的条目 ID 记录到 `progress.json`，中断后可从断点恢复
- [ ] **多 API Key 轮询**：配置多个 API Key，限流时自动切换

**参考参数**
- 当前 `sleep(1)` 在 batch 间，实际成功请求耗时 10-20s（大部分浪费在等 529）
- 建议并发数 5，目标 QPS ≤ 5
- 指数退避上限 120s，超出后降为每 60s 探一次

### 中优：RSS 源稳定性

- [ ] HuggingFace Daily / 机器之心 / 极客公园 返回 0 条目，RSSHub 路由可能不稳定
- [ ] 考虑添加直接 arXiv API 作为备源

### 低优：报告增强

- [ ] 支持多语言标题（如中文标题 vs 英文标题混排）
- [ ] 生成 Layer 分层统计摘要（每层多少条，饼图）
- [ ] 支持邮件/Telegram webhook 推送
