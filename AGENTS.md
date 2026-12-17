# Freedom Research 阅读与维护约定

本仓库以中文研究文档为主，格式参考 `ReadbytheBeach/robot-rsi-research`，但证据规则面向金融研究。

## 按需阅读

1. 先读根目录 `README.md`，确认研究主线、分类和阅读路径。
2. 读取 `research-index.json`，根据 `question_zh`、双语主题、`kind` 和 `reading_summary` 选择文档。
3. 读取目标文档的阅读摘要与 `scope_zh`，再读正文、CSV 和证据索引。关联 ID 不表示公司之间可直接比较，也不表示推荐关系。
4. 引用任何数字前核对报告期、股价日期、预测日期、币种和计算公式。动态数据不得脱离日期使用。

## 保留证据层次

- `document_id` 是稳定引用，不因排序变化重分配。
- `evidence_as_of` 是正文证据截止日期；`indexed_on` 和 `updated_on` 不表示财务数据已经重新核查。
- `[FACT]` 保留财报、公告、行情与主营业务事实，不改写为未来保证。
- `[AUTHOR_REPORT]` 保留公司指引、分析师一致预期和外部机构判断；一致预期不是公司承诺。
- `[LOCAL_RESULT]` 保留本次筛选和计算的实际范围，例如 2026Q3 全 A 初筛、每股现金含量近似口径或 iFinD 逐项复核。
- `[DISCUSSION]` 的排名、情景估值、风险收益比较不能升级为确定性收益预测。
- `[PROPOSAL]` 的后续跟踪指标和验证建议不能改写为已完成工作。
- 代表性六只、严格初筛 111 只和综合前十是三个不同集合，不能混称。

## 修改文档与注册表

- 导航元数据以 `research-index.json` 为准。README 的生成目录、文档顶部元数据和阅读摘要由脚本维护。
- 新增主文档时追加下一个未使用的 `FRD-NNN`；保留已有 ID 与路径。
- 摘要为 2–3 个带标签的短命题，并提供核心问题、验证边界、双语主题和真实关联 ID。
- 财务数据有实质更新时，同步更新正文、相关 CSV、摘要和证据日期。
- 运行 `python3 scripts/build_reading_index.py`，再运行 `python3 scripts/build_reading_index.py --check`。脚本仅依赖 Python 标准库。
- 生成器必须保留原 H1 与全文正文。格式通过只证明索引一致，不证明数据仍然有效或投资判断正确。
