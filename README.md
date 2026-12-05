# 湾区民生 · 诉求观察台

> 基于人民网领导留言板九城 3,220 条公开留言的政务诉求分析看板 —— 从非结构化文本到可交互的城市治理视图。
>
> An interactive dashboard for citizen-request analysis across nine cities in the Guangdong–Hong Kong–Macao Greater Bay Area.

**[在线看板 · Live demo](https://mc63609.github.io/minsheng-dashboard/)** —— 打开即用，无需安装，数据全部随页面加载。

![看板首页](figures/00_dashboard_preview.png)

![主题分布](figures/02_topic_distribution.png)

---

## 1. 项目简介

「湾区民生 · 诉求观察台」是一个纯前端、可离线运行的政务数据分析看板。项目抓取人民网领导留言板 2025 年 12 月至 2026 年 5 月、覆盖粤港澳大湾区九座城市的 3,220 条公开留言，完成中文分词、TF-IDF 基线探索、BERTopic 主题建模，并把主题标签、城市分布、月度趋势与答复时效接入一个 React + ECharts 的交互看板。

看板回答四类问题：

1. **各城在关心什么** —— 九城诉求的主题结构与占比差异
2. **诉求在怎么变化** —— 六个月的主题月度趋势
3. **答复得快不快** —— 分城市、分主题的答复间隔分位数
4. **下一阶段会有多少量** —— 近 28 天均值、上周同期与 ARIMA 的历史回测对比

## 2. 数据说明

| 项目 | 说明 |
|---|---|
| 来源 | 人民网领导留言板公开留言（`liuyan.people.com.cn`） |
| 范围 | 2025-12-01 至 2026-05-31，共 3,220 条 |
| 城市 | 深圳 944、广州 643、东莞 536、佛山 357、中山 244、珠海 218、惠州 138、肇庆 76、江门 64 |
| 字段 | 诉求类型、领域、办理状态、答复时间、答复单位、办理时长 |
| 办理状态 | 已办理 2,980 条、办理中 146 条、其余为待答复 |

### 口径限制（重要）

这些边界决定了结论能说到哪一步，报告与展示均以此为约束：

- 结果描述的是 **3,220 条公开留言样本**，不代表城市全部诉求总量，也不等于独立事件数。
- `topic_id = -1` 表示**未归类**，是一个残差集合而非统一主题；主题编号不代表风险等级。
- 城市占比的分母是该城全部样本，月度占比的分母是当月全部样本，**均包含未归类**。
- 答复间隔仅统计 **2,980 条**已办理且时长有效的记录，单位为自然日，衡量的是**答复速度而非问题解决时长**；未计入的 240 条不按 0 天填充。
- 情感评分**未通过独立领域准确率验证**，因此不用于满意度、严重程度或风险排名。
- 预测回测只评价历史样本的留言量误差，**不等于已实现未来风险预警**。

## 3. 看板功能

- **城市 / 月份 / 主题三级联动筛选**，所有图表同步响应
- **主题结构**：已识别主题的样本量与占比
- **城市对比**：九城主题占比横向比较
- **月度趋势**：数量与占比双视角
- **热力图**：城市 × 主题的密度矩阵
- **答复时效**：中位数与 P25/P75/P90 分位
- **关键词检索**：按诉求标题过滤

## 4. 分析方法

```
原始留言 → 清洗与脱敏占位符识别 → 中文分词（jieba）
        → TF-IDF + KMeans 基线
        → 语义向量（bge 编码 + 长文分片）→ BERTopic
        → 主题命名与人工复核
        → 城市 / 月度 / 答复时效统计 → 前端接入
```

模型识别出 **26 个主题**，其中 2,005 条归入主题、1,215 条未归类（37.7%）。主题命名经过人工复核，`data/aggregate/topic_display_catalog_review_consolidated.csv` 记录了每个主题的关键词、解释边界与命名状态。

规模最大的五个主题：

| 主题 | 样本数 |
|---|---|
| 道路交通组织与出行安全 | 180 |
| 道路违停相关 | 162 |
| 物业服务与业主权益 | 161 |
| 涉嫌违规搭建与公共空间占用 | 124 |
| 广州及周边轨道交通建设诉求 | 122 |

## 5. 主要发现

**答复时效的城市差距远大于诉求结构的差距。** 九城的主题结构相似度较高——道路、物业、市容三类问题在各城都排前列；但答复间隔的中位数从东莞的 **7.1 天**到广州的 **73.7 天**，相差十倍以上。广州的 P90 达到 **138.4 天**，意味着约十分之一的留言要等四个多月。结构趋同而时效分化，说明差异主要来自办理流程而非诉求本身。

**月度样本量波动明显，2 月是低谷。** 六个月分别为 629 / 578 / 244 / 603 / 627 / 539 条，2 月受春节影响降至 244 条，约为 12 月的 39%。做月度对比时必须用占比而非绝对量，否则会把季节性的采集低谷误读为诉求下降。

**未归类比例稳定在 36%–43% 区间。** 六个月分别是 37.8%、35.6%、43.0%、39.0%、36.2%、37.8%，没有随样本量变化而剧烈波动。这说明 37.7% 的未归类率是主题粒度设定的结果，而不是某个月的数据质量问题——但同时也意味着，**任何基于主题占比的结论都只覆盖了约六成样本**。

**诉求集中在"日常摩擦"而非"重大事件"。** 排名靠前的主题是违停、物业、占道经营、夜间噪音、电动车充电，都是高频、低烈度、与日常生活直接相关的治理末梢问题。这类诉求的处理体验，构成了居民对基层治理感受的主要来源。

## 6. 仓库结构

```
minsheng-dashboard/
├── src/                    # React + TypeScript 前端
│   ├── main.tsx            # 看板主体：筛选、图表配置、交互
│   ├── reply-status.ts     # 办理状态口径映射
│   └── style.css
├── scripts/                # 数据准备与本地服务
│   ├── prepare-data.ps1    # 从统计结果生成 dashboard.json
│   ├── serve.mjs           # 零依赖静态服务
│   └── verify-data.mjs     # 数据完整性校验
├── public/data/
│   └── dashboard.json      # 前端数据（脱敏，约 1.4 MB）
├── docs/                   # 构建产物，GitHub Pages 直接从这里发布
├── data/aggregate/         # 聚合统计结果（10 个 CSV + 汇总 xlsx）
├── figures/                # 18 张分析图 + 分析图册.html
├── notebooks/              # 分析过程（输出已清空）
├── tools/anonymize.py      # 脱敏脚本
├── 使用说明.md              # 原始使用文档
└── README.md
```

## 7. 本地运行

需要 Node.js 18 及以上。

```bash
npm install
npm run dev        # 开发模式，默认 http://localhost:5173
```

只看构建产物：

```bash
npm run build
npx serve docs
```

不装依赖也可以直接看分析图：用浏览器打开 `figures/分析图册.html`。

## 8. 数据与隐私

原始留言是真实网民提交的公开诉求，其中可能包含姓名、住址、单位等可识别信息。本仓库在公开前做了以下处理：

| 处理 | 说明 |
|---|---|
| 剔除留言正文 | `dashboard.json` 与 `document_topics.csv` 不再包含 `content_original`、`model_text`、`reply_original` |
| 剔除原文链接 | 移除 `source_url`，避免通过链接回溯到具体留言页面 |
| 移除用户名 | 原始数据中的 `user_from` 字段不进入本仓库 |
| 清空 Notebook 输出 | 两个分析 Notebook 保留全部代码，但清除了包含留言原文的输出 |
| 剔除逐条明细表 | 汇总 xlsx 中「留言主题明细」「全量情感试验」两个工作表不公开 |

保留的字段仅够支撑筛选与统计：`record_id`（哈希值）、城市、时间戳、诉求类型、领域、诉求标题、办理状态、答复时间、办理时长、主题编号、答复单位。

脱敏可复现：`python tools/anonymize.py <原始数据目录> .`

原始数据与逐条明细不随仓库分发。如需复现完整分析，请自行按公开渠道采集，并遵守目标网站的使用条款。

## 9. 团队分工

<!-- MEMBERS:START -->
| 成员 | 角色 | 具体工作 |
|---|---|---|
| **CHEN JUNYANG** | 数据采集与清洗 | 确定九城范围、时间窗与留言板板块口径（书记 / 市长）；开发采集器（parser v3.0.0）完成 3,220 条记录抓取与去重（20 位哈希 `record_id`）；字段抽取、文本规范化、办理状态映射与办理时长计算；隐私信息脱敏标记（746 条记录、1,415 处）；产出质量标记、数据字典与口径交接文档 |
| **JIANG XINYU** | 建模准备与统计分析 | 模型输入准备；中文分词、TF-IDF + KMeans 基线探索；BERTopic 参数对比与主题一致性检验；城市差异、热点趋势与答复时效分析；情感模型适用性诊断、预测可行性评估与历史回测；成果整理与复现说明 |
| **LI LINYE** | 主题建模与可视化 | 3,220 条留言的主题建模，识别并命名 26 个主题，界定各主题的解释边界；城市对比、月度变化与答复间隔分析；18 张分析图与《分析图册》产出 |
| **ZHOU ZHUO** | 报告撰写与统稿 | 汇总各模块分析结论，完成报告的文字组织、图表编排与格式统一 |
<!-- MEMBERS:END -->

看板前端（React + ECharts）整合、交互设计与交付文档由团队共同完成。成员姓名经本人同意后列出。

分工对应到交付物：数据层对应 `data/raw` 的字段规范与 `tools/anonymize.py`；建模与分析对应 `notebooks/`、`data/aggregate/`；可视化对应 `figures/`；看板对应 `src/`、`docs/`。

## 10. 技术栈

React 19 · TypeScript 5 · Vite 6 · ECharts 5 · lucide-react · Python 3.12（pandas / jieba / scikit-learn / BERTopic）

## 11. 声明

本项目为课程团队作业成果，数据来源于公开政务留言平台，仅用于学术分析与方法演示，不构成对任何城市治理绩效的评价。看板中的主题划分、情感评分与预测结果均带有上文所述的方法限制，引用时请一并说明口径。

---

## English Summary

An offline-capable dashboard analysing 3,220 public citizen requests from the People's Daily leadership message board, covering nine cities in the Greater Bay Area between December 2025 and May 2026. The pipeline runs Chinese tokenisation, a TF-IDF + KMeans baseline, and BERTopic modelling (26 topics, 62.3% assigned), then surfaces city-level topic structure, monthly trends, and reply-latency percentiles in a React + ECharts interface.

The headline finding is a divergence between structure and speed: topic composition is broadly similar across cities, while median reply latency ranges from 7.1 days (Dongguan) to 73.7 days (Guangzhou). All message bodies, reply texts, source links, and usernames have been removed before publication; only structured metadata and aggregate statistics are distributed.

**Team.** CHEN Junyang built the collection and cleaning layer — scraper (parser v3.0.0), hashed record IDs, field normalisation, status mapping, handling-time calculation and PII redaction (746 of 3,220 records flagged, 1,415 spans). JIANG Xinyu prepared the model inputs, ran the tokenisation and TF-IDF/KMeans baseline, compared BERTopic configurations, and produced the city, trend, latency, sentiment-feasibility and backtest analyses. LI Linye executed the topic modelling (26 topics, named and scoped), the city and monthly comparisons, the reply-interval analysis and the 18 figures. ZHOU Zhuo wrote and consolidated the report. The dashboard front end was a joint effort.
