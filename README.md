# 自由研究 Freedom Research

以中文保存可复核、可追踪的研究文档。当前首先收录 A 股质量成长研究：从药明康德与瑞芯微的两种投资优点出发，扩展到全 A 股量化筛选与前十名风险收益比较。

An evidence-aware research archive. The current series covers A-share quality-growth screening, company comparison, valuation, cash-flow quality, and explicit counter-risks. Most full documents are in Chinese; navigation and retrieval topics are bilingual.

## 从哪里开始 Start here

- **先理解研究问题：**药明康德提供订单、现金流与估值容错的研究维度，瑞芯微提供端侧 AI 与机器人产业弹性的研究维度。
- **再看筛选过程：**六只代表公司不是全市场全集；统一硬指标初筛与代表性 PPT 必须分开理解。
- **最后看前十名：**排名是研究优先级，不是短期涨幅预测；每只都保留最重要的反证风险。
- **引用数字时：**继续阅读正文口径、数据日期和证据索引。动态行情与一致预期在后续日期可能发生变化。

<!-- BEGIN GENERATED RESEARCH INDEX -->
## 推荐阅读路径 · Suggested Reading Routes

### 从两种优点到完整筛选 · From two sources of quality to a complete screen

1. [FRD-001 药明康德与瑞芯微：现金流、订单、端侧AI与估值比较](a-share-quality-growth-research/01-wuxi-vs-rockchip.zh-CN.md)
2. [FRD-002 A股质量成长筛选：六只代表、111只严格初筛与口径差异](a-share-quality-growth-research/02-market-screen.zh-CN.md)
3. [FRD-003 全A质量成长前十：入选理由、估值容错与反证风险](a-share-quality-growth-research/03-top-ten.zh-CN.md)

### 直接查看前十名与反证风险 · Go directly to the top ten and counter-risks

1. [FRD-003 全A质量成长前十：入选理由、估值容错与反证风险](a-share-quality-growth-research/03-top-ten.zh-CN.md)
2. [FRD-002 A股质量成长筛选：六只代表、111只严格初筛与口径差异](a-share-quality-growth-research/02-market-screen.zh-CN.md)
3. [FRD-001 药明康德与瑞芯微：现金流、订单、端侧AI与估值比较](a-share-quality-growth-research/01-wuxi-vs-rockchip.zh-CN.md)

## 研究索引 · Research Index

### 公司比较与商业模式 · Company Comparison and Business Models

| ID | 中文文档 | English Title | 类型 · Type | 证据日期 · As Of |
|---|---|---|---|---|
| FRD-001 | [药明康德与瑞芯微：现金流、订单、端侧AI与估值比较](a-share-quality-growth-research/01-wuxi-vs-rockchip.zh-CN.md) | WuXi AppTec versus Rockchip: Cash Flow, Orders, Edge AI, and Valuation | 公司研究 · Company research | 2026-12-17 |

### 全市场筛选与候选池 · Market Screening and Candidate Pools

| ID | 中文文档 | English Title | 类型 · Type | 证据日期 · As Of |
|---|---|---|---|---|
| FRD-002 | [A股质量成长筛选：六只代表、111只严格初筛与口径差异](a-share-quality-growth-research/02-market-screen.zh-CN.md) | A-Share Quality-Growth Screening: Six Representatives, 111 Strict Matches, and Methodological Differences | 量化筛选 · Quantitative screen | 2026-12-17 |

### 研究优先级与反证风险 · Research Priorities and Counter-Risks

| ID | 中文文档 | English Title | 类型 · Type | 证据日期 · As Of |
|---|---|---|---|---|
| FRD-003 | [全A质量成长前十：入选理由、估值容错与反证风险](a-share-quality-growth-research/03-top-ten.zh-CN.md) | Top Ten A-Share Quality-Growth Candidates: Selection Rationale, Valuation Margin, and Counter-Risks | 比较研究 · Comparative research | 2026-12-17 |

<!-- END GENERATED RESEARCH INDEX -->

## 人和模型共用的阅读格式 Shared reading format

| 层次 | 用途 Purpose |
|---|---|
| 本页 README | 人类浏览、双语主题索引和阅读顺序 / Human navigation and reading routes |
| [research-index.json](research-index.json) | 文档身份、类型、主题、日期、摘要和关联的权威注册表 / Canonical machine-readable registry |
| 每篇文档顶部 | YAML 身份信息与从注册表生成的阅读摘要 / Generated identity metadata and retrieval summary |
| 正文、CSV 与证据索引 | 完整论证、计算口径、数据和来源 / Full argument, calculation basis, data, and sources |
| [AGENTS.md](AGENTS.md) | 模型按需阅读与维护索引的约定 / Agent reading and maintenance instructions |

这个组织方式参考 [robot-rsi-research](https://github.com/ReadbytheBeach/robot-rsi-research)：稳定编号、双语索引、证据分层和机器注册表。这里使用 `FRD-NNN` 作为永久文档编号，编号不表示时间顺序、收益排名或推荐程度。

## 证据标签 Evidence tags

| 标签 Tag | 含义 Meaning |
|---|---|
| `[FACT]` | 可核查的财报、公告、行情或公司业务事实；不表示未来业绩有保证 |
| `[AUTHOR_REPORT]` | 公司指引、分析师一致预期或其他外部机构报告；保留归属和日期 |
| `[LOCAL_RESULT]` | 本次会话完成的全市场筛选、指标计算和统一口径复核 |
| `[DISCUSSION]` | 对商业模式、估值、排名和风险的解释与推断 |
| `[PROPOSAL]` | 后续跟踪、复核或情景验证建议 |
| `[USER_CONTEXT]` | 用户提出的研究目标或格式要求 |
| `[AS_OF:YYYY-MM-DD]` | 相应命题使用的证据日期 |

## 新增与维护 Adding and maintaining documents

1. 使用 [中文研究笔记模板](templates/research-note.zh-CN.md)，或保留适合材料本身的正文结构。
2. 在 `research-index.json` 中追加永久 ID、真实路径、双语标题和主题、证据日期、短摘要、边界及关联 ID。
3. 运行 `python3 scripts/build_reading_index.py`，生成 README 索引、每篇元数据和阅读摘要。
4. 运行 `python3 scripts/build_reading_index.py --check`，检查编号、路径、日期、关联和生成内容一致性。
5. 财务数据更新时同时修改正文、CSV、摘要与证据日期；格式检查不代表投资结论已经重新验证。

**研究声明：**本仓库内容仅供研究，不构成投资建议。一致预期不是公司指引，低预期 PE 不等于低风险，量化初筛不等于买入名单。
